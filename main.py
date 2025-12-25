from fastapi import FastAPI, UploadFile, File, Form
import logging
from dotenv import load_dotenv
import uuid
import os
import threading
from fastapi import Body
from datetime import datetime
from fastapi.responses import JSONResponse


# 🔁 Background + Threshold
from background_service import background_worker
from threshold_logic import process_threshold

# 🔥 Firebase
import firebase_admin
from firebase_admin import credentials, firestore

# 🔔 Notification
from notification_service import generate_notification

# 🧠 YOLO Detection
from detection_processor import run_real_detection

# =========================
# ENV + LOGGING
# =========================
load_dotenv()

logging.basicConfig(
    filename="backend.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("Backend started")

# =========================
# FIREBASE INIT (SAFE)
# =========================
if not firebase_admin._apps:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)

db = firestore.client()

# =========================
# FASTAPI APP
# =========================
app = FastAPI()

# =========================
# BACKGROUND SERVICE
# =========================
@app.on_event("startup")
def start_background_service():
    thread = threading.Thread(
        target=background_worker,
        daemon=True
    )
    thread.start()

# =========================
# BASIC ROUTES
# =========================
@app.get("/")
def root():
    return {"status": "backend running"}

@app.get("/health")
def health():
    return {"status": "ok"}

# =========================
# 📸 FRAME RECEIVE API
# =========================
@app.post("/api/frame")
async def receive_frame(
    image: UploadFile = File(...),
    camera_id: str = Form(...),
    location: str = Form(...)
):
    # 📁 Save image
    base_dir = "frames"
    save_dir = os.path.join(base_dir, camera_id, location)
    os.makedirs(save_dir, exist_ok=True)

    file_ext = os.path.splitext(image.filename)[1]
    file_name = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(save_dir, file_name)

    with open(file_path, "wb") as f:
        f.write(await image.read())

    # 🧠 YOLO Detection
    detection_result = run_real_detection(file_path)

    # 🧮 Threshold Logic
    threshold_output = process_threshold(
        camera_id=camera_id,
        location=location,
        status=detection_result.get("status"),
        confidence=detection_result.get("confidence"),
        total_objects=detection_result.get("total_objects", 1)
    )

    notification = None

    # 🔔 ALERT CREATE
    if threshold_output.get("alert") is True:
        notification = generate_notification(camera_id, location)

        alert_data = {
            "camera_id": camera_id,
            "location": location,
            "status": detection_result.get("status"),
            "confidence": detection_result.get("confidence"),
            "threshold_count": threshold_output.get("count"),
            "resolved": False,
            "timestamp": firestore.SERVER_TIMESTAMP,
            "notification": notification
        }

db.collection("alerts").add(alert_data)

    return {
        "message": "Frame processed",
        "camera_id": camera_id,
        "location": location,
        "detection": detection_result,
        "threshold": threshold_output,
        "notification": notification
    }

# =========================
# 🧪 TEST THRESHOLD API
# =========================
@app.post("/api/test/threshold")
def test_threshold(
    camera_id: str = Form(...),
    location: str = Form(...),
    status: str = Form(...),
    confidence: float = Form(...)   # 👈 YE LINE MUST HAI
):
    fake_detection = {
        "status": status,
        "confidence": confidence,
        "total_objects": 1
    }

    threshold_output = process_threshold(
        camera_id=camera_id,
        location=location,
        status=fake_detection["status"],
        confidence=fake_detection["confidence"],
        total_objects=fake_detection["total_objects"]
    )

    return {
        "message": "Threshold test processed",
        "threshold": threshold_output
    }
# =========================
# ✅ ALERT RESOLVE API
# =========================
@app.post("/api/alert/resolve")
def resolve_alert(
    alert_id: str = Form(...),
    staff_id: str = Form(...)
):
    alert_ref = db.collection("alerts").document(alert_id)
    alert_doc = alert_ref.get()

    if not alert_doc.exists:
        return JSONResponse(
            status_code=404,
            content={"success": False, "message": "Alert not found"}
        )

    alert_ref.update({
        "resolved": True,
        "resolved_by": staff_id,
        "resolved_at": firestore.SERVER_TIMESTAMP
    })

    return {
            "success": True,
            "message": "Alert resolved successfully",
            "alert_id": alert_id,
            "resolved_by": staff_id
            print("🔥 ALERT ID FROM FRONTEND:", alert_id)
        }

@app.get("/api/admin/alerts")
def get_active_alerts():
    alerts_ref = db.collection("alerts").where("resolved", "==", False)
    alerts = alerts_ref.stream()

    result = []
    for doc in alerts:
        data = doc.to_dict()
        data["alert_id"] = doc.id
        result.append(data)

    return {
        "total": len(result),
        "alerts": result
    }
