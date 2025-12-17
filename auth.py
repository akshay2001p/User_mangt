"""
Authentication Utilities

Provides secure password hashing and verification using PBKDF2-SHA256.
Default: 100,000 iterations for optimal security.
"""
import hashlib


def hash_password(password, salt, iterations=100000):
    """
    Hash password using PBKDF2-SHA256
    
    Args:
        password: Plain text password
        salt: Password salt (hex string)
        iterations: Number of PBKDF2 iterations (default: 100,000)
        
    Returns:
        str: Hexadecimal password hash
    """
    return hashlib.pbkdf2_hmac(
        'sha256',
        password.encode(),
        salt.encode(),
        iterations
    ).hex()


def check_password(password, stored_hash, salt, iterations=100000):
    """
    Verify password against stored hash
    
    Args:
        password: Plain text password to verify
        stored_hash: Stored password hash
        salt: Password salt
        iterations: Number of PBKDF2 iterations (default: 100,000)
        
    Returns:
        bool: True if password matches, False otherwise
    """
    return hash_password(password, salt, iterations) == stored_hash
