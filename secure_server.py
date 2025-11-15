#!/usr/bin/env python3
import json
import ssl
import paho.mqtt.client as mqtt

from crypto_utils import decrypt_message, verify_hmac
from anomaly_detection import is_anomalous
from config import AES_KEY, HMAC_KEY, BROKER, PORT, TOPIC

# MQTT auth (must match what your sensor client uses)
USERNAME = "testuser"
PASSWORD = "Sattu"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[SecureServer] ✅ Connected to broker.")
        client.subscribe(TOPIC)
        print(f"[SecureServer] 📡 Subscribed to topic: {TOPIC}")
    else:
        print("[SecureServer] ❌ Connection failed, RC =", rc)

def on_message(client, userdata, msg):
    raw = msg.payload.decode()
    print("[SecureServer] 📩 Raw payload:", raw)
    try:
        packet = json.loads(raw)
        encrypted = packet["data"]
        hmac_val = packet["hmac"]

        if not verify_hmac(encrypted, hmac_val, HMAC_KEY):
            print("[SecureServer] ❌ HMAC verification failed.")
            return

        decrypted = decrypt_message(encrypted, AES_KEY)
        print("[SecureServer] 🔓 Decrypted payload:", decrypted)

        data = json.loads(decrypted)
        if is_anomalous(data):
            print("[SecureServer] ⚠️  Anomaly detected:", data)
        else:
            print("[SecureServer] ✔️ Valid data:", data)

    except Exception as e:
        print("[SecureServer] ⚠️  Error processing message:", e)

def main():
    import os
    cert_dir = os.path.join(os.path.dirname(__file__), "certs")
    client = mqtt.Client()
    client.username_pw_set(USERNAME, PASSWORD)
    client.tls_set(
        ca_certs=os.path.join(cert_dir, "ca.crt"),
        certfile=os.path.join(cert_dir, "client.crt"),
        keyfile=os.path.join(cert_dir, "client.key"),
        tls_version=ssl.PROTOCOL_TLSv1_2
    )
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, keepalive=60)
    client.loop_forever()

if __name__ == "__main__":
    main()
