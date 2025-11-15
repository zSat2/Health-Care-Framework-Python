# config.py

# AES Key for encryption (must be 16 bytes for AES‑128)
AES_KEY    = b'ThisIsA16ByteKey'
# HMAC Key for HMAC generation and verification
HMAC_KEY   = b'SharedHMACKey123'

# MQTT Broker Configuration
BROKER     = "localhost"
PORT       = 8883                    # TLS port
TOPIC      = "health/data"

# MQTT Authentication — must match your mosquitto_passwd file
USERNAME   = "testuser"
PASSWORD   = "Sattu"

# Device identifier
DEVICE_ID  = "sensor_001"
