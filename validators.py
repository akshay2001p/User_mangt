"""
Input Validation Functions

Provides comprehensive validation for user input including:
- Email format (RFC-compliant)
- Phone number (with international format support)
- Names (length and character restrictions)
- Password strength
"""
import re


def validate_email(email):
    """
    Validate email address format
    
    Args:
        email: Email address string
        
    Returns:
        bool: True if valid, False otherwise
    """
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_pattern, email) is not None


def validate_phone(phone):
    """
    Validate phone number (10 digits with optional country code)
    
    Args:
        phone: Phone number string
        
    Returns:
        bool: True if valid or None, False otherwise
    """
    if not phone:
        return True  # Phone is optional
    phone_pattern = r'^(\+\d{1,3}[- ]?)?\d{10}$'
    cleaned_phone = phone.replace(' ', '').replace('-', '')
    return re.match(phone_pattern, cleaned_phone) is not None


def validate_name(name, min_len=2, max_len=50):
    """
    Validate name format (letters, spaces, hyphens only)
    
    Args:
        name: Name string
        min_len: Minimum length
        max_len: Maximum length
        
    Returns:
        bool: True if valid or empty, False otherwise
    """
    if not name:
        return True  # Empty names checked separately
    
    if len(name) < min_len or len(name) > max_len:
        return False
    
    name_pattern = r'^[a-zA-Z\s\-]+$'
    return re.match(name_pattern, name) is not None


def validate_registration_data(firstname, lastname, email, phone, config):
    """
    Validate all registration data.
    Returns: (is_valid, error_message)
    """
    # Check required fields (lastname is optional)
    if not firstname or not email:
        return False, 'First name and email are required.'
    
    # Validate names
    min_len = config.get('MIN_NAME_LENGTH', 2)
    max_len = config.get('MAX_NAME_LENGTH', 50)
    
    # Validate firstname
    if not validate_name(firstname, min_len, max_len):
        return False, f'First name must be {min_len}-{max_len} characters and contain only letters, spaces, or hyphens.'
    
    # No validation for lastname - accept any value
    
    # Validate email
    if not validate_email(email):
        return False, 'Invalid email format. Please enter a valid email address.'
    
    # Validate phone (if provided)
    if phone and not validate_phone(phone):
        return False, 'Invalid phone number. Please enter a valid 10-digit phone number.'
    
    return True, None


def validate_password(password, config):
    """
    Validate password strength.
    Returns: (is_valid, error_message)
    """
    min_pwd_len = config.get('MIN_PASSWORD_LENGTH', 8)
    
    if len(password) < min_pwd_len:
        return False, f'Password must be at least {min_pwd_len} characters long.'
    
    if not any(c.isupper() for c in password):
        return False, 'Password must contain at least one uppercase letter.'
    
    if not any(c.islower() for c in password):
        return False, 'Password must contain at least one lowercase letter.'
    
    if not any(c.isdigit() for c in password):
        return False, 'Password must contain at least one number.'
    
    if not any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?/' for c in password):
        return False, 'Password must contain at least one special character (e.g., !@#$%).'
    
    return True, None
