# VisionGuard AI – Intelligent Real-Time Surveillance System

<p align="center">

**AI-Powered Real-Time Surveillance, Intrusion Detection & Cloud Analytics**

A smart surveillance platform that uses computer vision and deep learning to detect, track, and monitor people in real time, identify restricted-zone intrusions, and store security events in the cloud.

</p>

---

## Overview

VisionGuard AI is an intelligent surveillance system developed using Python, YOLO object detection, OpenCV, FastAPI, React, and cloud technologies.

The system processes live camera feeds, detects and tracks people, monitors restricted areas, and automatically generates intrusion events when unauthorized movement is detected.

It also provides a web-based dashboard for monitoring events, viewing analytics, and managing surveillance activity.

## Key Features

1. **Real-Time Object Detection** – Detects objects from live camera feeds using YOLO.
2. **Person Detection** – Identifies people in camera footage.
3. **Object Tracking** – Tracks detected objects using ByteTrack.
4. **Unique Tracking IDs** – Assigns tracking IDs to detected people.
5. **Live Object Counting** – Displays the number of detected people.
6. **Restricted-Zone Monitoring** – Monitors predefined restricted areas.
7. **Intrusion Detection** – Identifies people entering restricted zones.
8. **Automatic Snapshot Capture** – Captures images of intrusion events.
9. **Email Notifications** – Sends email alerts with intrusion information and snapshots.
10. **Cloud Event Storage** – Stores intrusion records in TiDB Cloud.
11. **Analytics Dashboard** – Displays event statistics and historical activity.
12. **Live FPS Monitoring** – Displays approximate processing performance.

### Additional Capabilities

- Laptop webcam and Android camera support through DroidCam.
- Secure dashboard login and logout.
- Event filtering and pagination.
- Cloudinary snapshot storage.
- Protected cloud API endpoints.
- Local CSV event backup.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Computer Vision | OpenCV |
| Object Detection | YOLO11 |
| Object Tracking | ByteTrack |
| Deep Learning | PyTorch |
| Backend | FastAPI |
| Frontend | React.js, JavaScript |
| Frontend Build Tool | Vite |
| Database | TiDB Cloud (MySQL compatible) |
| Image Storage | Cloudinary |
| Data Visualization | React dashboard and charts |
| Email Notifications | Gmail SMTP |
| Authentication | Secure session cookies, HMAC-SHA256 |
| Deployment | Render, Vercel |
| Version Control | Git and GitHub |

## System Architecture

```text
             CAMERA INPUT
          Laptop / Android Camera
                    |
                    v
          OpenCV Video Capture
                    |
                    v
             YOLO11 Detection
                    |
                    v
            ByteTrack Tracking
                    |
                    v
          Restricted-Zone Checking
                    |
              +-----+-----+
              |           |
           Normal       Intrusion
              |           |
              |           v
              |     Snapshot Capture
              |           |
              |           v
              |       Cloudinary
              |           |
              |           v
              |      Event Logging
              |           |
              |      +----+----+
              |      |         |
              |      v         v
              |    TiDB     Email Alert
              |      |
              +------+
                     |
                     v
              FastAPI Backend
                     |
                     v
              React Dashboard
                     |
                     v
             Analytics & Events
```

## Project Structure

```text
VisionGuard-AI/
│
├── dataset/
├── snapshots/
│
├── frontend/
│   ├── api/
│   │   ├── login.js
│   │   ├── logout.js
│   │   ├── me.js
│   │   ├── analytics.js
│   │   └── events.js
│   │
│   ├── lib/
│   │   └── auth.js
│   │
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
├── camera_selector.py
├── main.py
├── cloud_main.py
├── database.py
├── cloud_client.py
├── cloudinary_storage.py
├── email_notifications.py
├── event_logger.py
├── event_analytics.py
├── event_visualization.py
├── video_stream.py
├── snapshot_manager.py
│
├── requirements.txt
├── requirements-edge.txt
├── .env
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/trevanth120-collab/VisionGuard-AI.git
cd VisionGuard-AI
```

### 2. Create a Python Virtual Environment

```bash
py -3.12 -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Configure the following variables using your own credentials:

```env
# Email Configuration
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_APP_PASSWORD=your_gmail_app_password
ALERT_RECEIVER=receiver_email@gmail.com

# TiDB Cloud Database
MYSQL_HOST=your_tidb_host
MYSQL_USER=your_tidb_username
MYSQL_PASSWORD=your_tidb_password
MYSQL_DATABASE=visionguard_ai
MYSQL_PORT=4000

# Cloudinary Configuration
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

# Cloud API Authentication
VISIONGUARD_API_KEY=your_secure_api_key
```

**Security:** Never upload `.env`, database credentials, API keys, or private certificates to GitHub.

### 5. Start the Local Camera Backend

From the project root:

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

FastAPI documentation:

http://127.0.0.1:8000/docs

Keep this terminal running while using the local camera.

### 6. Start the React Frontend Locally

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local development URL displayed by Vite.

The deployed dashboard can also connect to the local camera backend when the backend is running and browser access is permitted.

## Cloud Deployment

### Frontend – Vercel

The React frontend is deployed using Vercel.

**Live Dashboard:**

https://vision-guard-ai-lyart.vercel.app/

### Backend – Render

The cloud backend is deployed using Render.

**Backend API:**

https://visionguard-ai-52wz.onrender.com

**API Documentation:**

https://visionguard-ai-52wz.onrender.com/docs

### Database – TiDB Cloud

TiDB Cloud provides MySQL-compatible cloud database storage for intrusion event records and associated snapshot metadata.

### Image Storage – Cloudinary

Cloudinary stores intrusion snapshots and provides secure image URLs for dashboard viewing.

## Dashboard

The web dashboard provides:

- Live event statistics.
- Intrusion event history.
- Tracking ID information.
- Snapshot previews.
- Event filtering and pagination.
- Analytics visualizations.
- Secure login and logout.

## Security

VisionGuard AI includes multiple security measures:

- Environment-based secret management.
- Protected dashboard login.
- HTTP-only session cookies.
- HMAC-SHA256 session verification.
- API-key protection for cloud backend endpoints.
- Authenticated Vercel API routes.
- Restricted access to cloud analytics and event data.

## Future Enhancements

- Face recognition with appropriate privacy safeguards.
- Multiple-camera monitoring.
- Advanced anomaly detection.
- Improved tracking across camera feeds.
- Configurable restricted zones.
- Advanced notification and reporting features.
- Historical video analysis.
- Performance optimization for edge devices.

## Author

**T Revanth**

B.Tech – Information Technology

GitHub: https://github.com/trevanth120-collab

LinkedIn: https://linkedin.com/in/thokalarevanth

---

## License

This project is developed for educational, learning, and demonstration purposes.

## Screenshots

### Dashboard
![VisionGuard AI Dashboard](screenshots/dashboard.png)