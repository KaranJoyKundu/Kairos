import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
from faster_whisper import WhisperModel

print("Loading Whisper model on GPU...")
model = WhisperModel("base", device="cuda", compute_type="float16")
print("Model loaded. Recording 5 seconds, say something...")

SAMPLE_RATE = 16000
audio = sd.rec(int(5 * SAMPLE_RATE), samplerate=SAMPLE_RATE, 
               channels=1, dtype=np.int16)
sd.wait()
wav.write("test_audio.wav", SAMPLE_RATE, audio)

print("Transcribing...")
segments, info = model.transcribe("test_audio.wav")
text = " ".join([s.text for s in segments])
print(f"You said: {text}")