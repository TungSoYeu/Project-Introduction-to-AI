import requests
import numpy as np
import wave
import struct

# Generate a dummy 1-second 16kHz mono WAV file
wav_path = "test.wav"
sr = 16000
with wave.open(wav_path, 'wb') as wav_file:
    wav_file.setnchannels(1)
    wav_file.setsampwidth(2)
    wav_file.setframerate(sr)
    for _ in range(sr):
        wav_file.writeframes(struct.pack('<h', 0))

# Send to AI service
url = "http://localhost:5000/analyze"
with open(wav_path, "rb") as f:
    files = {"audio": ("test.wav", f, "audio/wav")}
    response = requests.post(url, files=files)

print("Status:", response.status_code)
print("Response:", response.text)
