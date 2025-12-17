"""
Helper Functions

Utility functions for database operations and validation checks.
"""
from database import get_db


def check_duplicate_user(db_path, email, phone=None, exclude_user_id=None):
    """
    Check for duplicate email or phone number in database
    
    Args:
        db_path: Path to database file
        email: Email address to check
        phone: Phone number to check (optional)
        exclude_user_id: User ID to exclude from check (for updates)
        
    Returns:
        tuple: (is_duplicate: bool, error_message: str or None)
    """
    conn = get_db(db_path)
    cur = conn.cursor()
    
    # Check duplicate email
    if exclude_user_id:
        cur.execute("SELECT id, email FROM users WHERE email = ? AND id != ?", (email, exclude_user_id))
    else:
        cur.execute("SELECT id, email FROM users WHERE email = ?", (email,))
    
    email_exists = cur.fetchone()
    if email_exists:
        conn.close()
        return True, 'Email already registered. Please use a different email address.'
    
    # Check duplicate phone (if provided)
    if phone:
        if exclude_user_id:
            cur.execute("""
                SELECT uc.user_id, u.email 
                FROM user_contacts uc
                JOIN users u ON uc.user_id = u.id
                WHERE uc.phone = ? AND uc.user_id != ?
            """, (phone, exclude_user_id))
        else:
            cur.execute("""
                SELECT uc.user_id, u.email 
                FROM user_contacts uc
                JOIN users u ON uc.user_id = u.id
                WHERE uc.phone = ?
            """, (phone,))
        
        phone_exists = cur.fetchone()
        if phone_exists:
            conn.close()
            return True, 'Phone number already registered with another account.'
    
    conn.close()
    return False, None
