import numpy as np
import sounddevice as sd
import scipy.io.wavfile as wav
from faster_whisper import WhisperModel
from kokoro_onnx import Kokoro
from memory_manager import load_memory, save_memory, add_to_history, get_history, get_greeting
import ollama
import os

print("Loading Whisper...")
whisper = WhisperModel("base", device="cuda", compute_type="float16")

print("Loading Kokoro TTS...")
kokoro = Kokoro("tts/kokoro-v1.0.onnx", "tts/voices-v1.0.bin")

print("Loading memory...")
memory = load_memory()

SYSTEM_PROMPT = f"""You are Kairos, a helpful AI assistant for Karan Joy Kundu,
a first year ECE student at KUET Bangladesh.
You are running fully offline on his RTX 5070 PC.
Be concise, helpful, and friendly. Keep responses under 3 sentences.
Facts about Karan: {memory['facts']}"""

def speak(text):
    print(f"Kairos: {text}")
    samples, rate = kokoro.create(text, voice="af_bella", speed=1.0, lang="en-us")
    sd.play(samples, rate)
    sd.wait()

def think(user_input):
    global memory
    memory = add_to_history(memory, "user", user_input)
    response = ollama.chat(
        model="deepseek-r1:14b",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + get_history(memory)
    )
    reply = response["message"]["content"]
    if "</think>" in reply:
        reply = reply.split("</think>")[-1].strip()
    memory = add_to_history(memory, "assistant", reply)
    return reply

greeting = get_greeting(memory)
speak(greeting)

while True:
    user_input = input("\nYou (type): ").strip()
    if not user_input:
        continue
    if any(word in user_input.lower() for word in ["goodbye", "bye", "shut down", "stop"]):
        speak("Goodbye Karan. See you soon.")
        save_memory(memory)
        break
    response = think(user_input)
    speak(response)