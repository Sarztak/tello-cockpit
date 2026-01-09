import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

import torch
import cv2
from djitellopy import Tello

# Load YOLOv5n (nano model)
model = torch.hub.load('ultralytics/yolov5', 'yolov5n', pretrained=True)
model.conf = 0.4  # Confidence threshold

# Init Tello
tello = Tello()
tello.connect()
tello.streamoff()
tello.streamon()
frame_read = tello.get_frame_read()

print("Looking for a phone... Press 'q' to quit.")

while True:
    frame = frame_read.frame
    if frame is None:
        continue

    # Resize for speed
    small_frame = cv2.resize(frame, (640, 480))

    # Inference
    results = model(small_frame)

    # Draw boxes
    results.render()
    output_frame = results.ims[0]

    # Show result
    cv2.imshow("YOLOv5n Detection", output_frame)

    # Check for phone
    detected_objects = results.pandas().xyxy[0]
    for i, row in detected_objects.iterrows():
        if row['name'] == 'cell phone':
            print(f"[✓] Phone detected at ({row['xmin']:.0f}, {row['ymin']:.0f})")

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
tello.streamoff()
tello.end()
cv2.destroyAllWindows()
