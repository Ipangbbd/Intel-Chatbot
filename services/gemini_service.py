"""Gemini API Service - Answer generation and paraphrasing"""

import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL = "gemini-3.5-flash"
SYSTEM_PROMPT = (
    "Jawablah pertanyaan berikut dengan singkat, jelas, ramah, "
    "dan mudah dipahami oleh pemula."
)

_client = None


def init_client():
    global _client
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("[ERROR] GEMINI_API_KEY tidak ditemukan di file .env")
        return False
    
    try:
        _client = genai.Client(api_key=api_key)
        print("[OK] Gemini client berhasil terhubung.")
        return True
    except Exception as e:
        print(f"[ERROR] Gagal inisialisasi Gemini client: {e}")
        return False


def generate_answer(user_input, conversation_history=None):
    if not _client:
        return False, "Gemini client belum diinisialisasi."
    
    try:
        context = _build_context(conversation_history)
        prompt = f"{SYSTEM_PROMPT}{context}\n\nPertanyaan: {user_input}"
        
        response = _client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        return True, response.text.strip()
    except Exception as e:
        print(f"[ERROR] Gemini API: {e}")
        return False, f"Gagal menghubungi Gemini API: {e}"


def paraphrase_response(base_response, user_input):
    if not _client:
        return False, base_response
    
    try:
        paraphrase_prompt = (
            "Tugas: Parafrase jawaban berikut dengan gaya bahasa yang segar, natural, "
            "dan sedikit berbeda dari aslinya. Tetap pertahankan makna dan informasi yang sama.\n\n"
            f"Pertanyaan user: {user_input}\n"
            f"Jawaban asli: {base_response}\n\n"
            "Parafrase (gunakan kata-kata berbeda, struktur kalimat bervariasi):"
        )
        
        response = _client.models.generate_content(
            model=MODEL,
            contents=paraphrase_prompt
        )
        
        paraphrased = response.text.strip()
        return True, paraphrased if paraphrased else base_response
        
    except Exception as e:
        print(f"[WARN] Paraphrase gagal: {e}")
        return False, base_response


def _build_context(conversation_history):
    if not conversation_history or len(conversation_history) == 0:
        return ""
    
    context = "\n\nKonteks percakapan sebelumnya:\n"
    for entry in conversation_history[-5:]:
        if entry.get("user"):
            context += f"User: {entry['user']}\n"
        if entry.get("bot"):
            context += f"Bot: {entry['bot']}\n"
    
    return context
