import os
import base64
import hashlib
import logging
from cryptography.fernet import Fernet
from app.config import settings

logger = logging.getLogger(__name__)

def get_fernet_key() -> bytes:
    # Derive a valid 32-byte URL-safe base64 key from the configured secret key
    key_hash = hashlib.sha256(settings.secret_key.encode()).digest()
    return base64.urlsafe_b64encode(key_hash)

_fernet = None

def get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        _fernet = Fernet(get_fernet_key())
    return _fernet

def encrypt_file(file_path: str) -> bool:
    """Read file from disk, encrypt its content, and write it back."""
    if not os.path.exists(file_path):
        return False
    try:
        with open(file_path, "rb") as f:
            data = f.read()
        encrypted = get_fernet().encrypt(data)
        with open(file_path, "wb") as f:
            f.write(encrypted)
        return True
    except Exception as e:
        logger.error(f"Error encrypting file {file_path}: {e}")
        return False

def decrypt_file_to_bytes(file_path: str) -> bytes | None:
    """Read encrypted file from disk, decrypt it, and return raw bytes in-memory."""
    if not os.path.exists(file_path):
        return None
    try:
        with open(file_path, "rb") as f:
            encrypted_data = f.read()
        return get_fernet().decrypt(encrypted_data)
    except Exception as e:
        logger.error(f"Error decrypting file {file_path}: {e}")
        # If it fails, maybe it's not encrypted yet (e.g. testing)
        try:
            with open(file_path, "rb") as f:
                return f.read()
        except Exception:
            return None

def safe_delete_file(file_path: str) -> bool:
    """Delete a file from disk safely, ignoring errors if file doesn't exist."""
    if not file_path:
        return False
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"File deleted: {file_path}")
            return True
    except Exception as e:
        logger.error(f"Error deleting file {file_path}: {e}")
    return False
