# Flask App - Main web server and API endpoints

import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from flask import Flask, render_template, request, jsonify
from services import nlp_engine, gemini_service, image_service, context_service
from services.conversation_cache import get_cache
import random

app = Flask(__name__)
conversation_cache = get_cache()


def _handle_chat(user_input):
    history = conversation_cache.get_recent_history(count=10)
    
    local_result = nlp_engine.find_local_match(user_input, context_history=history)
    
    if local_result:
        should_paraphrase = random.random() < 0.3
        
        if should_paraphrase:
            success, paraphrased = gemini_service.paraphrase_response(
                local_result["response"], 
                user_input
            )
            if success:
                local_result["response"] = paraphrased
                local_result["source"] = "⚡ Lokal + Parafrase"
        
        conversation_cache.add_message(
            user_input, 
            local_result["response"],
            metadata={
                "intent": local_result["intent"],
                "score": local_result["score"],
                "source": local_result["source"]
            }
        )
        
        return local_result

    print(f"[FALLBACK] Memanggil Gemini untuk: {user_input!r}")
    success, answer = gemini_service.generate_answer(user_input, conversation_history=history)

    if not success:
        error_response = {
            "response": answer,
            "intent": "error_api",
            "score": 0.0,
            "source": "Error API (Tidak Disimpan)",
        }
        return error_response

    new_tag = nlp_engine.learn_and_save(user_input, answer)
    print(f"[SAVED] Intent baru '{new_tag}' disimpan ke intents.json.")

    result = {
        "response": answer,
        "intent": new_tag,
        "score": 100.0,
        "source": "Gemini AI (Tersimpan ke Dataset)",
    }
    
    conversation_cache.add_message(
        user_input, 
        answer,
        metadata={
            "intent": new_tag,
            "score": 100.0,
            "source": result["source"]
        }
    )
    
    return result


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat_api():
    data = request.get_json()
    user_message = (data or {}).get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Pesan tidak boleh kosong."}), 400

    return jsonify(_handle_chat(user_message))


@app.route("/api/cache/stats", methods=["GET"])
def cache_stats():
    stats = conversation_cache.get_cache_stats()
    return jsonify(stats)


@app.route("/api/cache/history", methods=["GET"])
def cache_history():
    limit = request.args.get('limit', default=20, type=int)
    history = conversation_cache.get_recent_history(count=limit)
    return jsonify({
        "history": history,
        "count": len(history)
    })


@app.route("/api/cache/clear", methods=["POST"])
def clear_cache():
    conversation_cache.clear_cache()
    return jsonify({"message": "Cache berhasil dihapus."})


@app.route("/api/cache/search", methods=["GET"])
def search_cache():
    keyword = request.args.get('keyword', '').strip()
    if not keyword:
        return jsonify({"error": "Keyword tidak boleh kosong."}), 400
    
    limit = request.args.get('limit', default=5, type=int)
    results = conversation_cache.search_in_history(keyword, limit=limit)
    
    return jsonify({
        "keyword": keyword,
        "results": results,
        "count": len(results)
    })


@app.route("/api/image/toggle", methods=["POST"])
def toggle_image_mode():
    data = request.get_json()
    enabled = data.get("enabled", False)
    api_key = data.get("api_key", "")
    provider = data.get("provider", "replicate")
    custom_config = data.get("custom_config")
    
    if enabled:
        if not api_key:
            api_key = None
        
        success = image_service.init_imagen_client(api_key, provider, custom_config)
        if not success:
            return jsonify({"error": "Gagal inisialisasi image generation"}), 400
        
        image_service.set_enabled(True)
        return jsonify({
            "message": "Image generation diaktifkan",
            "enabled": True,
            "provider": provider
        })
    else:
        image_service.set_enabled(False)
        return jsonify({"message": "Image generation dinonaktifkan", "enabled": False})


@app.route("/api/image/status", methods=["GET"])
def image_status():
    return jsonify({"enabled": image_service.is_enabled()})


@app.route("/api/image/generate", methods=["POST"])
def generate_image():
    data = request.get_json()
    prompt = data.get("prompt", "").strip()
    
    if not prompt:
        return jsonify({"error": "Prompt tidak boleh kosong"}), 400
    
    success, result = image_service.generate_image(prompt)
    
    if success:
        return jsonify({
            "success": True,
            "image": result
        })
    else:
        return jsonify({"error": result}), 400


@app.route("/api/context/list", methods=["GET"])
def list_contexts():
    contexts = context_service.get_all_contexts()
    return jsonify({"contexts": contexts})


@app.route("/api/context/save", methods=["POST"])
def save_context():
    data = request.get_json()
    name = data.get("name", "Untitled Context").strip()
    messages = data.get("messages", [])
    
    if not messages:
        return jsonify({"error": "Tidak ada pesan untuk disimpan"}), 400
    
    context_id = context_service.save_context(name, messages)
    return jsonify({
        "success": True,
        "context_id": context_id,
        "message": "Context berhasil disimpan"
    })


@app.route("/api/context/load/<context_id>", methods=["GET"])
def load_context(context_id):
    context = context_service.load_context(context_id)
    
    if not context:
        return jsonify({"error": "Context tidak ditemukan"}), 404
    
    return jsonify(context)


@app.route("/api/context/delete/<context_id>", methods=["DELETE"])
def delete_context(context_id):
    success = context_service.delete_context(context_id)
    
    if success:
        return jsonify({"message": "Context berhasil dihapus"})
    else:
        return jsonify({"error": "Context tidak ditemukan"}), 404


@app.route("/api/context/rename/<context_id>", methods=["PUT"])
def rename_context(context_id):
    data = request.get_json()
    new_name = data.get("name", "").strip()
    
    if not new_name:
        return jsonify({"error": "Nama tidak boleh kosong"}), 400
    
    success = context_service.rename_context(context_id, new_name)
    
    if success:
        return jsonify({"message": "Context berhasil di-rename"})
    else:
        return jsonify({"error": "Context tidak ditemukan"}), 404


if __name__ == "__main__":
    nlp_engine.initialize()
    gemini_service.init_client()
    image_service.init_imagen_client()
    print("[START] Server berjalan di http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
