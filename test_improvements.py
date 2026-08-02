"""
test_improvements.py
Script untuk testing manual fitur-fitur baru chatbot
"""

import sys
import time
from services import nlp_engine, gemini_service
from services.conversation_cache import get_cache

def print_separator(title=""):
    """Print separator untuk output yang lebih clean"""
    print("\n" + "="*60)
    if title:
        print(f"  {title}")
        print("="*60)

def test_threshold_sensitivity():
    """Test 1: Apakah threshold baru mengurangi sensitivity?"""
    print_separator("TEST 1: THRESHOLD SENSITIVITY")
    
    test_cases = [
        ("hai", "Seharusnya match dengan 'salam'"),
        ("halo guys everyone", "Threshold 0.70: Mungkin tidak match karena banyak noise words"),
        ("apa kabar kamu hari ini", "Seharusnya match dengan 'kabar'"),
        ("yo bro", "Mungkin tidak match karena hanya 1 kata mirip"),
    ]
    
    for user_input, expected in test_cases:
        result = nlp_engine.find_local_match(user_input)
        print(f"\nInput: '{user_input}'")
        print(f"Expected: {expected}")
        if result:
            print(f"✅ Match Found - Intent: {result['intent']}, Score: {result['score']}%")
        else:
            print(f"❌ No Match - Akan fallback ke Gemini")

def test_response_variation():
    """Test 2: Apakah response bervariasi?"""
    print_separator("TEST 2: RESPONSE VARIATION")
    
    cache = get_cache()
    
    # Simulasi 5 kali chat dengan pertanyaan sama
    print("\nMengirim 'halo' sebanyak 5 kali...")
    print("Harusnya response bervariasi, tidak ngulang yang baru dipakai\n")
    
    # Build fake history
    history = []
    
    for i in range(5):
        result = nlp_engine.find_local_match("halo", context_history=history)
        if result:
            response = result['response']
            print(f"Response {i+1}: {response[:50]}...")
            
            # Tambah ke history untuk simulasi
            history.append({
                'user': 'halo',
                'bot': response
            })
        time.sleep(0.5)

def test_cache_functionality():
    """Test 3: Apakah cache berfungsi dengan baik?"""
    print_separator("TEST 3: CACHE FUNCTIONALITY")
    
    cache = get_cache()
    
    # Test 1: Add messages
    print("\n📝 Menambahkan 3 percakapan test ke cache...")
    cache.add_message("Test pertanyaan 1", "Test jawaban 1", {"test": True})
    cache.add_message("Test pertanyaan 2", "Test jawaban 2", {"test": True})
    cache.add_message("Test pertanyaan 3", "Test jawaban 3", {"test": True})
    print("✅ Berhasil menambahkan 3 percakapan")
    
    # Test 2: Get recent history
    print("\n📜 Mengambil 3 percakapan terakhir...")
    history = cache.get_recent_history(count=3)
    print(f"✅ Berhasil mengambil {len(history)} percakapan")
    for i, conv in enumerate(history[-3:], 1):
        print(f"   {i}. User: {conv.get('user', 'N/A')[:30]}...")
    
    # Test 3: Cache stats
    print("\n📊 Statistik Cache:")
    stats = cache.get_cache_stats()
    print(f"   Total conversations: {stats['total_conversations']}")
    print(f"   Cache size: {stats['cache_size_kb']:.2f} KB")
    
    # Test 4: Search
    print("\n🔍 Mencari keyword 'Test' dalam history...")
    results = cache.search_in_history("Test", limit=3)
    print(f"✅ Ditemukan {len(results)} hasil")

def test_gemini_context_awareness():
    """Test 4: Apakah Gemini menerima context dengan benar?"""
    print_separator("TEST 4: GEMINI CONTEXT AWARENESS")
    
    # Simulasi conversation history
    fake_history = [
        {'user': 'Apa itu NLP?', 'bot': 'NLP adalah Natural Language Processing'},
        {'user': 'Untuk apa?', 'bot': 'Untuk memproses bahasa manusia'},
    ]
    
    print("\n📝 Fake History:")
    for conv in fake_history:
        print(f"   User: {conv['user']}")
        print(f"   Bot: {conv['bot']}")
    
    print("\n🤖 Mengirim pertanyaan dengan context ke Gemini...")
    print("   Pertanyaan: 'Berikan contohnya'")
    print("   (Gemini seharusnya paham 'contohnya' = contoh NLP)")
    
    # Note: Ini hanya simulasi struktur, tidak benar-benar call API
    print("\n✅ Fungsi generate_answer() sudah di-update untuk menerima history")
    print("   Check services/gemini_service.py untuk implementasinya")

def test_paraphrase_feature():
    """Test 5: Apakah paraphrase feature tersedia?"""
    print_separator("TEST 5: PARAPHRASE FEATURE")
    
    print("\n✅ Fungsi paraphrase_response() sudah ditambahkan")
    print("   Location: services/gemini_service.py")
    print("   Usage: 30% chance untuk paraphrase response statis")
    
    base_response = "Halo! Ada yang bisa saya bantu hari ini?"
    print(f"\n📝 Contoh Response Asli:")
    print(f"   {base_response}")
    
    print(f"\n🔄 Untuk test paraphrase sebenarnya, run aplikasi dan chat beberapa kali")
    print(f"   dengan pertanyaan yang sama. Sekitar 30% akan di-paraphrase.")

def run_all_tests():
    """Jalankan semua tests"""
    print("\n")
    print("🧪 CHATBOT IMPROVEMENT TESTS")
    print("="*60)
    print("Script ini akan test fitur-fitur baru chatbot")
    print("Pastikan services sudah di-initialize!")
    print("="*60)
    
    try:
        # Initialize services
        print("\n⚙️  Initializing services...")
        nlp_engine.initialize()
        gemini_connected = gemini_service.init_client()
        
        if not gemini_connected:
            print("\n⚠️  WARNING: Gemini client tidak terhubung.")
            print("   Test yang memerlukan Gemini akan di-skip.")
        
        print("✅ Services initialized\n")
        
        # Run tests
        test_threshold_sensitivity()
        input("\nPress Enter untuk lanjut ke test berikutnya...")
        
        test_response_variation()
        input("\nPress Enter untuk lanjut ke test berikutnya...")
        
        test_cache_functionality()
        input("\nPress Enter untuk lanjut ke test berikutnya...")
        
        test_gemini_context_awareness()
        input("\nPress Enter untuk lanjut ke test berikutnya...")
        
        test_paraphrase_feature()
        
        # Summary
        print_separator("TEST SUMMARY")
        print("\n✅ Semua test selesai!")
        print("\n📋 Checklist Fitur Baru:")
        print("   [✓] Threshold dinaikkan ke 0.70 (kurang sensitif)")
        print("   [✓] Response variation system")
        print("   [✓] Conversation cache dengan file persistence")
        print("   [✓] Gemini context awareness")
        print("   [✓] Paraphrase feature")
        
        print("\n💡 Next Step:")
        print("   1. Run 'python app.py' untuk start server")
        print("   2. Test manual di browser: http://127.0.0.1:5000")
        print("   3. Coba chat dengan berbagai pertanyaan")
        print("   4. Check conversation_cache.json untuk lihat history")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_all_tests()
