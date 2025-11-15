from flask import Flask, render_template, jsonify, request, redirect, url_for, session, send_file
import paho.mqtt.client as mqtt
import ssl, json, os, time, csv
from datetime import datetime
from io import BytesIO
from crypto_utils import decrypt_message, verify_hmac
from anomaly_detection import is_anomalous
from config import AES_KEY, HMAC_KEY, BROKER, PORT, TOPIC, USERNAME, PASSWORD

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Admin credentials
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

# TLS certificate info for display
tls_info = {
    'ca': os.path.abspath('certs/ca.crt'),
    'cert': os.path.abspath('certs/client.crt'),
    'key': os.path.abspath('certs/client.key')
}

# In-memory storage
sensor_data = {
    'heart_rate': None,
    'temperature': None,
    'spo2': None,
    'fall_detected': None
}
raw_encrypted_payload = ''
anomaly_history = []
message_timestamps = {}
flask_start_time = time.time()

# NEW: Track when MQTT connected and which sensors have sent data
mqtt_start_time = None
connected_sensors = set()

# MQTT callbacks
def on_connect(client, userdata, flags, rc):
    global mqtt_start_time
    if rc == 0:
        print("[Flask-MQTT] ✅ Connected to broker.")
        mqtt_start_time = time.time()                     # record MQTT start time
        client.subscribe(TOPIC)
    else:
        print(f"[Flask-MQTT] ❌ Connection failed: {rc}")

def on_message(client, userdata, msg):
    global sensor_data, raw_encrypted_payload, anomaly_history, message_timestamps, connected_sensors
    raw = msg.payload.decode(errors='ignore')
    raw_encrypted_payload = raw
    print("[Flask-MQTT] 📩 Raw payload:", raw)
    try:
        packet = json.loads(raw)
        # NEW: track sensor device IDs
        device_id = packet.get('device_id')
        if device_id:
            connected_sensors.add(device_id)

        encrypted = packet['data']
        tag = packet['hmac']

        # Verify HMAC
        if not verify_hmac(encrypted, tag, HMAC_KEY):
            print("[Flask-MQTT] ❌ HMAC verification failed.")
            return

        # Decrypt
        decrypted = decrypt_message(encrypted, AES_KEY)
        data = json.loads(decrypted)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Safely convert to numeric
        hr = None
        temp = None
        spo2_val = None
        try:
            hr = int(data.get('heart_rate'))
        except:
            pass
        try:
            temp = float(data.get('temperature'))
        except:
            pass
        try:
            spo2_val = float(data.get('spo2', ''))
        except:
            pass

        sensor_data.update({
            'heart_rate': hr,
            'temperature': temp,
            'spo2': spo2_val,
            'fall_detected': bool(data.get('fall_detected', False))
        })

        # NEW: record last message time
        message_timestamps['last_sensor'] = timestamp

        # Anomaly detection
        if hr is not None and temp is not None and spo2_val is not None and is_anomalous(data):
            print("[Flask-MQTT] ⚠️ Anomaly detected.", data)
            anomaly_history.insert(0, {'timestamp': timestamp, **sensor_data})
            anomaly_history[:] = anomaly_history[:50]
        else:
            print("[Flask-MQTT] ✔️ Valid data.")

    except Exception as e:
        print("[Flask-MQTT] ❌ Error processing message:", e)

# Start MQTT client
def start_mqtt():
    client = mqtt.Client()
    client.username_pw_set(USERNAME, PASSWORD)
    client.tls_set(
        ca_certs='certs/ca.crt',
        certfile='certs/client.crt',
        keyfile='certs/client.key',
        tls_version=ssl.PROTOCOL_TLSv1_2
    )
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()

start_mqtt()

# Flask routes
@app.route('/')
def index():
    return render_template(
        'index.html',
        tls_files=tls_info,
        username=USERNAME,
        raw_encrypted=raw_encrypted_payload
    )

@app.route('/data')
def data():
    # Calculate uptime values
    flask_uptime = int(time.time() - flask_start_time)
    mqtt_uptime = int(time.time() - mqtt_start_time) if mqtt_start_time else None
    sensor_count = len(connected_sensors)

    # Prepare moving average data for front-end
    moving_avg = {
        'heart_rate': sensor_data['heart_rate'],
        'temperature': sensor_data['temperature'],
        'spo2': sensor_data['spo2']
    }

    # Prepare threshold alerts
    alerts = {
        'heart_rate_alert': moving_avg['heart_rate'] is not None and moving_avg['heart_rate'] > 120,
        'temperature_alert': moving_avg['temperature'] is not None and moving_avg['temperature'] > 38,
        #'spo2_alert': moving_avg['spo2'] is not None and moving_avg['spo2'] < 90
    }

    return jsonify({
        **sensor_data,
        'raw_encrypted': raw_encrypted_payload,
        'tls_files': tls_info,
        'username': USERNAME,
        'moving_avg': moving_avg,
        'alerts': alerts,
        'uptime_seconds': flask_uptime,
        'mqtt_uptime_seconds': mqtt_uptime,
        'sensor_count': sensor_count,
        'last_message_time': message_timestamps.get('last_sensor')
    })

@app.route('/history')
def history_view():
    return render_template('history.html', history=anomaly_history)

@app.route('/anomalies')
def anomalies_api():
    return jsonify(anomaly_history)

@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin'] = True
            session['last_login'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            return redirect(url_for('admin_dashboard'))
        error = 'Invalid credentials'
    return render_template('admin_login.html', error=error)

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    return render_template(
        'admin_dashboard.html',
        last_login=session.get('last_login'),
        uptime_seconds=int(time.time() - flask_start_time),
        last_msg=message_timestamps.get('last_sensor'),
        jwt_status='Enabled (placeholder)',
        ip_whitelist_status='Active (placeholder)'
    )

@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

@app.route('/download/csv')
def download_csv():
    si = BytesIO()
    writer = csv.DictWriter(si, fieldnames=['timestamp', 'heart_rate', 'temperature', 'spo2', 'fall_detected'])
    writer.writeheader()
    for row in anomaly_history:
        writer.writerow(row)
    si.seek(0)
    return send_file(si, mimetype='text/csv', as_attachment=True, download_name='anomaly_history.csv')

if __name__ == '__main__':
    app.run(debug=True)
