import requests

# Step 1: अपनी server key डालो
FCM_SERVER_KEY = "YOUR_SERVER_KEY"

# Step 2: user का device token डालो (ये आपको Android/iOS app team से मिलेगा)
DEVICE_TOKEN = "USER_DEVICE_TOKEN"

def send_notification(token, title, body):
    url = "https://fcm.googleapis.com/fcm/send"
    headers = {
        "Authorization": "key=" + FCM_SERVER_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "to": token,
        "notification": {
            "title": title,
            "body": body
        }
    }
    response = requests.post(url, headers=headers, json=payload)
    print("Response:", response.json())

# Test call
send_notification(DEVICE_TOKEN, "Test Alert 🚨", "Bin full detected near Block A")
