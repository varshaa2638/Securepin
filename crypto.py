import json
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


KEY_SIZE = 32  # 32 bytes = 256 bits
ITERATIONS = 100000  # Number of iterations for PBKDF2

def encrypt(password, data):
    """
    Encrypts the user's data (a Python dict) with a master password.
    Returns a dictionary containing all the parts needed for decryption.
    """
    try:
        data_bytes = json.dumps(data).encode('utf-8')
        salt = get_random_bytes(16)
       
       
        key = PBKDF2(password.encode('utf-8'), salt, dkLen=KEY_SIZE, count=ITERATIONS)
        
        cipher = AES.new(key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(data_bytes)
        
        return {
            'salt': salt.hex(),
            'nonce': cipher.nonce.hex(),
            'tag': tag.hex(),
            'ciphertext': ciphertext.hex()
        }
    except Exception as e:
        print(f"Encryption error: {e}")
        return None

def decrypt(password, stored_data_dict):
    """
    Decrypts the stored data (a dict) with the master password.
    Returns the original Python dict on success, or None on failure.
    """
    try:
        salt = bytes.fromhex(stored_data_dict['salt'])
        nonce = bytes.fromhex(stored_data_dict['nonce'])
        tag = bytes.fromhex(stored_data_dict['tag'])
        ciphertext = bytes.fromhex(stored_data_dict['ciphertext'])

        
        key = PBKDF2(password.encode('utf-8'), salt, dkLen=KEY_SIZE, count=ITERATIONS)

        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        data_bytes = cipher.decrypt_and_verify(ciphertext, tag)
        data = json.loads(data_bytes.decode('utf-8'))
        return data

    except (ValueError, KeyError, TypeError) as e:
        print(f"Decryption failed: {e}")
        return None