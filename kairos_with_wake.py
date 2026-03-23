import numpy as np
import sounddevice as sd
import scipy.io.wavfile as wav
from faster_whisper import WhisperModel
from kokoro_onnx import Kokoro
from openwakeword.model import Model
import ollama
import os

print("Loading Whisper...")
whisper = WhisperModel("base", device="cuda", compute_type="float16")

print("Loading Kokoro TTS...")
kokoro = Kokoro("tts/kokoro-v1.0.onnx", "tts/voices-v1.0.bin")

print("Loading wake word model...")
oww = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")

SYSTEM_PROMPT = """You are Kairos, a helpful AI assistant for Karan Joy Kundu,
a first year ECE student at KUET Bangladesh.
You are running fully offline on his RTX 5070 PC.
Be concise, helpful, and friendly. Keep responses under 3 sentences."""

conversation = []

def speak(text):
    print(f"Kairos: {text}")
    samples, rate = kokoro.create(text, voice="af_bella", speed=1.0, lang="en-us")
    sd.play(samples, rate)
    sd.wait()

def listen_command():
    print("Listening for your command...")
    SAMPLE_RATE = 16000
    audio = sd.rec(int(5 * SAMPLE_RATE), samplerate=SAMPLE_RATE,
                   channels=1, dtype=np.int16)
    sd.wait()
    wav.write("C:\\Kairos\\temp_audio.wav", SAMPLE_RATE, audio)
    segments, _ = whisper.transcribe("C:\\Kairos\\temp_audio.wav")
    text = " ".join([s.text for s in segments]).strip()
    return text

def think(user_input):
    conversation.append({"role": "user", "content": user_input})
    response = ollama.chat(
        model="deepseek-r1:14b",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + conversation
    )
    reply = response["message"]["content"]
    if "</think>" in reply:
        reply = reply.split("</think>")[-1].strip()
    conversation.append({"role": "assistant", "content": reply})
    return reply

CHUNK = 1280
SAMPLE_RATE = 16000

speak("Kairos is online. Say Hey Jarvis to activate me.")
print("Waiting for wake word...")

def audio_callback(indata, frames, time, status):
    audio_chunk = np.frombuffer(indata, dtype=np.int16)
    oww.predict(audio_chunk)
    for model_name, score in oww.prediction_buffer.items():
        if score[-1] > 0.5:
            print(f"Wake word detected! Score: {score[-1]:.2f}")
            oww.prediction_buffer[model_name] = [0] * len(score)
            speak("Yes Karan?")
            command = listen_command()
            if command:
                print(f"You said: {command}")
                if any(w in command.lower() for w in ["goodbye", "bye", "shut down", "stop"]):
                    speak("Goodbye Karan.")
                    raise KeyboardInterrupt
                response = think(command)
                speak(response)
            print("Waiting for wake word...")

with sd.RawInputStream(samplerate=SAMPLE_RATE, channels=1,
                       dtype="int16", blocksize=CHUNK,
                       callback=audio_callback):
    try:
        while True:
            sd.sleep(100)
    except KeyboardInterrupt:
        print("Kairos shutting down.")