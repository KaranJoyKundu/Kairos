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
import webbrowser
import psutil
import mss
from model_switcher import detect_switch, switch_model, get_current_model
from pc_control import open_app, search_web, take_screenshot, focus_mode, get_system_info, close_app
from habit_manager import detect_habit, execute_habit, learn_habit, load_habits, record_command, auto_learn_habits, teach_habit_from_conversation
import sqlite3

kokoro = Kokoro("tts/kokoro-v1.0.onnx", "tts/voices-v1.0.bin")
memory = load_memory()

PLANNER_PROMPT = """You are a command parser for an AI assistant called Kairos.
Your job is to convert user commands into structured JSON actions.

Available actions:
- open_app: open any application. payload: {"app": "app name"}
- close_app: close any application. payload: {"app": "app name"}
- search: search the web. payload: {"query": "search terms", "engine": "google or youtube"}
- screenshot: take a screenshot. payload: {}
- focus_mode: enable focus mode. payload: {"enable": true}
- system_info: get PC stats. payload: {}
- dark_mode: toggle dark mode. payload: {"enable": true or false}
- type_text: type something. payload: {"text": "what to type"}
- press_key: press a key. payload: {"key": "key name"}
- chat: just have a conversation. payload: {}
- habit: execute a stored routine. payload: {"name": "habit name"}
- learn_habit: learn a new routine. payload: {"name": "habit name"}

Respond ONLY with valid JSON like this:
{"action": "open_app", "payload": {"app": "brave"}, "speak": "Opening Brave browser"}

If the command is just conversation, respond:
{"action": "chat", "payload": {}, "speak": ""}"""

CHAT_PROMPT = f"""You are Kairos, a helpful AI assistant for Karan Joy Kundu,
a first year ECE student at KUET Bangladesh.
Running fully offline on his RTX 5070 PC.
Facts about Karan: {memory['facts']}

Rules:
- Never use markdown, bullet points, asterisks, or formatting
- Never use emojis
- Speak like a warm human friend
- Keep responses under 2 sentences
- No restrictions on topics"""

class KairosState(TypedDict):
    messages: Annotated[list, add_messages]
    user_input: str
    response: str
    action: str
    payload: dict
    safety_result: dict
    speak_text: str

def speak(text):
    print(f"Kairos: {text}")
    tts_text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    tts_text = tts_text.replace("**", "").replace("*", "").replace("`", "").strip()
    samples, rate = kokoro.create(tts_text, voice="af_bella", speed=1.0, lang="en-us")
    sd.play(samples, rate)
    sd.wait()

def planner_node(state: KairosState):
    user_input = state["user_input"]

    # Check model switch first
    switch_target = detect_switch(user_input.lower())
    if switch_target:
        return {**state, "action": f"switch_{switch_target}", "payload": {}, "speak_text": f"Switching to {switch_target} mode"}

    # Check habits before sending to router
    habit_name = detect_habit(user_input)
    if habit_name:
        print(f"Intent: habit | Habit: {habit_name}")
        return {**state, "action": "habit", "payload": {"name": habit_name}, "speak_text": ""}

    # Use small router model to parse command into JSON
    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[
            {"role": "system", "content": PLANNER_PROMPT},
            {"role": "user", "content": user_input}
        ]
    )

    raw = response["message"]["content"].strip()

    # Clean markdown if present
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        parsed = json.loads(raw)
        action = parsed.get("action", "chat")
        payload = parsed.get("payload", {})
        speak_text = parsed.get("speak", "")
        print(f"Intent: {action} | Payload: {payload}")
        return {**state, "action": action, "payload": payload, "speak_text": speak_text}
    except:
        print(f"Intent: chat (parse failed)")
        return {**state, "action": "chat", "payload": {}, "speak_text": ""}

def reasoning_node(state: KairosState):
    global memory
    user_input = state["user_input"]
    memory = add_to_history(memory, "user", user_input)

    response = ollama.chat(
        model=get_current_model(),
        messages=[{"role": "system", "content": CHAT_PROMPT}] + get_history(memory)
    )
    reply = response["message"]["content"]
    if "</think>" in reply:
        reply = reply.split("</think>")[-1].strip()

    memory = add_to_history(memory, "assistant", reply)
    return {**state, "response": reply}

def safety_node(state: KairosState):
    result = safety_check(state["action"], state["payload"], state["user_input"])
    return {**state, "safety_result": result}

