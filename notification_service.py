# notification_service.py
from datetime import datetime

def generate_notification(camera_id: str, location: str):
    return {
        "title": "Dustbin Full Alert",
        "message": f"Dustbin at {location} is FULL",
        "camera_id": camera_id,
        "location": location,
        "priority": "high",
        "timestamp": datetime.utcnow().isoformat()
    }