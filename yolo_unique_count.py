
import cv2
from ultralytics import YOLO

# Load YOLO model
model = YOLO("yolo11n.pt")

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Cannot access webcam")
    exit()

# Store unique tracking IDs
unique_ids = set()

print("VisionGuard AI - Unique Object Counting Started!")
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

    result = results[0]

    # Draw bounding boxes and tracking IDs
    annotated_frame = result.plot()

    # Extract tracking IDs
    if result.boxes is not None and result.boxes.id is not None:

        track_ids = result.boxes.id.int().cpu().tolist()

        for track_id in track_ids:
            unique_ids.add(track_id)

    # Display unique object count
    total_unique = len(unique_ids)

    cv2.putText(
        annotated_frame,
        f"Unique Objects: {total_unique}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    # Display webcam
    cv2.imshow(
        "VisionGuard AI - Unique Object Counting",
        annotated_frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("Total unique tracking IDs:", len(unique_ids))
print("VisionGuard AI stopped!")
