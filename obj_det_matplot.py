import torch
import cv2
import matplotlib.pyplot as plt
from djitellopy import Tello
import numpy as np

# Load YOLOv5n
model = torch.hub.load('ultralytics/yolov5', 'yolov5n', pretrained=True)
model.conf = 0.4

tello = Tello()
tello.connect()
tello.streamoff()
tello.streamon()
frame_read = tello.get_frame_read()

plt.ion()  # interactive mode ON
fig, ax = plt.subplots()

while True:
    frame = frame_read.frame
    if frame is None:
        continue

    small_frame = cv2.resize(frame, (640, 480))

    # Inference
    results = model(small_frame)
    results.render()
    rendered = results.ims[0]

    # Convert BGR to RGB for matplotlib
    rendered_rgb = cv2.cvtColor(rendered, cv2.COLOR_BGR2RGB)

    ax.clear()
    ax.imshow(rendered_rgb)
    ax.set_title("Phone Detection")
    plt.pause(0.001)  # small pause to update

    # Optional: Break using window close or keyboard interrupt

# Cleanup
tello.streamoff()
tello.end()
plt.ioff()
plt.close()
