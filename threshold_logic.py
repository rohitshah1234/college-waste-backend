from firebase_admin import firestore

def process_threshold(camera_id, location, status, confidence, total_objects):
    """
    Threshold logic: agar same camera/location se baar-baar FULL aaye
    """

    db = firestore.client()  # ✅ function ke andar banao

    doc_id = f"{camera_id}_{location}"
    ref = db.collection("thresholds").document(doc_id)
    doc = ref.get()

    count = 0

    if doc.exists:
        count = doc.to_dict().get("count", 0)

    if status == "full":
        count += 1
    else:
        count = 0

    ref.set({
        "camera_id": camera_id,
        "location": location,
        "count": count
    })

    # 🔔 ALERT CONDITION
    if count >= 3:
        return {
            "alert": True,
            "count": count,
            "status": status,
            "confidence": confidence
        }

    return {
        "alert": False,
        "count": count
    }