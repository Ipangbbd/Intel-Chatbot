"""NLP Engine - TF-IDF vectorization and pattern matching"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from services.dataset_service import load_intents, save_intents
import random

SIMILARITY_THRESHOLD = 0.70

INDONESIAN_STOP_WORDS = [
    "apa", "itu", "ini", "yang", "dan", "di", "ke", "dari", "adalah", "untuk",
    "pada", "dengan", "saya", "kamu", "bisa", "tolong", "dong", "kah", "lah"
]

_intents_data = {}
_all_patterns = []
_pattern_intent_map = []
_vectorizer = TfidfVectorizer(
    stop_words=INDONESIAN_STOP_WORDS,
    ngram_range=(1, 2),
    sublinear_tf=True
)
_tfidf_matrix = None


def initialize():
    global _intents_data
    _intents_data = load_intents()
    _rebuild_model()


def _rebuild_model():
    global _all_patterns, _pattern_intent_map, _tfidf_matrix
    _all_patterns = []
    _pattern_intent_map = []

    for intent in _intents_data["intents"]:
        for pattern in intent["patterns"]:
            _all_patterns.append(pattern)
            _pattern_intent_map.append(intent)

    _tfidf_matrix = _vectorizer.fit_transform(_all_patterns)


def find_local_match(user_input, context_history=None):
    user_vector = _vectorizer.transform([user_input])
    similarities = cosine_similarity(user_vector, _tfidf_matrix)
    best_idx = similarities.argmax()
    best_score = float(similarities[0][best_idx])

    if best_score >= SIMILARITY_THRESHOLD:
        intent = _pattern_intent_map[best_idx]
        response = _get_varied_response(intent, context_history)
        
        return {
            "response": response,
            "intent": intent["tag"],
            "score": round(best_score * 100, 1),
            "source": "⚡ Lokal (Cached)",
        }
    return None


def _get_varied_response(intent, context_history=None):
    responses = intent["responses"]
    
    if not context_history or len(context_history) == 0:
        return random.choice(responses)
    
    recent_responses = [msg.get("bot") for msg in context_history[-3:] if msg.get("bot")]
    available_responses = [r for r in responses if r not in recent_responses]
    
    return random.choice(available_responses) if available_responses else random.choice(responses)


def learn_and_save(user_input, answer):
    new_tag = f"auto_learned_{len(_intents_data['intents']) + 1}"
    _intents_data["intents"].append({
        "tag": new_tag,
        "patterns": [user_input],
        "responses": [answer],
    })
    save_intents(_intents_data)
    _rebuild_model()
    return new_tag
