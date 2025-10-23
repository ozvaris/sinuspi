import numpy as np
import wave
import struct

# Parametreler
frekans = 440.0       # Hertz
süre = 1.0            # saniye
örnekleme = 44100     # Hz
genlik = 32767        # 16-bit max değer

# Zaman dizisi
t = np.linspace(0, süre, int(örnekleme * süre), endpoint=False)
veri = (genlik * np.sin(2 * np.pi * frekans * t)).astype(np.int16)

# .wav dosyasına yaz
with wave.open("sine.wav", "w") as wav_file:
    wav_file.setnchannels(1)              # mono
    wav_file.setsampwidth(2)              # 2 byte (16-bit)
    wav_file.setframerate(örnekleme)
    wav_file.writeframes(veri.tobytes())

print("sine.wav oluşturuldu.")
