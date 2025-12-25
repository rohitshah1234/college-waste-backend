# rtsp_worker.py
import cv2, time, base64, logging
from ultralytics import YOLO
from detection_processor import process_detection_payload

MODEL_PATH = os.getenv("ML_MODEL_PATH","./models/best.pt")
CONF = float(os.getenv("DETECTION_CONF", 0.65))

model = YOLO(MODEL_PATH)

def estimate_label_from_result(result):
    # result: ultralytics Results for one frame
    # iterate boxes, pick top class if conf > CONF
    for box in result.boxes:
        conf = float(box.conf[0])
        if conf < CONF: 
            continue
        cls_idx = int(box.cls[0])
        cls_name = result.names[cls_idx]
        return cls_name, conf
    return None, 0.0

def process_camera(rtsp_url, camera_id, location):
    cap = cv2.VideoCapture(rtsp_url)
    if not cap.isOpened():
        logging.error("Cannot open RTSP %s", rtsp_url)
        return
    while True:
        ret, frame = cap.read()
        if not ret:
            logging.warning("Frame read failed for %s", camera_id)
            time.sleep(2)
            continue
        # run inference (you can downscale frame to save perf)
        results = model(frame, conf=CONF, verbose=False)
        # results is list-like; take first
        if len(results) > 0:
            label, conf = estimate_label_from_result(results[0])
            if label:
                # snapshot to base64
                _, jpg = cv2.imencode('.jpg', frame)
                b64 = base64.b64encode(jpg.tobytes()).decode('utf-8')
                payload = {
                    "camera_id": camera_id,
                    "type": label,
                    "confidence": conf,
                    "snapshot_base64": b64,
                    "location": location
                }
                process_detection_payload(payload)
        # wait N sec between frames (tune as needed)
        time.sleep(3)
