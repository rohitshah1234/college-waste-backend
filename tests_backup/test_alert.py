from firebase_admin import firestore
import firebase_setup   # ये line तभी लिखना अगर आपने firebase_setup.py अलग file में बनाया है

db = firestore.client()

db.collection("alerts").add({
    "type": "bin_full",
    "location": "Block A - Near Canteen",
    "status": "pending",
    "timestamp": firestore.SERVER_TIMESTAMP
})
print("Test alert added successfully!")
