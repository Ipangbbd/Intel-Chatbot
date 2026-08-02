import json
import random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

THRESHOLD = 0.7
EXIT_COMMANDS = ["keluar", "bye", "exit", "quit"]


def load_intents(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def build_model(intents_data):
    all_patterns = []
    pattern_intent_map = []
    
    for intent in intents_data["intents"]:
        for pattern in intent["patterns"]:
            all_patterns.append(pattern)
            pattern_intent_map.append(intent)
    
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(all_patterns)
    
    return vectorizer, tfidf_matrix, pattern_intent_map


def get_bot_response(user_input, vectorizer, tfidf_matrix, pattern_intent_map):
    user_vector = vectorizer.transform([user_input])
    similarities = cosine_similarity(user_vector, tfidf_matrix)
    
    best_match_index = similarities.argmax()
    best_score = similarities[0][best_match_index]
    
    if best_score < THRESHOLD:
        return "Maaf, aku belum paham pertanyaan itu. Bisa coba tanyakan dengan kata-kata lain?"
    
    matched_intent = pattern_intent_map[best_match_index]
    return random.choice(matched_intent["responses"])


def main():
    print("=" * 50)
    print("🤖 Chatbot NLP (TF-IDF & Cosine Similarity)")
    print("Ketik 'keluar' atau 'bye' untuk mengakhiri.")
    print("=" * 50)
    
    intents_data = load_intents("intents.json")
    vectorizer, tfidf_matrix, pattern_intent_map = build_model(intents_data)
    
    while True:
        user_text = input("\nKamu: ").strip()
        
        if not user_text:
            continue
        
        if user_text.lower() in EXIT_COMMANDS:
            print("Bot: Sampai jumpa lagi! 🚀")
            break
        
        response = get_bot_response(user_text, vectorizer, tfidf_matrix, pattern_intent_map)
        print(f"Bot: {response}")


if __name__ == "__main__":
    main()
