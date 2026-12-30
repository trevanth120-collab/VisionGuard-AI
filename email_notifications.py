
import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_intrusion_email(track_id, snapshot_path=None):

    sender_email = os.getenv("EMAIL_ADDRESS")
    app_password = os.getenv("EMAIL_APP_PASSWORD")
    receiver_email = os.getenv("ALERT_RECEIVER")

    if not sender_email or not app_password or not receiver_email:
        print("Email configuration is missing!")
        return False

    message = EmailMessage()

    message["Subject"] = "VisionGuard AI - Intrusion Alert!"
    message["From"] = sender_email
    message["To"] = receiver_email

    message.set_content(f"""
VISIONGUARD AI - SECURITY ALERT

An intrusion has been detected!

Tracking ID: {track_id}
Event Type: INTRUSION

The intrusion snapshot is attached to this email.

Please check your surveillance dashboard.

This is an automated notification from VisionGuard AI.
""")

    # Attach intrusion snapshot
    if snapshot_path and os.path.isfile(snapshot_path):

        try:
            with open(snapshot_path, "rb") as image_file:
                image_data = image_file.read()

            message.add_attachment(
                image_data,
                maintype="image",
                subtype="jpeg",
                filename=os.path.basename(snapshot_path)
            )

            print("Intrusion snapshot attached to email!")

        except Exception as e:
            print("Snapshot attachment error:", e)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, app_password)
            server.send_message(message)

        print("Intrusion alert email sent successfully!")
        return True

    except Exception as e:
        print("Email notification error:", e)
        return False
