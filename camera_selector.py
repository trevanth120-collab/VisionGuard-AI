
import cv2
import numpy as np
from collections import Counter
from ultralytics import YOLO
from event_logger import log_intrusion

# Load YOLO model
model = YOLO("yolo11n.pt")

print("\n===== VisionGuard AI =====")
print("\nSelect Camera:")
print("1. Laptop Camera")
print("2. Android Camera (DroidCam)")

camera_choice = input("\nChoose camera (1/2): ").strip()

if camera_choice == "1":
    camera_index = 0
    camera_name = "Laptop Camera"

elif camera_choice == "2":
    camera_index = 1
    camera_name = "Android Camera"

else:
    print("Invalid camera choice!")
    exit()


print("\nSelect VisionGuard Feature:")
print("1. Object Detection")
print("2. Object Tracking")
print("3. Live Object Counting")
print("4. Restricted Zone Monitoring")

feature_choice = input("\nChoose feature (1/2/3/4): ").strip()

if feature_choice not in ["1", "2", "3", "4"]:
    print("Invalid feature choice!")
    exit()


# Connect camera
camera = cv2.VideoCapture(camera_index)

if not camera.isOpened():
    print(f"Cannot access {camera_name}!")
    exit()

print(f"\n{camera_name} connected!")
print("VisionGuard AI started. Press Q to exit.")

# Store previously detected people inside the zone
previous_inside_ids = set()

# Store IDs that have already generated intrusion events
logged_intrusion_ids = set()


# Main camera loop
while True:

    success, frame = camera.read()

    if not success:
        print("Cannot read camera frame.")
        break

    # =====================================
    # FEATURE 1: OBJECT DETECTION
    # =====================================

    if feature_choice == "1":

        results = model.predict(
            frame,
            device=0,
            conf=0.4,
            verbose=False
        )

    # =====================================
    # FEATURES 2, 3 AND 4: OBJECT TRACKING
    # =====================================

    else:

        if feature_choice == "4":

            results = model.track(
                frame,
                persist=True,
                tracker="bytetrack.yaml",
                device=0,
                conf=0.4,
                classes=[0],
                verbose=False
            )

        else:

            results = model.track(
                frame,
                persist=True,
                tracker="bytetrack.yaml",
                device=0,
                conf=0.4,
                verbose=False
            )

    # Draw detection boxes
    annotated_frame = results[0].plot()


    # =====================================
    # FEATURE 3: LIVE OBJECT COUNTING
    # =====================================

    if feature_choice == "3":

        object_counts = Counter()

        for box in results[0].boxes:

            class_id = int(box.cls[0])
            class_name = model.names[class_id]

            object_counts[class_name] += 1

        y_position = 40

        for object_name, count in object_counts.items():

            cv2.putText(
                annotated_frame,
                f"{object_name}: {count}",
                (20, y_position),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            y_position += 30

        total_objects = sum(object_counts.values())

        cv2.putText(
            annotated_frame,
            f"Total Objects: {total_objects}",
            (20, y_position + 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )


    # =====================================
    # FEATURE 4: RESTRICTED ZONE MONITORING
    # =====================================

    if feature_choice == "4":

        height, width = frame.shape[:2]

        # Define restricted zone
        zone = np.array([
            [int(width * 0.55), int(height * 0.35)],
            [int(width * 0.90), int(height * 0.35)],
            [int(width * 0.90), int(height * 0.85)],
            [int(width * 0.55), int(height * 0.85)]
        ], dtype=np.int32)

        # Draw transparent red zone
        overlay = annotated_frame.copy()

        cv2.fillPoly(
            overlay,
            [zone],
            (0, 0, 255)
        )

        annotated_frame = cv2.addWeighted(
            overlay,
            0.25,
            annotated_frame,
            0.75,
            0
        )

        # Draw zone boundary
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

        intrusion_detected = False
        current_inside_ids = set()

        # Check tracked people
        if results[0].boxes.id is not None:

            track_ids = results[0].boxes.id.int().cpu().tolist()

            for box, track_id in zip(
                results[0].boxes,
                track_ids
            ):

                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )

                # Calculate bounding box centre
                center_x = int((x1 + x2) / 2)
                center_y = int((y1 + y2) / 2)

                # Check whether centre is inside zone
                inside = cv2.pointPolygonTest(
                    zone,
                    (center_x, center_y),
                    False
                )

                if inside >= 0:

                    intrusion_detected = True
                    current_inside_ids.add(track_id)

                    # Prevent duplicate logging for the same ID
                    if track_id not in logged_intrusion_ids:

                        log_intrusion(track_id)
                        logged_intrusion_ids.add(track_id)

                    point_color = (0, 0, 255)

                else:

                    point_color = (0, 255, 0)

                # Draw person's centre point
                cv2.circle(
                    annotated_frame,
                    (center_x, center_y),
                    7,
                    point_color,
                    -1
                )

        # Update previous frame's IDs
        previous_inside_ids = current_inside_ids

        # Display monitoring status
        if intrusion_detected:

            status = "INTRUSION ALERT!"
            status_color = (0, 0, 255)

        else:

            status = "AREA SECURE"
            status_color = (0, 255, 0)

        cv2.putText(
            annotated_frame,
            status,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            status_color,
            3
        )


    # =====================================
    # DISPLAY CAMERA OUTPUT
    # =====================================

    cv2.imshow(
        f"VisionGuard AI - {camera_name}",
        annotated_frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


# Release camera resources
camera.release()
cv2.destroyAllWindows()

print("\nVisionGuard AI stopped!")
