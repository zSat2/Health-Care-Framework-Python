import paho.mqtt.client as mqtt
import json
import time
import random
from crypto_utils import encrypt_message, generate_hmac
from config import AES_KEY, HMAC_KEY, BROKER, PORT, TOPIC, DEVICE_ID, USERNAME, PASSWORD


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[✔] Connected to broker at {BROKER}:{PORT}")
    else:
        print(f"[✘] Connection failed with code {rc}")


def on_publish(client, userdata, mid):
    print(f"[✔] Message {mid} published successfully")


def generate_random_sensor_data():
    """Generate random sensor data within a specified range, including healthy SpO2."""
    temperature = random.uniform(20.0, 34.5)  # Temperature between 20.0 and 34.5 °C
    humidity = random.uniform(30.0, 80.0)     # Humidity between 30% and 80%
    heart_rate = random.randint(45, 110)      # Heart rate between 45 and 110 bpm
    spo2 = random.uniform(95.0, 100.0)        # SpO2 between 95% and 100% (healthy range)
    # Round values for consistency
    return {
        "temperature": round(temperature, 2),
        "humidity": round(humidity, 2),
        "heart_rate": heart_rate,
        "spo2": round(spo2, 1)
    }


def publish_sensor_data():
    client = mqtt.Client()

    # Secure connection setup (TLS/SSL)
    import os
    cert_dir = os.path.join(os.path.dirname(__file__), "certs")
    client.tls_set(
        ca_certs=os.path.join(cert_dir, "ca.crt"),
        certfile=os.path.join(cert_dir, "client.crt"),
        keyfile=os.path.join(cert_dir, "client.key")
    )
    client.username_pw_set(USERNAME, PASSWORD)

    # Set callbacks
    client.on_connect = on_connect
    client.on_publish = on_publish

    # Connect to broker
    client.connect(BROKER, PORT)

    while True:
        # Generate random sensor data
        sensor_data = generate_random_sensor_data()

        # Encrypt the sensor data
        encrypted_data = encrypt_message(json.dumps(sensor_data), AES_KEY)

        # Generate HMAC for the encrypted data
        hmac_value = generate_hmac(encrypted_data, HMAC_KEY)

        # Prepare payload with encrypted data and HMAC
        payload = {
            "device_id": DEVICE_ID,
            "data": encrypted_data,
            "hmac": hmac_value
        }

        # Publish data
        client.publish(TOPIC, json.dumps(payload))
        print(f"[✔] Data sent to topic {TOPIC}: {sensor_data}")
        time.sleep(10)  # Publish data every 10 seconds

    # Start the MQTT loop
    client.loop_forever()


if __name__ == "__main__":
    publish_sensor_data()
