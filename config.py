"""
Application Configuration

Loads configuration from environment variables with sensible defaults.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database settings
    DB_PATH = os.getenv('DB_PATH', 'users.db')
    
    # Security settings
    PBKDF2_ITERATIONS = int(os.getenv('PBKDF2_ITERATIONS', '100000'))
    SALT_LENGTH = int(os.getenv('SALT_LENGTH', '32'))
    
    # Validation settings
    MIN_NAME_LENGTH = int(os.getenv('MIN_NAME_LENGTH', '2'))
    MAX_NAME_LENGTH = int(os.getenv('MAX_NAME_LENGTH', '50'))
    MIN_PASSWORD_LENGTH = int(os.getenv('MIN_PASSWORD_LENGTH', '8'))
    
    # Default admin credentials
    DEFAULT_ADMIN_EMAIL = os.getenv('DEFAULT_ADMIN_EMAIL', 'admin@example.com')
    DEFAULT_ADMIN_PASSWORD = os.getenv('DEFAULT_ADMIN_PASSWORD', 'adminpass')
    DEFAULT_ADMIN_FIRSTNAME = os.getenv('DEFAULT_ADMIN_FIRSTNAME', 'Admin')
    DEFAULT_ADMIN_LASTNAME = os.getenv('DEFAULT_ADMIN_LASTNAME', 'User')
    DEFAULT_ADMIN_PHONE = os.getenv('DEFAULT_ADMIN_PHONE', '1234567890')


class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    TESTING = False


# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
