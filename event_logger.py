
from email_notifications import send_intrusion_email
from datetime import datetime
import csv
import os

from database import insert_intrusion_event

LOG_FILE = "intrusion_logs.csv"


def log_intrusion(track_id, event_type="INTRUSION", snapshot_path=None):

    current_time = datetime.now()

    # Save the event in MySQL
    insert_intrusion_event(track_id, event_type)

    # Keep CSV as a backup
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

    print(f"Intrusion logged! Tracking ID: {track_id}")
