import json
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from memory_manager import load_memory, save_memory, add_to_history, get_history, get_greeting
from safety import safety_check, confirm_action
import ollama
import sounddevice as sd
from kokoro_onnx import Kokoro
import subprocess
import os
import re

# Initialize TTS
kokoro = Kokoro("tts/kokoro-v1.0.onnx", "tts/voices-v1.0.bin")

# Load memory
memory = load_memory()

SYSTEM_PROMPT = f"""You are Kairos, a helpful AI assistant for Karan Joy Kundu,
a first year ECE student at KUET Bangladesh.
You are running fully offline on his RTX 5070 PC.
Facts about Karan: {memory['facts']}

IMPORTANT RULES:
- Never use markdown, bullet points, asterisks, or formatting of any kind
- Never use emojis
- Speak naturally like a human friend, conversational and warm
- Keep responses under 2 sentences
- When performing PC actions respond ONLY in this exact JSON format with no extra text:
{{"text": "what you say out loud", "action": "open_app", "payload": {{"app": "notepad.exe"}}}}
- For screenshots: {{"text": "Taking screenshot", "action": "screenshot", "payload": {{}}}}
- For focus mode: {{"text": "Enabling focus mode", "action": "focus_mode", "payload": {{}}}}
- For normal chat just respond naturally with no JSON"""


# State definition
class KairosState(TypedDict):
    messages: Annotated[list, add_messages]
    user_input: str
    response: str
    action: str
    payload: dict
    safety_result: dict
    retry_count: int

def speak(text):
    print(f"Kairos: {text}")
    # Remove emojis
    tts_text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    # Clean punctuation artifacts
    tts_text = tts_text.replace("**", "").replace("*", "").replace("`", "")
    tts_text = tts_text.strip()
    samples, rate = kokoro.create(tts_text, voice="af_bella", speed=1.0, lang="en-us")
    sd.play(samples, rate)
    sd.wait()

# Node 1: Router - classify intent
def router_node(state: KairosState):
    user_input = state["user_input"].lower()
    
    if any(w in user_input for w in ["screenshot", "capture screen", "take a picture of screen"]):
        intent = "screenshot"
    elif any(w in user_input for w in ["open ", "launch ", "start "]):
        intent = "open_app"
    elif any(w in user_input for w in ["focus mode", "focus on", "block games"]):
        intent = "focus_mode"
    elif any(w in user_input for w in ["email", "gmail", "mail"]):
        intent = "email"
    elif any(w in user_input for w in ["dark mode", "light mode"]):
        intent = "system"
    else:
        intent = "chat"
    
    print(f"Intent: {intent}")
    return {**state, "action": intent}
# Node 2: Reasoning - think about what to do
def reasoning_node(state: KairosState):
    global memory
    user_input = state["user_input"]
    memory = add_to_history(memory, "user", user_input)

    response = ollama.chat(
        model="deepseek-r1:14b",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + get_history(memory),
        options={"keep_alive": 0}
    )
    reply = response["message"]["content"]
    if "</think>" in reply:
        reply = reply.split("</think>")[-1].strip()


   # Try to parse JSON action
    action = ""
    payload = {}
    text = reply
    try:
        # Clean up markdown code blocks if present
        clean = reply.strip()
        if "```" in clean:
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        clean = clean.strip()
        if clean.startswith("{"):
            parsed = json.loads(clean)
            text = parsed.get("text", reply)
            action = parsed.get("action", "")
            payload = parsed.get("payload", {})
    except:
        pass

    memory = add_to_history(memory, "assistant", text)
    return {**state, "response": text, "action": action, "payload": payload}

# Node 3: Safety check
def safety_node(state: KairosState):
    result = safety_check(state["action"], state["payload"], state["user_input"])
    return {**state, "safety_result": result}

# Node 4: Execute action
def executor_node(state: KairosState):
    action = state["action"]
    payload = state["payload"]

    try:
        if action == "open_app":
            app = payload.get("app", "")
            if app:
                subprocess.Popen(app)
                speak(f"Opening {app}")

        elif action == "screenshot" or "screenshot" in state.get("user_input", "").lower():
            import mss
            with mss.mss() as sct:
                sct.shot(output="C:\\Kairos\\screenshot.png")
            speak("Screenshot taken and saved.")
            return state

        elif action == "focus_mode":
            # Dark mode via PowerShell
            os.system('powershell -command "Set-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize -Name AppsUseLightTheme -Value 0"')
            speak("Focus mode activated. Dark mode enabled.")

        else:
            speak(state["response"])

    except Exception as e:
        speak(f"I had trouble with that. {str(e)[:50]}")

    return state

# Node 5: Confirmation handler
def confirmation_node(state: KairosState):
    safety = state["safety_result"]
    if safety["type"] == "hard_block":
        speak(safety["reason"])
    elif safety["type"] == "needs_confirmation":
        speak(f"I want to {state['action']}. Shall I proceed? Type yes or no.")
        user_confirm = input("You: ").strip().lower()
        if user_confirm == "yes":
            confirm_action(safety["action_id"], state["action"], state["payload"])
            return executor_node(state)
        else:
            speak("Cancelled.")
    return state

# Node 6: Respond
def respond_node(state: KairosState):
    if state["response"]:
        speak(state["response"])
    return state

# Routing logic
def route_after_safety(state: KairosState):
    safety = state["safety_result"]
    if safety["type"] == "hard_block":
        return "confirmation"
    elif safety["type"] == "needs_confirmation":
        return "confirmation"
    elif state["action"] in ["open_app", "screenshot", "focus_mode"]:
        return "executor"
    else:
        return "respond"

# Build the graph
def build_graph():
    graph = StateGraph(KairosState)
    graph.add_node("router", router_node)
    graph.add_node("reasoning", reasoning_node)
    graph.add_node("safety", safety_node)
    graph.add_node("executor", executor_node)
    graph.add_node("confirmation", confirmation_node)
    graph.add_node("respond", respond_node)

    graph.set_entry_point("router")
    graph.add_edge("router", "reasoning")
    graph.add_edge("reasoning", "safety")
    graph.add_conditional_edges("safety", route_after_safety, {
        "executor": "executor",
        "confirmation": "confirmation",
        "respond": "respond"
    })
    graph.add_edge("executor", END)
    graph.add_edge("confirmation", END)
    graph.add_edge("respond", END)

    return graph.compile()

kairos = build_graph()

# Main loop
greeting = get_greeting(memory)
speak(greeting)

while True:
    user_input = input("\nYou (type): ").strip()
    if not user_input:
        continue
    if any(w in user_input.lower() for w in ["goodbye", "bye", "shut down", "stop"]):
        speak("Goodbye Karan. See you soon.")
        save_memory(memory)
        break

    retry_count = 0
    state = {
        "messages": [],
        "user_input": user_input,
        "response": "",
        "action": "",
        "payload": {},
        "safety_result": {},
        "retry_count": retry_count
    }

    result = kairos.invoke(state)