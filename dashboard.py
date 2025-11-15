import tkinter as tk
from tkinter import ttk
import sqlite3
import json
import ssl
import paho.mqtt.client as mqtt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from crypto_utils import decrypt_message, verify_hmac
from config import AES_KEY, HMAC_KEY, BROKER, PORT, TOPIC, USERNAME, PASSWORD
from datetime import datetime

class Dashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Healthcare Monitoring Dashboard")
        self.root.geometry("1200x700")

        # Table for raw data
        self.table = ttk.Treeview(
            root,
            columns=("Patient ID", "Heart Rate", "Temperature", "Timestamp"),
            show='headings'
        )
        for col in self.table["columns"]:
            self.table.heading(col, text=col)
        self.table.pack(expand=True, fill="both")

        # Charts for trends
        self.heart_rate_fig, self.heart_rate_ax = plt.subplots()
        self.temp_fig, self.temp_ax = plt.subplots()

        self.heart_rate_plot = FigureCanvasTkAgg(self.heart_rate_fig, master=root)
        self.temp_plot = FigureCanvasTkAgg(self.temp_fig, master=root)

        self.heart_rate_plot.get_tk_widget().pack(side=tk.LEFT, expand=True, fill='both')
        self.temp_plot.get_tk_widget().pack(side=tk.RIGHT, expand=True, fill='both')

        # Rolling data lists
        self.hr_data = []
        self.temp_data = []

    def update_table(self, data):
        self.table.insert(
            "",
            "end",
            values=(data.get("patient_id"), data.get("heart_rate"), data.get("temperature"), data.get("timestamp"))
        )

    def update_charts(self, data):
        hr = data.get("heart_rate")
        temp = data.get("temperature")
        if hr is not None:
            self.hr_data.append(hr)
        if temp is not None:
            self.temp_data.append(temp)
        self.hr_data = self.hr_data[-10:]
        self.temp_data = self.temp_data[-10:]

        self.heart_rate_ax.clear()
        self.temp_ax.clear()
        self.heart_rate_ax.plot(self.hr_data, label="Heart Rate")
        self.temp_ax.plot(self.temp_data, label="Temperature")
        self.heart_rate_ax.legend()
        self.temp_ax.legend()
        self.heart_rate_plot.draw()
        self.temp_plot.draw()

# MQTT callbacks
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        encrypted_data = payload.get("data")
        received_hmac = payload.get("hmac")

        # Verify HMAC on encrypted data
        if not verify_hmac(encrypted_data, received_hmac, HMAC_KEY):
            return

        # Decrypt message
        decrypted_text = decrypt_message(encrypted_data, AES_KEY)
        data = json.loads(decrypted_text)
        data['timestamp'] = data.get('timestamp') or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Update GUI
        userdata.update_table(data)
        userdata.update_charts(data)

        # Save to SQLite
        with sqlite3.connect("healthcare.db") as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS health_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    heart_rate INTEGER,
                    temperature REAL,
                    timestamp TEXT
                )
                """
            )
            cursor.execute(
                """
                INSERT INTO health_data (patient_id, heart_rate, temperature, timestamp)
                VALUES (?, ?, ?, ?)
                """,
                (
                    data.get("patient_id"),
                    data.get("heart_rate"),
                    data.get("temperature"),
                    data.get("timestamp")
                )
            )
            conn.commit()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    dashboard = Dashboard(root)

    client = mqtt.Client(userdata=dashboard)
    client.username_pw_set(USERNAME, PASSWORD)
    client.tls_set(
        ca_certs="certs/ca.crt",
        certfile="certs/client.crt",
        keyfile="certs/client.key",
        tls_version=ssl.PROTOCOL_TLSv1_2
    )
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()

    root.mainloop()
