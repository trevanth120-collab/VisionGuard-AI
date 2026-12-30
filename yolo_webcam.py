
import cv2
import time
from collections import Counter
from ultralytics import YOLO

# Load pretrained YOLO model
model = YOLO("yolo11n.pt")

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Cannot access webcam")
    exit()

print("VisionGuard AI - Live Object Counting Started!")
print("Press Q to exit")

while True:

    start_time = time.time()

    success, frame = camera.read()

    if not success:
        print("Cannot read webcam frame")
        break

    # Run YOLO detection
    results = model.predict(
        frame,
        device=0,
        conf=0.4,
        verbose=False
    )

    # Create object counter for this frame
    object_counts = Counter()

    # Read detected objects
    for result in results:
        for box in result.boxes:

            class_id = int(box.cls[0])
            class_name = model.names[class_id]

            object_counts[class_name] += 1

    # Draw bounding boxes
    annotated_frame = results[0].plot()

    # Calculate FPS
    elapsed_time = time.time() - start_time
    fps = 1 / elapsed_time if elapsed_time > 0 else 0

    # Display FPS
    cv2.putText(
        annotated_frame,
        f"FPS: {fps:.2f}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    # Display object counts
    y_position = 80

    cv2.putText(
        annotated_frame,
        "OBJECT COUNTS:",
        (20, y_position),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    y_position += 35

    for object_name, count in object_counts.items():

        text = f"{object_name}: {count}"

        cv2.putText(
            annotated_frame,
            text,
            (20, y_position),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 0),
            2
        )

        y_position += 30

    # Display total number of detections
    total_objects = sum(object_counts.values())

    cv2.putText(
        annotated_frame,
        f"Total Objects: {total_objects}",
        (20, y_position + 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 165, 255),
        2
    )

    # Show output
    cv2.imshow(
        "VisionGuard AI - Live Object Counting",
        annotated_frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("VisionGuard AI stopped!")
