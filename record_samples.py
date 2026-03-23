import sounddevice as sd
import scipy.io.wavfile as wav
import numpy as np
import os

SAMPLE_RATE = 16000
DURATION = 2
OUTPUT_DIR = "C:\\Kairos\\wake_word\\positive"

print("We will record Hey Kairos 30 times.")
print("Say it naturally each time, vary your tone slightly.")
print("Press Enter before each recording.\n")

for i in range(1, 31):
    input(f"Recording {i}/30 - Press Enter then say Hey Kairos...")
    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype=np.int16
    )
    sd.wait()
    filename = os.path.join(OUTPUT_DIR, f"hey_kairos_{i:03d}.wav")
    wav.write(filename, SAMPLE_RATE, audio)
    print(f"Saved: {filename}")

print("\nDone! All 30 samples recorded.")