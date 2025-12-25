import random
import time
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, firestore, messaging

# ✅ Firebase Admin Initialize
cred = credentials.Certificate("serviceAccountKey.json")  # yaha apni .json file ka path
firebase_admin.initialize_app(cred)
db = firestore.client()
print("Firebase Admin Initialized Successfully!")

# ✅ Dummy Data
locations = ["Block A - Canteen", "Block B - Library", "Block C - Hostel"]
alert_types = ["bin_full", "bin_half", "litter"]

# ✅ Function to Save Alert in Firestore
def save_alert(alert_type, location):
    doc_ref = db.collection("alerts").add({
        "type": alert_type,
        "location": location,
        "status": "pending",
        "timestamp": firestore.SERVER_TIMESTAMP
    })
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Alert Saved: {alert_type} at {location}")
    return alert_type, location

# ✅ Function to Send Notification (Topic-Based)
def send_notification(alert_type, location):
    message = messaging.Message(
        notification=messaging.Notification(
            title="New Alert!",
            body=f"{alert_type} detected at {location}"
        ),
        topic="staff_alerts"  # topic name
    )
    response = messaging.send(message)
    print(f"Notification Sent: {response}")

# ✅ Main Loop - Dummy Alerts Generate
while True:
    alert_type = random.choice(alert_types)
    location = random.choice(locations)
    
    # Firestore me save
    alert_type, location = save_alert(alert_type, location)
    
    # Topic-based notification bhejna
    send_notification(alert_type, location)
    
    # 10 seconds wait
    time.sleep(10)
