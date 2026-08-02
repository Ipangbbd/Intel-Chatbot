"""Dataset Service - Load and save intents.json"""

import json

INTENTS_FILE = "intents.json"


def load_intents():
    with open(INTENTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_intents(data):
    with open(INTENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
