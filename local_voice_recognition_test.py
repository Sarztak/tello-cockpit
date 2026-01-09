from vosk import Model, KaldiRecognizer
import sounddevice as sd
import queue
import json

q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status, flush=True)
    q.put(bytes(indata))

# Load Vosk model (adjust path if needed)
model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(model, 16000)
sd.default.device = 2

# Open mic stream
with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                       channels=1, callback=callback):
    print("🎙️ Speak into the mic... Say 'takeoff', 'land', 'left', 'right', etc.")
    while True:
        data = q.get()
        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "")
            if text:
                print("Heard:", text)
                if "takeoff" in text:
                    print("🛫 Command: TAKEOFF")
                elif "land" in text or "down" in text:
                    print("🛬 Command: LAND")
                elif "left" in text:
                    print("⬅️ Command: LEFT")
                elif "right" in text:
                    print("➡️ Command: RIGHT")
                elif "forward" in text:
                    print("⬆️ Command: FORWARD")
                elif "back" in text or "backward" in text:
                    print("⬇️ Command: BACK")
                elif "stop" in text or "float" in text or "stay" in text:
                    print("⏸️ Command: HOVER")