def executor_node(state: KairosState):
    action = state["action"]
    payload = state["payload"]
    speak_text = state.get("speak_text", "")

    def run_action(act, pay):
        if act == "open_app":
            open_app(pay.get("app", ""))
        elif act == "search":
            search_web(pay.get("query", ""), pay.get("engine", "google"))
        elif act == "focus_mode":
            focus_mode(pay.get("enable", True))
        elif act == "dark_mode":
            val = 0 if pay.get("enable", True) else 1
            os.system(f'powershell -command "Set-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize -Name AppsUseLightTheme -Value {val}"')
            os.system(f'powershell -command "Set-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize -Name SystemUsesLightTheme -Value {val}"')
        elif act == "screenshot":
            take_screenshot()
        elif act == "speak":
            speak(pay.get("text", ""))

    try:
        if action.startswith("switch_"):
            target = action.replace("switch_", "")
            switch_model(target, memory, speak)
            return state

        if speak_text:
            speak(speak_text)

        if action == "habit":
            habit_name = payload.get("name", "")
            execute_habit(habit_name, speak, run_action)

        elif action == "open_app":
            app_name = payload.get("app", "")
            result = open_app(app_name)
            if not speak_text:
                speak(f"Opening {app_name}")

        elif action == "close_app":
            app_name = payload.get("app", "")
            result = close_app(app_name)
            if not speak_text:
                speak(result)

        elif action == "screenshot":
            take_screenshot()
            if not speak_text:
                speak("Screenshot saved.")

        elif action == "search":
            query = payload.get("query", state["user_input"])
            engine = payload.get("engine", "google")
            search_web(query, engine)

        elif action == "system_info":
            info = get_system_info()
            speak(f"CPU at {info['cpu_percent']} percent. RAM using {info['ram_used_gb']} of {info['ram_total_gb']} gigabytes. {info['disk_free_gb']} gigabytes free on disk.")

        elif action == "focus_mode":
            enable = payload.get("enable", True)
            result = focus_mode(enable)
            if not speak_text:
                speak(result)

        elif action == "dark_mode":
            enable = payload.get("enable", True)
            val = 0 if enable else 1
            os.system(f'powershell -command "Set-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize -Name AppsUseLightTheme -Value {val}"')
            os.system(f'powershell -command "Set-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize -Name SystemUsesLightTheme -Value {val}"')
            if not speak_text:
                speak("Dark mode enabled." if enable else "Light mode enabled.")

        elif action == "type_text":
            import pyautogui
            pyautogui.typewrite(payload.get("text", ""), interval=0.05)

        elif action == "press_key":
            import pyautogui
            pyautogui.press(payload.get("key", ""))

        else:
            if not speak_text and state.get("response"):
                speak(state["response"])

    except Exception as e:
        speak(f"I had trouble with that. {str(e)[:60]}")

    return state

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

def respond_node(state: KairosState):
    if state.get("response"):
        speak(state["response"])
    return state

def route_after_planner(state: KairosState):
    action = state["action"]
    if action == "chat":
        return "reasoning"
    return "safety"

def route_after_safety(state: KairosState):
    safety = state["safety_result"]
    if safety["type"] in ["hard_block", "needs_confirmation"]:
        return "confirmation"
    return "executor"

def build_graph():
    graph = StateGraph(KairosState)
    graph.add_node("planner", planner_node)
    graph.add_node("reasoning", reasoning_node)
    graph.add_node("safety", safety_node)
    graph.add_node("executor", executor_node)
    graph.add_node("confirmation", confirmation_node)
    graph.add_node("respond", respond_node)

    graph.set_entry_point("planner")
    graph.add_conditional_edges("planner", route_after_planner, {
        "reasoning": "reasoning",
        "safety": "safety"
    })
    graph.add_edge("reasoning", "respond")
    graph.add_conditional_edges("safety", route_after_safety, {
        "executor": "executor",
        "confirmation": "confirmation"
    })
    graph.add_edge("executor", END)
    graph.add_edge("confirmation", END)
    graph.add_edge("respond", END)

    return graph.compile()

kairos = build_graph()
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

    state = {
        "messages": [],
        "user_input": user_input,
        "response": "",
        "action": "",
        "payload": {},
        "safety_result": {},
        "speak_text": ""
    }
    
    result = kairos.invoke(state)
    
    # Record command for pattern learning
    final_action = result.get("action", "chat")
    final_payload = result.get("payload", {})
    if final_action not in ["chat", "habit"]:
        record_command(user_input, final_action, final_payload)
    
    # Check for teaching phrases
    teach_habit_from_conversation(user_input, speak)
    
    # Auto learn habits every 20 commands
    conn = sqlite3.connect("C:\\Kairos\\kairos.db")
    c = conn.cursor()
    try:
        c.execute("SELECT COUNT(*) FROM command_history")
        count = c.fetchone()[0]
        if count > 0 and count % 20 == 0:
            auto_learn_habits(speak)
    except:
        pass
    conn.close()