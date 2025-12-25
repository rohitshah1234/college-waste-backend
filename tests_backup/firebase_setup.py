# firebase_setup.py
import os
import firebase_admin
from firebase_admin import credentials, firestore, storage, messaging

# path to your downloaded service account json
BASE_DIR = os.path.dirname(__file__)
KEY_PATH = os.path.join(BASE_DIR, "serviceAccountKey.json")  # ensure name matches file

# initialize app only once (helps if script re-run)
if not firebase_admin._apps:
    cred = credentials.Certificate(KEY_PATH)
    # optional: set storage bucket name if you will upload snapshots
    firebase_admin.initialize_app(cred, {
        # "storageBucket": "your-project-id.appspot.com"   # uncomment & replace if using Storage
    })

# create clients
db = firestore.client()

print("✅ Firebase initialized. Firestore client ready.")

# quick test: add a document to 'test' collection
doc_ref = db.collection("test").document("ping")
doc_ref.set({
    "message": "hello from backend",
    "created_at": firestore.SERVER_TIMESTAMP
})
print("✅ Test document written to 'test/ping'. Check Firestore console.")