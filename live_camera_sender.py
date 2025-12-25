import cv2
import requests
import time

API_URL = "http://127.0.0.1:8000/api/frame"

CAMERA_ID = "cam_01"
LOCATION = "Parking Area"

cap = cv2.VideoCapture(0)  # phone webcam agar default hai

if not cap.isOpened():
    print("❌ Camera not opened")
    exit()

print("✅ Live camera started")

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Frame read failed")
        break

    image_path = "temp.jpg"
    cv2.imwrite(image_path, frame)

    with open(image_path, "rb") as img:
        files = {"image": img}
        data = {
            "camera_id": CAMERA_ID,
            "location": LOCATION
        }

        try:
            response = requests.post(API_URL, files=files, data=data)
            print("📡 Response:", response.json())
        except Exception as e:
            print("❌ Error:", e)

    time.sleep(5)  # har 5 second me frame bheje

cap.release()