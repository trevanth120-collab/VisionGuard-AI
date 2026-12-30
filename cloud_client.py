
import os
import json
import urllib.request
import urllib.error

from dotenv import load_dotenv

load_dotenv()

CLOUD_API_URL = os.getenv(
    "CLOUD_API_URL",
    "http://127.0.0.1:8001"
)

API_KEY = os.getenv("VISIONGUARD_API_KEY")


def send_intrusion_event(
    track_id,
    event_type="INTRUSION",
    snapshot_public_id=None
):

    if not API_KEY:
        print("Cloud API error: API key is missing!")
        return False

    url = f"{CLOUD_API_URL.rstrip('/')}/ingest_event"

    payload = {
        "tracking_id": int(track_id),
        "event_type": event_type,
        "snapshot_public_id": snapshot_public_id
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "X-API-Key": API_KEY
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:

            result = json.loads(response.read().decode("utf-8"))

            if response.status == 200:
                print(
                    "Cloud API: Intrusion event sent successfully!",
                    "Tracking ID:", result["tracking_id"]
                )

                if result.get("snapshot_public_id"):
                    print(
                        "Cloudinary reference sent:",
                        result["snapshot_public_id"]
                    )

                return True

    except urllib.error.HTTPError as e:
        print("Cloud API HTTP error:", e.code)
        print(e.read().decode("utf-8"))

    except urllib.error.URLError as e:
        print("Cloud API connection error:", e.reason)

    except Exception as e:
        print("Cloud API error:", e)

    return False
