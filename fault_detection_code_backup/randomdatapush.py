import time
import random
import firebase_admin
from firebase_admin import credentials, db

# Initialize Firebase
cred = credentials.Certificate("E:/app files/appdata/fault_detection/faultdbsdk.json")

firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://fault-diagnosis-system-4b31e-default-rtdb.firebaseio.com/'
})

ref = db.reference('sensor_data')

while True:
    timestamp = str(int(time.time()))
    data = {
        "temp": round(random.uniform(20, 40), 2),
        "vibration": round(random.uniform(0, 8), 2),
        "current": round(random.uniform(1, 4), 2)
    }
    ref.child(timestamp).set(data)
    print(f"Pushed data at {timestamp}: {data}")
    time.sleep(5)  # wait 5 seconds before pushing next data   
