
import os
import cloudinary
import cloudinary.uploader

from dotenv import load_dotenv

load_dotenv()


# Configure Cloudinary
cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)


def upload_snapshot(snapshot_path, track_id):

    if not snapshot_path or not os.path.isfile(snapshot_path):
        print("Cloudinary upload error: Snapshot file not found!")
        return None

    try:
        result = cloudinary.uploader.upload(
            snapshot_path,
            folder="visionguard/snapshots",
            public_id=f"intrusion_{track_id}",
            resource_type="image",
            type="authenticated",
            overwrite=False
        )

        print("Snapshot uploaded to Cloudinary successfully!")

        return {
            "public_id": result["public_id"],
            "version": result["version"],
            "format": result["format"]
        }

    except Exception as e:
        print("Cloudinary upload error:", e)
        return None
