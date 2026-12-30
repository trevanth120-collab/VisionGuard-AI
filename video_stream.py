
import cv2
import numpy as np
from ultralytics import YOLO

from event_logger import log_intrusion
from snapshot_manager import save_intrusion_snapshot


# Load YOLO model once
model = YOLO("yolo11n.pt")

# Camera starts as closed
camera = None

# Track IDs already logged during this camera session
logged_intrusion_ids = set()


def start_camera(camera_index=0):
    global camera, logged_intrusion_ids

    # Release previously opened camera
    if camera is not None:
        camera.release()

    camera = cv2.VideoCapture(camera_index)

    if not camera.isOpened():
        camera.release()
        camera = None
        return False

    # Reset tracking IDs for new camera session
    logged_intrusion_ids = set()

    return True


def generate_frames():
    global camera, logged_intrusion_ids

    while camera is not None and camera.isOpened():

        success, frame = camera.read()

        if not success:
            break

        height, width = frame.shape[:2]

        # Define restricted zone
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
            classes=[0],
            device=0,
            conf=0.4,
            verbose=False
        )

        annotated_frame = results[0].plot()

        # Draw restricted zone
        cv2.polylines(
            annotated_frame,
            [zone],
            True,
            (0, 0, 255),
            2
        )

        intrusion_detected = False

        boxes = results[0].boxes

        if boxes is not None and boxes.id is not None:

            tracking_ids = boxes.id.int().cpu().tolist()
            coordinates = boxes.xyxy.cpu().numpy()

            for track_id, box in zip(tracking_ids, coordinates):

                x1, y1, x2, y2 = map(int, box)

                # Approximate feet position (bottom-centre)
                foot_x = (x1 + x2) // 2
                foot_y = y2

                # Check whether the position is inside restricted zone
                inside_zone = cv2.pointPolygonTest(
                    zone,
                    (float(foot_x), float(foot_y)),
                    False
                ) >= 0

                if inside_zone:

                    intrusion_detected = True

                    # Mark approximate feet position
                    cv2.circle(
                        annotated_frame,
                        (foot_x, foot_y),
                        6,
                        (0, 0, 255),
                        -1
                    )

                    # Process each tracking ID only once per session
                    if track_id not in logged_intrusion_ids:

                        try:
                            # Save original camera frame
                            snapshot_path = save_intrusion_snapshot(
                                frame,
                                track_id
                            )

                            # Send intrusion event to Cloud API, save CSV backup, and send email alert
                            log_intrusion(track_id, snapshot_path=snapshot_path)

                            # Mark ID as processed after successful logging
                            logged_intrusion_ids.add(track_id)

                            print(
                                f"Intrusion processed successfully: {track_id}"
                            )

                        except Exception as e:
                            print(
                                "Intrusion processing error:",
                                e
                            )

        # Display intrusion status
        if intrusion_detected:

            cv2.putText(
                annotated_frame,
                "INTRUSION ALERT!",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                3
            )

        else:

            cv2.putText(
                annotated_frame,
                "AREA SECURE",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

        # Convert frame to JPEG
        ret, buffer = cv2.imencode(
            ".jpg",
            annotated_frame
        )

        if not ret:
            continue

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + buffer.tobytes()
            + b"\r\n"
        )


def release_camera():
    global camera

    if camera is not None:
        camera.release()
        camera = None
