"""
Data Encryption
Implements encryption for data at rest and in transit
"""

from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import logging

logger = logging.getLogger(__name__)


class EncryptionManager:
    """Manages encryption/decryption with key rotation support."""
    
    def __init__(self, master_key: Optional[bytes] = None):
        """
        Initialize encryption manager.
        
        Args:
            master_key: Master encryption key
        """
        if master_key is None:
            # Generate a new key if not provided
            master_key = Fernet.generate_key()
        
        self.master_key = master_key
        self.fernet = Fernet(master_key)
        self.key_rotation_history = []
        logger.info("Encryption manager initialized")
    
    def encrypt_data(self, data: str) -> str:
        """
        Encrypt data using symmetric encryption.
        
        Args:
            data: Data to encrypt
            
        Returns:
            Encrypted data as base64 string
        """
        if not data:
            return ""
        
        try:
            encrypted = self.fernet.encrypt(data.encode('utf-8'))
            return base64.urlsafe_b64encode(encrypted).decode('utf-8')
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """
        Decrypt data.
        
        Args:
            encrypted_data: Encrypted data as base64 string
            
        Returns:
            Decrypted data
        """
        if not encrypted_data:
            return ""
        
        try:
            decoded = base64.urlsafe_b64decode(encrypted_data.encode('utf-8'))
            decrypted = self.fernet.decrypt(decoded)
            return decrypted.decode('utf-8')
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def rotate_key(self):
        """
        Rotate encryption key.
        
        Creates new Fernet instance with new key and logs rotation.
        """
        old_key = self.master_key
        self.master_key = Fernet.generate_key()
        self.fernet = Fernet(self.master_key)
        
        rotation_record = {
            "rotated_at": datetime.utcnow().isoformat(),
            "old_key_hash": hashlib.sha256(old_key).hexdigest()[:16]
        }
        self.key_rotation_history.append(rotation_record)
        
        logger.info("Encryption key rotated")
    
    def generate_key_from_password(self, password: str, salt: Optional[bytes] = None) -> bytes:
        """
        Generate encryption key from password.
        
        Args:
            password: Password
            salt: Salt for key derivation
            
        Returns:
            Encryption key
        """
        if salt is None:
            salt = b'driva_default_salt_change_me'
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        key = base64.urlsafe_b64encode(
            kdf.derive(password.encode())
        )
        
        return key
    
    def encrypt_dict(self, data: Dict) -> str:
        """
        Encrypt dictionary data.
        
        Args:
            data: Dictionary to encrypt
            
        Returns:
            Encrypted data
        """
        import json
        json_str = json.dumps(data)
        return self.encrypt_data(json_str)
    
    def decrypt_dict(self, encrypted_data: str) -> Dict:
        """
        Decrypt dictionary data.
        
        Args:
            encrypted_data: Encrypted data
            
        Returns:
            Decrypted dictionary
        """
        import json
        decrypted = self.decrypt_data(encrypted_data)
        return json.loads(decrypted)


# Global encryption manager instance
encryption_manager = EncryptionManager()

# Import datetime and hashlib for use in functions
from datetime import datetime
import hashlib
from typing import Dict

