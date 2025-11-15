# Secure Healthcare Monitoring Framework

A secure, real-time healthcare monitoring system built with Python, MQTT, and Flask. This framework enables encrypted communication between IoT sensors and a central monitoring dashboard, with built-in anomaly detection and secure authentication.

## 🏥 Features

- **Secure MQTT Communication**: TLS/SSL encrypted MQTT messaging between sensors and server
- **Real-time Monitoring**: Live dashboard displaying heart rate, temperature, SpO2, and fall detection
- **Anomaly Detection**: Automatic detection of abnormal health parameters
- **Encryption**: AES-128 encryption with HMAC verification for data integrity
- **Web Dashboard**: Flask-based web interface with real-time updates
- **Admin Panel**: Secure admin dashboard for system monitoring
- **Multiple Interfaces**: Web dashboard and Tkinter GUI dashboard options
- **Data Export**: CSV export functionality for anomaly history

## 📋 Prerequisites

Before running this project, ensure you have the following installed:

- **Python 3.7+**
- **Mosquitto MQTT Broker** (Eclipse Mosquitto)
- **OpenSSL** (for certificate generation)

### Installing Mosquitto

#### Windows
1. Download from [Eclipse Mosquitto Downloads](https://mosquitto.org/download/)
2. Install and add to PATH
3. Or use Chocolatey: `choco install mosquitto`

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install mosquitto mosquitto-clients
```

#### macOS
```bash
brew install mosquitto
```

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/zSat2/Health-Care-Framework-Python.git
   cd Health-Care-Framework-Python
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Generate TLS Certificates**

   The project requires TLS certificates for secure MQTT communication. You'll need to generate:
   - CA certificate
   - Server certificate
   - Client certificate

   **Option 1: Use existing certificates** (if provided in `certs/` folder)
   
   **Option 2: Generate new certificates** (recommended for production):
   
   ```bash
   # Create certs directory
   mkdir certs
   cd certs
   
   # Generate CA private key
   openssl genrsa -out ca.key 2048
   
   # Generate CA certificate
   openssl req -new -x509 -days 365 -key ca.key -out ca.crt
   
   # Generate server private key
   openssl genrsa -out server.key 2048
   
   # Generate server certificate signing request
   openssl req -new -key server.key -out server.csr
   
   # Sign server certificate with CA
   openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 365
   
   # Generate client private key
   openssl genrsa -out client.key 2048
   
   # Generate client certificate signing request
   openssl req -new -key client.key -out client.csr
   
   # Sign client certificate with CA
   openssl x509 -req -in client.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out client.crt -days 365
   
   cd ..
   ```

4. **Configure MQTT Password File**

   Create a password file for MQTT authentication:
   ```bash
   mosquitto_passwd -c certs/passwordfile.txt testuser
   # Enter password when prompted (default: Sattu)
   ```

5. **Update Configuration**

   Edit `config.py` and `mosquitto.conf` to match your setup:
   - Update certificate paths if needed
   - Modify MQTT broker address if not using localhost
   - Change default credentials (username/password) for production use

## 🏃 Running the Application

### Step 1: Start Mosquitto MQTT Broker

Open a terminal and start the MQTT broker:

```bash
# Windows
mosquitto -c mosquitto.conf

# Linux/macOS
mosquitto -c mosquitto.conf
```

The broker will start on port **8884** (TLS) as configured in `mosquitto.conf`.

### Step 2: Start the Flask Web Dashboard

Open a new terminal and run:

```bash
python app.py
```

The web dashboard will be available at: **http://localhost:5000**

### Step 3: Start the Sensor Client

Open another terminal and run:

```bash
python sensor_client.py
```

This will start publishing encrypted health sensor data to the MQTT broker every 10 seconds.

### Step 4: (Optional) Start Tkinter Dashboard

For an alternative GUI dashboard:

```bash
python dashboard.py
```

### Step 5: (Optional) Start Secure Server

For command-line monitoring:

```bash
python secure_server.py
```

## 📱 Accessing the Dashboard

### Web Dashboard
- **Main Dashboard**: http://localhost:5000
- **Anomaly History**: http://localhost:5000/history
- **Admin Dashboard**: http://localhost:5000/admin
  - Username: `admin`
  - Password: `admin123`

### Features Available:
- Real-time sensor data visualization
- Heart rate, temperature, and SpO2 monitoring
- Anomaly detection alerts
- System uptime and connection status
- CSV export of anomaly history

## 🔧 Configuration

### Main Configuration (`config.py`)

```python
# Encryption keys (CHANGE IN PRODUCTION!)
AES_KEY = b'ThisIsA16ByteKey'  # Must be exactly 16 bytes
HMAC_KEY = b'SharedHMACKey123'

# MQTT Broker Settings
BROKER = "localhost"
PORT = 8883  # TLS port
TOPIC = "health/data"

# MQTT Authentication
USERNAME = "testuser"
PASSWORD = "Sattu"  # Change in production!

# Device ID
DEVICE_ID = "sensor_001"
```

### MQTT Broker Configuration (`mosquitto.conf`)

The configuration file sets up:
- TLS listener on port 8884
- Certificate-based authentication
- Password file authentication
- Disabled anonymous access

**Important**: Update certificate paths in `mosquitto.conf` to match your system paths.

## 🔒 Security Features

1. **TLS/SSL Encryption**: All MQTT traffic is encrypted using TLS
2. **AES-128 Encryption**: Sensor data is encrypted before transmission
3. **HMAC Verification**: Message integrity verification using HMAC-SHA256
4. **Certificate Authentication**: Client certificates for device authentication
5. **Password Authentication**: Username/password authentication for MQTT
6. **Anomaly Detection**: Real-time detection of abnormal health parameters

## 📊 Anomaly Detection

The system detects anomalies based on:
- **Heart Rate**: Normal range 50-100 bpm
- **Temperature**: Normal range 20.0-30.0 °C

Anomalies are logged and displayed in the history dashboard.

## 🗂️ Project Structure

```
Health-Care-Framework-Python/
├── app.py                 # Flask web application
├── dashboard.py           # Tkinter GUI dashboard
├── sensor_client.py       # MQTT sensor client
├── secure_server.py       # Secure MQTT server
├── crypto_utils.py        # Encryption/decryption utilities
├── anomaly_detection.py   # Anomaly detection logic
├── config.py             # Configuration settings
├── mosquitto.conf        # MQTT broker configuration
├── requirements.txt      # Python dependencies
├── certs/                # TLS certificates (not in repo)
│   ├── ca.crt
│   ├── server.crt
│   ├── server.key
│   ├── client.crt
│   ├── client.key
│   └── passwordfile.txt
└── templates/            # Flask HTML templates
    ├── index.html
    ├── history.html
    ├── admin_dashboard.html
    └── admin_login.html
```

## 🛠️ Troubleshooting

### MQTT Connection Issues
- Ensure Mosquitto broker is running: `mosquitto -c mosquitto.conf`
- Check certificate paths in `mosquitto.conf` and Python files
- Verify certificate files exist in `certs/` directory
- Check firewall settings for port 8884

### Certificate Errors
- Regenerate certificates if expired
- Ensure certificate paths are correct (use absolute paths)
- Verify CA certificate is used to sign both server and client certificates

### Import Errors
- Install all dependencies: `pip install -r requirements.txt`
- Ensure Python 3.7+ is being used

### Port Already in Use
- Change port in `mosquitto.conf` and `config.py`
- Or stop the process using the port

## 🔐 Security Recommendations

**⚠️ IMPORTANT**: Before deploying to production:

1. **Change default credentials**:
   - Update `ADMIN_USERNAME` and `ADMIN_PASSWORD` in `app.py`
   - Change MQTT `USERNAME` and `PASSWORD` in `config.py`
   - Use strong, unique passwords

2. **Generate strong encryption keys**:
   - Replace `AES_KEY` with a cryptographically secure 16-byte key
   - Replace `HMAC_KEY` with a strong random key

3. **Use proper certificate management**:
   - Use certificates from a trusted CA for production
   - Implement certificate rotation policies
   - Store private keys securely

4. **Network security**:
   - Use firewall rules to restrict access
   - Consider VPN for remote access
   - Implement IP whitelisting if needed

5. **Database security**:
   - Encrypt database files at rest
   - Implement proper backup procedures

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

For questions or issues, please open an issue on GitHub.

## 🙏 Acknowledgments

- Eclipse Mosquitto for MQTT broker
- Flask for web framework
- PyCryptodome for cryptographic functions
