import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

import threading
import queue
import time
import json
import struct
import cv2
import torch
import sounddevice as sd
from vosk import Model, KaldiRecognizer
from djitellopy import Tello

# === Global state flags ===
command_queue = queue.Queue()
follow_mode = False
stop_flag = False

# === Load YOLOv5n for object tracking ===
tracking_model = torch.hub.load('ultralytics/yolov5', 'yolov5n', pretrained=True)
tracking_model.conf = 0.4

# === Load Vosk voice recognizer ===
voice_model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(voice_model, 16000)
sd.default.device = 2  # Adjust for your AirPods input index

# === Setup Tello ===
tello = Tello()
tello.connect()
print(f"[Battery] {tello.get_battery()}%")
tello.streamoff()
tello.streamon()
frame_read = tello.get_frame_read()

# === Voice input thread ===
def listen_for_voice():
    def audio_callback(indata, frames, time_, status):
        if status:
            print(f"[Audio Warning] {status}")
        q.put(bytes(indata))

    q = queue.Queue()
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                           channels=1, callback=audio_callback):
        print("🎙️ Voice command mode started.")
        while True:
            data = q.get()
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").lower().strip()
                if text:
                    print("🎧 Heard:", text)
                    command_queue.put(text)

# === Object tracking thread ===
def track_object():
    global follow_mode, stop_flag
    frame_w, frame_h = 320, 240
    center_x = frame_w // 2
    dead_zone = 50
    min_size = 40
    max_size = 100
    move_amount = 40
    move_interval = 2
    last_move_time = 0
    last_seen_time = time.time()
    timeout_duration = 30

    print("📷 Tracking mode ON")
    while follow_mode and not stop_flag:
        frame = frame_read.frame
        if frame is None:
            continue

        frame = cv2.resize(frame, (frame_w, frame_h))
        results = tracking_model(frame)
        results.render()
        cv2.imshow("📷 Tracking Feed", results.ims[0])

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

        detected = results.pandas().xyxy[0]
        phone = detected[detected['name'] == 'cell phone']
        now = time.time()

        if not phone.empty:
            last_seen_time = now
            x1, y1, x2, y2 = map(int, phone.iloc[0][['xmin', 'ymin', 'xmax', 'ymax']])
            cx = (x1 + x2) // 2
            box_width = x2 - x1

            if now - last_move_time > move_interval:
                if cx < center_x - dead_zone:
                    tello.move_left(move_amount)
                elif cx > center_x + dead_zone:
                    tello.move_right(move_amount)
                elif box_width < min_size:
                    tello.move_forward(move_amount)
                elif box_width > max_size:
                    tello.move_back(move_amount)
                else:
                    print("✅ Centered")
                last_move_time = now
        else:
            print("⚠️ No object detected")
            if now - last_seen_time > timeout_duration:
                print("⏱️ Timeout reached. Stopping follow mode.")
                follow_mode = False
                break

    cv2.destroyWindow("📷 Tracking Feed")
    print("📷 Tracking mode OFF")

# === Voice command execution loop ===
def control_loop():
    global follow_mode, stop_flag

    while not stop_flag:
        if not command_queue.empty():
            text = command_queue.get()

            if "kill" in text:
                print("💀 Kill switch")
                stop_flag = True
                break

            elif "fly" in text or "takeoff" in text:
                tello.takeoff()

            elif "land" in text or "down" in text:
                tello.land()

            elif "left" in text or text == "l":
                tello.move_left(40)

            elif "right" in text:
                tello.move_right(40)

            elif "forward" in text:
                tello.move_forward(40)

            elif "back" in text or "backward" in text:
                tello.move_back(40)

            elif "stop" in text or "float" in text:
                print("⏸️ Hover")

            elif "follow" in text:
                if not follow_mode:
                    follow_mode = True
                    threading.Thread(target=track_object, daemon=True).start()

            elif "stop following" in text:
                follow_mode = False

            else:
                print(f"⚠️ Unknown command: {text}")

        time.sleep(0.1)

# === Start threads ===
listener_thread = threading.Thread(target=listen_for_voice, daemon=True)
listener_thread.start()

control_loop()

# === Cleanup ===
tello.land()
tello.streamoff()
tello.end()
print("✅ Drone session ended.")
