
import os
import math
import secrets
import cloudinary

from fastapi import (
    FastAPI,
    HTTPException,
    Query,
    Header,
    Depends
)

from fastapi.middleware.cors import CORSMiddleware
from mysql.connector import Error
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from database import get_db_connection, insert_intrusion_event


# =====================================
# ENVIRONMENT CONFIGURATION
# =====================================

load_dotenv()

API_KEY = os.getenv("VISIONGUARD_API_KEY")


# =====================================
# CLOUDINARY CONFIGURATION
# =====================================

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)


# =====================================
# API KEY AUTHENTICATION
# =====================================

def verify_api_key(
    x_api_key: str = Header(default=None, alias="X-API-Key")
):

    if not API_KEY:
        raise HTTPException(
            status_code=500,
            detail="API key is not configured on the server."
        )

    if not x_api_key or not secrets.compare_digest(
        x_api_key,
        API_KEY
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key."
        )

    return True


# =====================================
# INTRUSION EVENT MODEL
# =====================================

class IntrusionEvent(BaseModel):

    tracking_id: int = Field(gt=0)

    event_type: str = Field(
        default="INTRUSION",
        min_length=1,
        max_length=50
    )

    snapshot_public_id: str | None = Field(
        default=None,
        max_length=255
    )


# =====================================
# APPLICATION
# =====================================

app = FastAPI(
    title="VisionGuard AI",
    description="AI-powered Smart Surveillance and Intrusion Detection System",
    version="1.0.0"
)


# =====================================
# CORS CONFIGURATION
# =====================================

allowed_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip() for origin in allowed_origins
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# =====================================
# DATABASE HELPER
# =====================================

def get_database():

    connection = get_db_connection()

    if connection is None:
        raise HTTPException(
            status_code=500,
            detail="Could not connect to TiDB Cloud"
        )

    return connection


# =====================================
# HOME ENDPOINT
# =====================================

@app.get("/")
def home():

    return {
        "message": "Welcome to VisionGuard AI Cloud API",
        "status": "Running",
        "version": "1.0.0"
    }


# =====================================
# HEALTH CHECK
# =====================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "project": "VisionGuard AI"
    }


# =====================================
# SECURE INTRUSION EVENT INGESTION
# =====================================

@app.post("/ingest_event")
def ingest_event(
    event: IntrusionEvent,
    authenticated: bool = Depends(verify_api_key)
):

    success = insert_intrusion_event(
        event.tracking_id,
        event.event_type,
        event.snapshot_public_id
    )

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to save intrusion event."
        )

    return {
        "message": "Intrusion event saved successfully!",
        "tracking_id": event.tracking_id,
        "event_type": event.event_type,
        "snapshot_public_id": event.snapshot_public_id
    }


# =====================================
# EVENT ANALYTICS
# =====================================

@app.get("/analytics")
def get_analytics(
    authenticated: bool = Depends(verify_api_key)
):

    connection = None
    cursor = None

    try:
        connection = get_database()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                COUNT(*) AS total_events,
                COUNT(DISTINCT tracking_id) AS unique_tracking_ids
            FROM intrusion_events
        """)

        summary = cursor.fetchone()

        total_events = int(summary["total_events"])
        unique_ids = int(summary["unique_tracking_ids"])

        cursor.execute("""
            SELECT
                event_date,
                COUNT(*) AS event_count
            FROM intrusion_events
            GROUP BY event_date
            ORDER BY event_date
        """)

        daily_rows = cursor.fetchall()

        daily_statistics = {
            str(row["event_date"]): int(row["event_count"])
            for row in daily_rows
        }

        if daily_statistics:

            max_events = max(daily_statistics.values())

            busiest_days = [
                date
                for date, count in daily_statistics.items()
                if count == max_events
            ]

        else:
            max_events = 0
            busiest_days = []

        return {
            "total_events": total_events,
            "unique_tracking_ids": unique_ids,
            "daily_statistics": daily_statistics,
            "busiest_days": busiest_days,
            "maximum_daily_events": max_events
        }

    except Error as e:

        raise HTTPException(
            status_code=500,
            detail=f"TiDB analytics error: {str(e)}"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# =====================================
# EVENT HISTORY
# FILTERING AND PAGINATION
# =====================================

@app.get("/events")
def get_events(
    tracking_id: int = None,
    event_type: str = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    authenticated: bool = Depends(verify_api_key)
):

    connection = None
    cursor = None

    try:
        connection = get_database()
        cursor = connection.cursor(dictionary=True)

        conditions = []
        values = []

        if tracking_id is not None:
            conditions.append("tracking_id = %s")
            values.append(tracking_id)

        if event_type is not None:
            conditions.append(
                "UPPER(event_type) = UPPER(%s)"
            )
            values.append(event_type)

        where_clause = ""

        if conditions:
            where_clause = " WHERE " + " AND ".join(conditions)

        count_query = (
            "SELECT COUNT(*) AS total FROM intrusion_events"
            + where_clause
        )

        cursor.execute(count_query, tuple(values))

        total_events = int(cursor.fetchone()["total"])

        total_pages = math.ceil(total_events / limit)

        offset = (page - 1) * limit

        events_query = f"""
            SELECT
                id,
                event_date,
                event_time,
                tracking_id,
                event_type,
                snapshot_public_id,
                created_at
            FROM intrusion_events
            {where_clause}
            ORDER BY id DESC
            LIMIT %s OFFSET %s
        """

        query_values = values + [limit, offset]

        cursor.execute(events_query, tuple(query_values))

        rows = cursor.fetchall()

        events = []

        for row in rows:

            snapshot_url = None

            # Generate signed Cloudinary URL
            if row["snapshot_public_id"]:

                try:

                    snapshot_url, _ = cloudinary.utils.cloudinary_url(
                        row["snapshot_public_id"],
                        resource_type="image",
                        type="authenticated",
                        secure=True,
                        sign_url=True
                    )

                except Exception as e:

                    print(
                        "Cloudinary URL generation error:",
                        e
                    )

            events.append({
                "id": row["id"],
                "Date": str(row["event_date"]),
                "Time": str(row["event_time"]),
                "Tracking_ID": row["tracking_id"],
                "Event_Type": row["event_type"],
                "Snapshot_Public_ID": row["snapshot_public_id"],
                "Snapshot_URL": snapshot_url,
                "Created_At": str(row["created_at"])
            })

        return {
            "total_events": total_events,
            "page": page,
            "limit": limit,
            "total_pages": total_pages,
            "events": events
        }

    except Error as e:

        raise HTTPException(
            status_code=500,
            detail=f"TiDB event retrieval error: {str(e)}"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()
