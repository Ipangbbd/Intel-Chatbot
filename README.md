# NLP Chatbot - Enhanced Edition

Chatbot berbasis TF-IDF & Cosine Similarity dengan integrasi Gemini AI, conversation memory, dan dynamic response generation.

![App Preview](image.png)

## Features

### Core
- **Hybrid AI System**: Kombinasi TF-IDF (lokal) + Gemini AI (cloud)
- **Smart Threshold**: Sensitivity disesuaikan (0.70) untuk akurasi lebih baik
- **Auto-Learning**: Bot otomatis belajar dari percakapan baru
- **Flask Web Interface**: UI chatbot yang clean dan responsive

### Advanced
- **Conversation Memory**: Bot ingat 50 percakapan terakhir via file cache
- **Context-Aware Responses**: Bot paham konteks dari chat sebelumnya
- **Dynamic Paraphrasing**: Response bervariasi, tidak statis
- **Response Variation System**: Hindari jawaban yang repetitif
- **Cache Management API**: 4 endpoint untuk kelola memory

## Installation

```bash
# Clone project
cd "Day 2"

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup Gemini API Key
# Create .env file:
GEMINI_API_KEY=your_api_key_here
```

Get API key: https://aistudio.google.com/

## Usage

### Web Interface (Recommended)
```bash
python app.py
```
Open browser: `http://127.0.0.1:5000`

### Terminal Chatbot
```bash
python chatbot.py
```

### Testing
```bash
python test_improvements.py
```

## Architecture

```
User Input → Load History (10 chats)
    ↓
NLP Engine (TF-IDF) - Threshold: 0.70
    ↓
Match (≥ 0.70)?
    ├─ YES → Response + Maybe Paraphrase (30%)
    └─ NO  → Gemini Fallback + Context
        ↓
    Auto-Learn & Save to JSON
        ↓
    Save to Cache → Return Response
```

## API Endpoints

```bash
# Chat
POST /api/chat

# Cache Stats
GET /api/cache/stats

# Get History
GET /api/cache/history?limit=10

# Search
GET /api/cache/search?keyword=AI

# Clear Cache
POST /api/cache/clear
```

## Configuration

### Adjust Sensitivity
```python
# services/nlp_engine.py
SIMILARITY_THRESHOLD = 0.70  # Increase for stricter matching
```

### Adjust Paraphrase Frequency
```python
# app.py - _handle_chat()
should_paraphrase = random.random() < 0.3  # 30% chance
```

### Adjust Cache Size
```python
# services/conversation_cache.py
MAX_CACHE_SIZE = 50  # Max conversations to store
```

## Project Structure

```
Day 2/
├── app.py                      # Flask server + API endpoints
├── chatbot.py                  # Terminal chatbot
├── intents.json                # Q&A dataset
├── conversation_cache.json     # Cache storage (auto-generated)
├── services/
│   ├── nlp_engine.py          # TF-IDF engine
│   ├── gemini_service.py      # Gemini API wrapper
│   ├── dataset_service.py     # Dataset management
│   └── conversation_cache.py  # Memory management
├── templates/
│   └── index.html             # Web UI
└── static/
    ├── style.css              # Styling
    └── script.js              # Frontend logic
```

## Before vs After

| Aspect | Before | After |
|--------|--------|-------|
| Threshold | 0.55 (too sensitive) | 0.70 (optimized) |
| Response | Static from JSON | Dynamic + paraphrased |
| Memory | None | 50 conversations |
| Context | No | Yes (5 chats) |
| Creativity | Repetitive | Varied responses |

## Troubleshooting

**AI too sensitive?**
Increase `SIMILARITY_THRESHOLD` in `nlp_engine.py` (try 0.75-0.80)

**Cache not saving?**
Check file permissions in project folder

**Paraphrase not working?**
- Verify API key in `.env`
- Paraphrase only happens 30% of the time

**Bot forgets context?**
Check if `conversation_cache.json` is updating

## Dependencies

- scikit-learn (TF-IDF & Cosine Similarity)
- Flask (Web server)
- google-genai (Gemini API)
- python-dotenv (Environment variables)

## License

Open source - Free to use and modify
