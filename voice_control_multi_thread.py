import queue
import threading
import time
import json

from vosk import Model, KaldiRecognizer
import sounddevice as sd
from djitellopy import Tello

# === Voice recognition setup ===
model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(model, 16000)
sd.default.device = 2

command_queue = queue.Queue()

def listen_for_voice():
    def audio_callback(indata, frames, time_, status):
        if status:
            print(f"[Audio Warning] {status}")
        q.put(bytes(indata))

    q = queue.Queue()
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                           channels=1, callback=audio_callback):
        print("🎙️ Listening for commands (say 'fly', 'land', 'left', etc.)")
        while True:
            data = q.get()
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").lower().strip()
                if text:
                    print("Heard:", text)
                    command_queue.put(text)

# === Tello drone setup ===
tello = Tello()
tello.connect()
print(f"[Battery] {tello.get_battery()}%")
tello.streamoff()

# === Start voice listener thread ===
listener_thread = threading.Thread(target=listen_for_voice, daemon=True)
listener_thread.start()

# === Main drone control loop ===
try:
    while True:
        if not command_queue.empty():
            text = command_queue.get()

            if "kill" in text:
                print("💀 Kill switch triggered. Ending session.")
                break

            elif "fly" in text or "takeoff" in text:
                print("🛫 Taking off")
                tello.takeoff()

            elif "land" in text or "down" in text:
                print("🛬 Landing")
                tello.land()

            elif "left" in text or "l" in text:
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
                print("⏸️ Hovering (no movement)")

            else:
                print(f"⚠️ Unrecognized command: {text}")

        time.sleep(0.1)

except KeyboardInterrupt:
    print("🛑 Interrupted by keyboard.")

# === Cleanup ===
tello.land()
tello.end()
print("✅ Drone session ended.")
