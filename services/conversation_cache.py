"""Conversation Cache - Memory management for chatbot"""

import json
import os
from datetime import datetime

CACHE_FILE = "conversation_cache.json"
MAX_CACHE_SIZE = 50


class ConversationCache:
    def __init__(self):
        self.cache_file = CACHE_FILE
        self.conversations = []
        self._load_cache()
    
    def _load_cache(self):
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.conversations = data.get('conversations', [])
                    print(f"[CACHE] Loaded {len(self.conversations)} percakapan dari cache.")
            except Exception as e:
                print(f"[WARN] Gagal load cache: {e}")
                self.conversations = []
        else:
            self.conversations = []
    
    def _save_cache(self):
        try:
            if len(self.conversations) > MAX_CACHE_SIZE:
                self.conversations = self.conversations[-MAX_CACHE_SIZE:]
            
            cache_data = {
                'last_updated': datetime.now().isoformat(),
                'total_conversations': len(self.conversations),
                'conversations': self.conversations
            }
            
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[WARN] Gagal save cache: {e}")
    
    def add_message(self, user_input, bot_response, metadata=None):
        entry = {
            'timestamp': datetime.now().isoformat(),
            'user': user_input,
            'bot': bot_response
        }
        
        if metadata:
            entry['metadata'] = metadata
        
        self.conversations.append(entry)
        self._save_cache()
    
    def get_recent_history(self, count=10):
        return self.conversations[-count:] if self.conversations else []
    
    def get_full_history(self):
        return self.conversations
    
    def clear_cache(self):
        self.conversations = []
        self._save_cache()
        print("[CACHE] Cache percakapan telah dihapus.")
    
    def get_cache_stats(self):
        return {
            'total_conversations': len(self.conversations),
            'cache_size_kb': os.path.getsize(self.cache_file) / 1024 if os.path.exists(self.cache_file) else 0,
            'oldest_conversation': self.conversations[0]['timestamp'] if self.conversations else None,
            'newest_conversation': self.conversations[-1]['timestamp'] if self.conversations else None
        }
    
    def search_in_history(self, keyword, limit=5):
        keyword_lower = keyword.lower()
        results = []
        
        for conv in reversed(self.conversations):
            user_text = conv.get('user', '').lower()
            bot_text = conv.get('bot', '').lower()
            
            if keyword_lower in user_text or keyword_lower in bot_text:
                results.append(conv)
                if len(results) >= limit:
                    break
        
        return results


_cache_instance = None


def get_cache():
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = ConversationCache()
    return _cache_instance
