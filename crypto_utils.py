import base64
import hmac
import hashlib
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

def pad(data):
    pad_len = AES.block_size - len(data) % AES.block_size
    return data + bytes([pad_len]) * pad_len

def unpad(data):
    pad_len = data[-1]
    return data[:-pad_len]

def encrypt_message(message, key):
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    encrypted = cipher.encrypt(pad(message.encode('utf-8')))
    return base64.b64encode(iv + encrypted).decode('utf-8')

def decrypt_message(encrypted_message, key):
    raw = base64.b64decode(encrypted_message)
    iv = raw[:16]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted = cipher.decrypt(raw[16:])
    return unpad(decrypted).decode('utf-8')

def generate_hmac(message, hmac_key):
    return hmac.new(hmac_key, message.encode(), hashlib.sha256).hexdigest()

def verify_hmac(message, hmac_to_check, hmac_key):
    expected = generate_hmac(message, hmac_key)
    return hmac.compare_digest(expected, hmac_to_check)
