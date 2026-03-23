import json
import os
from datetime import datetime

MEMORY_FILE = "C:\\Kairos\\kairos_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {
        "history": [],
        "facts": {
            "name": "Karan Joy Kundu",
            "university": "KUET",
            "department": "ECE",
            "year": "1st year 2nd semester",
            "location": "Bangladesh"
        },
        "last_seen": None
    }

def save_memory(memory):
    memory["last_seen"] = datetime.now().isoformat()
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

def add_to_history(memory, role, content):
    memory["history"].append({
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    })
    # Keep only last 20 exchanges
    if len(memory["history"]) > 20:
        memory["history"] = memory["history"][-20:]
    save_memory(memory)
    return memory

def get_history(memory):
    return [{"role": h["role"], "content": h["content"]} 
            for h in memory["history"]]

def get_greeting(memory):
    if not memory["last_seen"]:
        return "First time setup complete. Hello Karan!"
    
    last = datetime.fromisoformat(memory["last_seen"])
    now = datetime.now()
    hours_away = (now - last).seconds // 3600
    hour = now.hour

    if 5 <= hour < 12:
        time_greeting = "Good morning"
    elif 12 <= hour < 17:
        time_greeting = "Good afternoon"
    elif 17 <= hour < 21:
        time_greeting = "Good evening"
    else:
        time_greeting = "Hey, up late"

    if hours_away < 1:
        return f"Welcome back Karan."
    elif hours_away < 4:
        return f"{time_greeting} Karan, back at it."
    elif 5 <= hour < 9:
        return f"{time_greeting} Karan."
    else:
        return f"{time_greeting} Karan."