"""Context Save Service - Save and load conversation contexts"""

import os
import json
from datetime import datetime

CONTEXTS_DIR = "saved_contexts"


def get_all_contexts():
    os.makedirs(CONTEXTS_DIR, exist_ok=True)
    
    contexts = []
    for filename in os.listdir(CONTEXTS_DIR):
        if filename.endswith('.json'):
            filepath = os.path.join(CONTEXTS_DIR, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    contexts.append({
                        'id': filename.replace('.json', ''),
                        'name': data.get('name', 'Untitled'),
                        'created_at': data.get('created_at'),
                        'message_count': len(data.get('messages', []))
                    })
            except:
                continue
    
    contexts.sort(key=lambda x: x['created_at'], reverse=True)
    return contexts


def save_context(name, messages):
    os.makedirs(CONTEXTS_DIR, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    context_id = f"context_{timestamp}"
    filename = f"{context_id}.json"
    filepath = os.path.join(CONTEXTS_DIR, filename)
    
    context_data = {
        'id': context_id,
        'name': name,
        'created_at': datetime.now().isoformat(),
        'messages': messages
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(context_data, f, ensure_ascii=False, indent=2)
    
    return context_id


def load_context(context_id):
    filepath = os.path.join(CONTEXTS_DIR, f"{context_id}.json")
    
    if not os.path.exists(filepath):
        return None
    
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def delete_context(context_id):
    filepath = os.path.join(CONTEXTS_DIR, f"{context_id}.json")
    
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False


def rename_context(context_id, new_name):
    filepath = os.path.join(CONTEXTS_DIR, f"{context_id}.json")
    
    if not os.path.exists(filepath):
        return False
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    data['name'] = new_name
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return True
