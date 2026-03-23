import sounddevice as sd
import scipy.io.wavfile as wav
import numpy as np
import os

SAMPLE_RATE = 16000
DURATION = 2
OUTPUT_DIR = "C:\\Kairos\\wake_word\\negative"

print("Now recording NEGATIVE samples - do NOT say Hey Kairos.")
print("Say random things like:")
print("  - hey how are you")
print("  - hello there")
print("  - open google")
print("  - what time is it")
print("  - random talking, coughing, background noise")
print("Press Enter before each recording.\n")

for i in range(1, 31):
    input(f"Recording {i}/30 - Press Enter then say something random...")
    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype=np.int16
    )
    sd.wait()
    filename = os.path.join(OUTPUT_DIR, f"negative_{i:03d}.wav")
    wav.write(filename, SAMPLE_RATE, audio)
    print(f"Saved: {filename}")

print("\nDone! All 30 negative samples recorded.")