import cv2
import time
import requests
import os

# 🔴 CHANGE THIS (phone ka IP)
CAMERA_URL = "http://10.26.90.126:8080/video"

# 🔴 Backend API
BACKEND_API = "http://127.0.0.1:8000/api/frame"

CAMERA_ID = "cam_03"
LOCATION = "building_03"

os.makedirs("temp", exist_ok=True)

cap = cv2.VideoCapture(CAMERA_URL)

if not cap.isOpened():
    print("❌ Camera open nahi ho raha")
    exit()

print("✅ Camera connected")

frame_count = 0

while True:
    ret, frame = cap.read()

    if not ret:
        print("❌ Frame nahi mila")
        break

    frame_path = f"temp/frame_{frame_count}.jpg"
    cv2.imwrite(frame_path, frame)

    with open(frame_path, "rb") as img:
        files = {"image": img}
        data = {
            "camera_id": CAMERA_ID,
            "location": LOCATION
        }

        try:
            response = requests.post(
                BACKEND_API,
                files=files,
                data=data
            )
            print("📤 Sent frame →", response.status_code)
        except Exception as e:
            print("❌ Backend error:", e)

    frame_count += 1
    time.sleep(5)  # ⏱️ har 5 second me frame