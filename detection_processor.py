from ultralytics import YOLO

# Load trained model (ONLY ONCE)
model = YOLO("models/best.pt")

CONFIDENCE_THRESHOLD = 0.6

def run_real_detection(image_path: str):
    """
    Returns a SAFE, CONSISTENT detection result
    """

    try:
        results = model(image_path)

        detections = []
        alert = False

        for r in results:
            if r.boxes is None:
                continue

            for box in r.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = model.names[cls_id]

                detections.append({
                    "class": class_name,
                    "confidence": round(conf, 2)
                })

                # 🔥 ALERT RULE
                if class_name.lower() == "dustbin full" and conf >= CONFIDENCE_THRESHOLD:
                    alert = True

        # 🧠 FINAL SAFE RESPONSE
        return {
            "alert": alert,
            "detections": detections,
            "summary": {
                "total_objects": len(detections),
                "status": "FULL" if alert else "NORMAL"
            }
        }

    except Exception as e:
        return {
            "alert": False,
            "detections": [],
            "summary": {
                "total_objects": 0,
                "status": "ERROR"
            },
            "error": str(e)
        }