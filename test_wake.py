import openwakeword
from openwakeword.model import Model
import pyaudio
import numpy as np

openwakeword.utils.download_models()

model = Model(wakeword_models=["hey_jarvis"])

p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16, channels=1, 
                rate=16000, input=True, frames_per_buffer=1280)

print("Listening... say 'Hey Jarvis' to test")

while True:
    audio = np.frombuffer(stream.read(1280), dtype=np.int16)
    prediction = model.predict(audio)
    if prediction["hey_jarvis"] > 0.5:
        print("Wake word detected!")