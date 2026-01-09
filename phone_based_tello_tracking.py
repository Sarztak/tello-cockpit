import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

import torch
import cv2
from djitellopy import Tello
import time
import threading

# Stop flag for keyboard exit
stop_flag = False

def keyboard_listener():
    global stop_flag
    input("🔘 Press ENTER in terminal to stop the drone at any time.\n")
    stop_flag = True

# Start keyboard listener thread
threading.Thread(target=keyboard_listener, daemon=True).start()

# Load YOLOv5n model
model = torch.hub.load('ultralytics/yolov5', 'yolov5n', pretrained=True)
model.conf = 0.4

# Init Tello
tello = Tello()
tello.connect()
print(f"Battery: {tello.get_battery()}%")
tello.streamoff()
tello.streamon()
frame_read = tello.get_frame_read()

# Takeoff
tello.takeoff()
time.sleep(2)

# Tracking Parameters
frame_w, frame_h = 320, 240
center_x = frame_w // 2
dead_zone = 10 # changed from 50 -> 10
min_size = 60 # changed from 40 -> 60
max_size = 100
move_amount = 20  # cm
move_interval = 2  # seconds
last_move_time = 0
last_seen_time = time.time()
timeout_duration = 30  # seconds before failsafe landing

print("🎯 Tracking phone. Press 'q' in the window OR ENTER in terminal to stop.")

while True:
    frame = frame_read.frame
    if frame is None:
        continue

    frame = cv2.resize(frame, (frame_w, frame_h))
    results = model(frame)
    results.render()
    output = results.ims[0]
    cv2.imshow("📷 Tello Tracking", output)

    # Handle OpenCV 'q' exit
    key = cv2.waitKey(10) & 0xFF
    if key == ord('q') or stop_flag:
        print("🛑 Stop triggered by user.")
        break

    # Detection logic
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
                print("➡️ Moving LEFT")
                tello.move_left(move_amount)
            elif cx > center_x + dead_zone:
                print("⬅️ Moving RIGHT")
                tello.move_right(move_amount)
            elif box_width < min_size:
                print("⬆️ Moving FORWARD")
                tello.move_forward(move_amount)
            elif box_width > max_size:
                print("⬇️ Moving BACK")
                tello.move_back(move_amount)
            else:
                print("✅ Phone centered. Hovering.")
            last_move_time = now
    else:
        print("⚠️ Phone not detected.")
        if now - last_seen_time > timeout_duration:
            print("⏱️ Timeout reached. Landing for safety.")
            break

# Safe shutdown
tello.land()
tello.streamoff()
tello.end()
cv2.destroyAllWindows()
print("✅ Drone landed. Program finished.")
