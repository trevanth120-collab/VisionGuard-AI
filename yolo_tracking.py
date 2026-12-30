
import cv2
from ultralytics import YOLO

# Load pretrained YOLO model
model = YOLO("yolo11n.pt")

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Cannot access webcam")
    exit()

print("VisionGuard AI - Object Tracking Started!")
print("Press Q to exit")

while True:

    success, frame = camera.read()

    if not success:
        print("Cannot read webcam frame")
        break

    # Detect and track objects
    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        device=0,
        conf=0.4,
        verbose=False
    )

    # Draw tracking boxes and IDs
    annotated_frame = results[0].plot()

    # Display output
    cv2.imshow(
        "VisionGuard AI - Object Tracking",
        annotated_frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("VisionGuard AI Tracking Stopped!")
