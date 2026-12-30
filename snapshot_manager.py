
import cv2
import os
from datetime import datetime

SNAPSHOT_FOLDER = "snapshots"


def save_intrusion_snapshot(frame, track_id):

    os.makedirs(SNAPSHOT_FOLDER, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"intrusion_{track_id}_{timestamp}.jpg"

    filepath = os.path.join(SNAPSHOT_FOLDER, filename)

    success = cv2.imwrite(filepath, frame)

    if success:
        print(f"Intrusion snapshot saved: {filepath}")
        return filepath

    print("Failed to save intrusion snapshot!")
    return None
