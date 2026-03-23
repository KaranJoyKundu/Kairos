from openwakeword.train import train
import os

train(
    model_name="hey_kairos",
    positive_reference_clips=["C:\\Kairos\\wake_word\\positive"],
    negative_reference_clips=["C:\\Kairos\\wake_word\\negative"],
    output_dir="C:\\Kairos\\wake_word\\model",
    epochs=100,
)

print("Training complete! Model saved to C:\\Kairos\\wake_word\\model")