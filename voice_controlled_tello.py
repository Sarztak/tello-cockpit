from vosk import Model, KaldiRecognizer
import sounddevice as sd
import queue
import json
from djitellopy import Tello
import time

# === VOICE SETUP ===
q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(bytes(indata))

model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(model, 16000)
sd.default.device = 2

# === TELLO SETUP ===
tello = Tello()
tello.connect()
print(f"Battery: {tello.get_battery()}%")
tello.streamoff()  # no video needed
# tello.takeoff()
# time.sleep(2)

print("🎙️ Speak commands: takeoff, land, left, right, forward, back, float, stop")

# === MAIN LOOP ===
with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                       channels=1, callback=callback):
    while True:
        data = q.get()
        if recognizer.AcceptWaveform(data):
            result = json.loads(recognizer.Result())
            text = result.get("text", "").lower()
            if not text:
                continue

            print("Heard:", text)

            if "fly" in text:
                print("🛫 Taking off")
                tello.takeoff()
            elif "land" in text or "down" in text:
                print("🛬 Landing")
                tello.land()
                # break
            elif "left" in text:
                print("⬅️ Moving left")
                tello.move_left(40)
            elif "right" in text:
                print("➡️ Moving right")
                tello.move_right(40)
            elif "forward" in text:
                print("⬆️ Moving forward")
                tello.move_forward(40)
            elif "back" in text or "backward" in text:
                print("⬇️ Moving backward")
                tello.move_back(40)
            elif "stop" in text or "float" in text:
                print("⏸️ Hovering (no command)")
                # no movement — just idles
            elif "kill" in text:
                print("I am dead")
                break
            # else:
            #     print("⚠️ Command not recognized")

# === CLEANUP ===
tello.end()
print("✅ Done.")
