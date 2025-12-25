# db_service.py
from datetime import datetime

def save_alert(db, alert_data: dict):
    alert_data["created_at"] = datetime.utcnow()
    alert_data["resolved"] = False

    doc_ref = db.collection("alerts").add(alert_data)
    return doc_ref[1].id