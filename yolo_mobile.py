
import cv2
from ultralytics import YOLO

# Load YOLO model
model = YOLO("yolo11n.pt")

# Open Android camera through DroidCam
camera = cv2.VideoCapture(1)

if not camera.isOpened():
    print("Cannot access Android camera")
    exit()

print("VisionGuard AI - Android YOLO Detection Started!")
print("Press Q to exit")

while True:

    success, frame = camera.read()

    if not success:
        print("Cannot read Android camera")
        break

    # Run YOLO detection using GPU
    results = model.predict(
        frame,
        device=0,
        conf=0.4,
        verbose=False
    )

    # Draw detections
    annotated_frame = results[0].plot()

    cv2.imshow(
        "VisionGuard AI - Android YOLO Detection",
        annotated_frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("Android YOLO Detection Stopped!")
