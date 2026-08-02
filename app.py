"""Flask App - Main web server and API endpoints"""

import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from flask import Flask, render_template, request, jsonify
from services import nlp_engine, gemini_service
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
            "source": "⚠️ Error API (Tidak Disimpan)",
        }
        return error_response

    new_tag = nlp_engine.learn_and_save(user_input, answer)
    print(f"[SAVED] Intent baru '{new_tag}' disimpan ke intents.json.")

    result = {
        "response": answer,
        "intent": new_tag,
        "score": 100.0,
        "source": "✨ Gemini AI (Tersimpan ke Dataset)",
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


if __name__ == "__main__":
    nlp_engine.initialize()
    gemini_service.init_client()
    print("[START] Server berjalan di http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
