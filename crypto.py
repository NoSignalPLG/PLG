import os
import hashlib
import hmac

ITERATIONS = 600000
SALT_LEN = 16
NONCE_LEN = 16
TAG_LEN = 32
KEY_LEN = 32


def _derive_keys(password, salt):
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS, dklen=KEY_LEN * 2)
    return key[:KEY_LEN], key[KEY_LEN:]


def _xor_keystream(enc_key, nonce, data):
    out = bytearray(len(data))
    for block, start in enumerate(range(0, len(data), 32)):
        stream = hashlib.sha256(enc_key + nonce + block.to_bytes(8, "big")).digest()
        chunk = data[start:start + 32]
        for i, byte in enumerate(chunk):
            out[start + i] = byte ^ stream[i]
    return bytes(out)


def encrypt_message(message, password):
    salt = os.urandom(SALT_LEN)
    enc_key, mac_key = _derive_keys(password, salt)
    nonce = os.urandom(NONCE_LEN)
    ciphertext = _xor_keystream(enc_key, nonce, message.encode("utf-8"))
    tag = hmac.new(mac_key, nonce + ciphertext, hashlib.sha256).digest()
    return salt + nonce + tag + ciphertext


def decrypt_message(encrypted_data, password):
    if len(encrypted_data) < SALT_LEN + NONCE_LEN + TAG_LEN:
        raise ValueError("Incorrect password or tampered data.")
    salt = encrypted_data[:SALT_LEN]
    nonce = encrypted_data[SALT_LEN:SALT_LEN + NONCE_LEN]
    tag = encrypted_data[SALT_LEN + NONCE_LEN:SALT_LEN + NONCE_LEN + TAG_LEN]
    ciphertext = encrypted_data[SALT_LEN + NONCE_LEN + TAG_LEN:]
    enc_key, mac_key = _derive_keys(password, salt)
    expected = hmac.new(mac_key, nonce + ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected):
        raise ValueError("Incorrect password or tampered data.")
    plaintext = _xor_keystream(enc_key, nonce, ciphertext)
    try:
        return plaintext.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("Incorrect password or tampered data.")
