import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

import torch
import cv2
from djitellopy import Tello
import time

# Load model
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

# Params
frame_w, frame_h = 320, 240
center_x = frame_w // 2
dead_zone = 80  # pixels tolerance around center
min_size = 80   # min width of box
max_size = 200  # max width of box
last_move_time = 0
move_interval = 1.5  # seconds between moves

while True:
    frame = frame_read.frame
    if frame is None:
        continue

    frame = cv2.resize(frame, (frame_w, frame_h))
    results = model(frame)
    results.render()
    output = results.ims[0]
    cv2.imshow("Tracking", output)

    detected = results.pandas().xyxy[0]
    phone = detected[detected['name'] == 'cell phone']

    now = time.time()

    if not phone.empty:
        x1, y1, x2, y2 = map(int, phone.iloc[0][['xmin', 'ymin', 'xmax', 'ymax']])
        cx = (x1 + x2) // 2
        box_width = x2 - x1

        if now - last_move_time > move_interval:
            if cx < center_x - dead_zone:
                print("Moving LEFT")
                tello.move_left(20)
            elif cx > center_x + dead_zone:
                print("Moving RIGHT")
                tello.move_right(20)
            elif box_width < min_size:
                print("Moving FORWARD")
                tello.move_forward(20)
            elif box_width > max_size:
                print("Moving BACK")
                tello.move_back(20)
            else:
                print("Phone centered. Hovering.")
            last_move_time = now
    else:
        print("No phone detected. Hovering.")

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
tello.land()
tello.streamoff()
tello.end()
cv2.destroyAllWindows()
