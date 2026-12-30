
import cv2
import numpy as np
from ultralytics import YOLO

# Load YOLO model
model = YOLO("yolo11n.pt")

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Cannot access webcam")
    exit()

print("VisionGuard AI - Zone Monitoring Started!")
print("Press Q to exit")

while True:

    success, frame = camera.read()

    if not success:
        print("Cannot read webcam frame")
        break

    height, width = frame.shape[:2]

    # Define restricted zone (polygon)
    zone = np.array([
        [int(width * 0.55), int(height * 0.35)],
        [int(width * 0.90), int(height * 0.35)],
        [int(width * 0.90), int(height * 0.85)],
        [int(width * 0.55), int(height * 0.85)]
    ], dtype=np.int32)

    # Detect and track people only
    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        device=0,
        conf=0.4,
        classes=[0],
        verbose=False
    )

    result = results[0]

    # Draw detection boxes and IDs
    annotated_frame = result.plot()

    # Draw restricted zone
    overlay = annotated_frame.copy()

    cv2.fillPoly(
        overlay,
        [zone],
        (0, 0, 255)
    )

    annotated_frame = cv2.addWeighted(
        overlay,
        0.15,
        annotated_frame,
        0.85,
        0
    )

    cv2.polylines(
        annotated_frame,
        [zone],
        True,
        (0, 0, 255),
        3
    )

    cv2.putText(
        annotated_frame,
        "RESTRICTED ZONE",
        (zone[0][0], zone[0][1] - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 0, 255),
        2
    )

    # Check whether a person enters the zone
    intrusion_detected = False

    if result.boxes is not None and result.boxes.id is not None:

        for box in result.boxes:

            # Get bounding box coordinates
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()

            # Centre point of detected person
            center_x = int((x1 + x2) / 2)
            center_y = int((y1 + y2) / 2)

            # Get tracking ID
            track_id = int(box.id[0])

            # Check if point is inside restricted zone
            inside = cv2.pointPolygonTest(
                zone,
                (center_x, center_y),
                False
            )

            if inside >= 0:

                intrusion_detected = True

                cv2.putText(
                    annotated_frame,
                    f"INTRUSION! ID: {track_id}",
                    (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2
                )

                cv2.circle(
                    annotated_frame,
                    (center_x, center_y),
                    7,
                    (0, 0, 255),
                    -1
                )

    # Display monitoring status
    if not intrusion_detected:

        cv2.putText(
            annotated_frame,
            "STATUS: AREA SECURE",
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

    # Display webcam
    cv2.imshow(
        "VisionGuard AI - Restricted Zone Monitoring",
        annotated_frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("Zone Monitoring Stopped!")
