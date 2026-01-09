import pvporcupine
import pyaudio
import struct

access_key = "decvOQx4QVtCr009iCEv9lc0DiRJOrXgFzkjqTc5u3uB7b+Obmiqsw=="

# Choose 1–5 built-in keywords (can also be custom)
porcupine = pvporcupine.create(
    access_key=access_key,
    keywords=["bumblebee", "grasshopper"]  # change these
)

pa = pyaudio.PyAudio()
stream = pa.open(
    rate=porcupine.sample_rate,
    channels=1,
    format=pyaudio.paInt16,
    input=True,
    frames_per_buffer=porcupine.frame_length
)

# print("🎙️ Listening... Say one of:", porcupine.keywords)

try:
    while True:
        pcm = stream.read(porcupine.frame_length, exception_on_overflow=False)
        pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)

        result = porcupine.process(pcm)
        if result >= 0:
            print(f"✅ Detected: {porcupine.keywords[result]}")

except KeyboardInterrupt:
    print("🛑 Interrupted by user.")
finally:
    stream.stop_stream()
    stream.close()
    pa.terminate()
    porcupine.delete()
