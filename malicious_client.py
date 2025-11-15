# malicious_client.py
import paho.mqtt.client as mqtt
import json
import time
import base64
from config import BROKER, PORT, TOPIC

client = mqtt.Client()
client.connect(BROKER, PORT)

while True:
    fake_packet = {
        "device_id": "hacker_device",
        "data": base64.b64encode(b"FakeEncryptedData").decode(),
        "hmac": "invalidhmac123456"
    }
    client.publish(TOPIC, json.dumps(fake_packet))
    print("[Malicious] Fake data sent.")
    time.sleep(5)
