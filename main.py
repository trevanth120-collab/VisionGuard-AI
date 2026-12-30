
import os
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from mysql.connector import Error
from fastapi.staticfiles import StaticFiles

from database import get_db_connection
from video_stream import (
    generate_frames,
    start_camera,
    release_camera
)

import math


app = FastAPI(
    title="VisionGuard AI",
    description="AI-powered Smart Surveillance and Intrusion Detection System",
    version="1.0.0"
)
app.mount(
    "/snapshots",
    StaticFiles(directory="snapshots"),
    name="snapshots"
)


# =====================================
# CORS CONFIGURATION
# =====================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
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
            detail="Could not connect to MySQL database"
        )

    return connection


# =====================================
# HOME ENDPOINT
# =====================================

@app.get("/")
def home():

    return {
        "message": "Welcome to VisionGuard AI API",
        "status": "Running"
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
# EVENT ANALYTICS
# =====================================

@app.get("/analytics")
def get_analytics():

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
            detail=f"MySQL analytics error: {str(e)}"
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
    limit: int = Query(default=10, ge=1, le=100)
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
            conditions.append("UPPER(event_type) = UPPER(%s)")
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

            events.append({
                "id": row["id"],
                "Date": str(row["event_date"]),
                "Time": str(row["event_time"]),
                "Tracking_ID": row["tracking_id"],
                "Event_Type": row["event_type"],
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
            detail=f"MySQL event retrieval error: {str(e)}"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# =====================================
# CAMERA CONTROLS
# =====================================

@app.post("/start_camera/{camera_index}")
def start_camera_endpoint(camera_index: int):

    if camera_index not in [0, 1]:
        raise HTTPException(
            status_code=400,
            detail="Invalid camera index. Use 0 or 1."
        )

    success = start_camera(camera_index)

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Could not open camera. Check camera connection."
        )

    return {
        "message": "Camera started successfully",
        "camera_index": camera_index
    }


@app.post("/stop_camera")
def stop_camera_endpoint():

    release_camera()

    return {
        "message": "Camera stopped successfully"
    }


# =====================================
# LIVE VIDEO STREAM
# =====================================

@app.get("/video_feed")
def video_feed():

    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.get("/snapshot_files")
def get_snapshot_files():

    snapshot_folder = "snapshots"

    if not os.path.exists(snapshot_folder):
        return {"snapshots": []}

    files = [
        filename
        for filename in os.listdir(snapshot_folder)
        if filename.lower().endswith(".jpg")
    ]

    return {"snapshots": files}