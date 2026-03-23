from kokoro_onnx import Kokoro
import sounddevice as sd

kokoro = Kokoro("tts/kokoro-v1.0.onnx", "tts/voices-v1.0.bin")
samples, sample_rate = kokoro.create(
    "Hello Karan. I am Kairos. Your systems are online.",
    voice="af_bella",
    speed=1.0,
    lang="en-us"
)
print("Speaking...")
sd.play(samples, sample_rate)
sd.wait()
print("Done!")