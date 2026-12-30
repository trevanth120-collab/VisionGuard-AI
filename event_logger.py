
from email_notifications import send_intrusion_email
from cloud_client import send_intrusion_event
from cloudinary_storage import upload_snapshot

from datetime import datetime
import csv
import os

LOG_FILE = "intrusion_logs.csv"


def log_intrusion(track_id, event_type="INTRUSION", snapshot_path=None):

    current_time = datetime.now()

    # Upload snapshot to Cloudinary
    cloudinary_result = None

    if snapshot_path:
        try:
            cloudinary_result = upload_snapshot(
                snapshot_path,
                track_id
            )
        except Exception as e:
            print("Cloudinary upload error:", e)

    if cloudinary_result:
        print(
            "Cloudinary snapshot saved:",
            cloudinary_result["public_id"]
        )
    else:
        print("Cloudinary snapshot upload unavailable.")

    # Send event to TiDB Cloud through Cloud API
    cloud_success = send_intrusion_event(track_id,event_type,cloudinary_result["public_id"] if cloudinary_result else None)

    # Keep CSV as a local backup
    file_exists = os.path.isfile(LOG_FILE)

    with open(LOG_FILE, mode="a", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Date",
                "Time",
                "Tracking_ID",
                "Event_Type"
            ])

        writer.writerow([
            current_time.strftime("%Y-%m-%d"),
            current_time.strftime("%H:%M:%S"),
            track_id,
            event_type
        ])

    # Send email with captured snapshot attachment
    send_intrusion_email(track_id, snapshot_path)

    if cloud_success:
        print(f"Cloud intrusion logged! Tracking ID: {track_id}")
    else:
        print(f"WARNING: Cloud event delivery failed! Tracking ID: {track_id}")

    print(f"Intrusion logged! Tracking ID: {track_id}")
