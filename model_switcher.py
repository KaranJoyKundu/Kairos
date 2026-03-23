import ollama
import json
from memory_manager import load_memory, get_history

MODELS = {
    "reasoning": "deepseek-r1:14b",
    "vision": "qwen2.5vl:7b",
    "coder": "qwen2.5-coder:14b",
    "fast": "qwen2.5:1.5b",
    "router": "qwen2.5:1.5b"
}

SWITCH_KEYWORDS = {
    "reasoning": ["switch to reasoning", "use reasoning", "normal mode", "go back to normal"],
    "vision": ["switch to vision", "use vision", "look at screen", "vision mode"],
    "coder": ["switch to coder", "use coder", "coding mode", "write code"],
    "fast": ["switch to fast", "fast mode", "quick answer"],
}

current_model = "reasoning"

def detect_switch(user_input: str):
    text = user_input.lower()
    for model_name, keywords in SWITCH_KEYWORDS.items():
        if any(k in text for k in keywords):
            return model_name
    return None

def switch_model(target: str, memory: dict, speak_func):
    global current_model
    if target not in MODELS:
        speak_func(f"I do not have a {target} mode.")
        return current_model

    if target == current_model:
        speak_func(f"Already using {target} mode.")
        return current_model

    # Build context handoff
    history = get_history(memory)
    context_summary = ""
    if history:
        last_exchanges = history[-4:]
        context_summary = " ".join([m["content"] for m in last_exchanges])[:200]

    current_model = target
    speak_func(f"Switching to {target} mode. Context carried over.")
    print(f"Model switched to: {MODELS[target]}")
    return current_model

def get_current_model():
    return MODELS.get(current_model, MODELS["reasoning"])

def get_current_model_name():
    return current_model