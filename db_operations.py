"""
Database CRUD Operations

Provides all database operations for user management including:
- User retrieval and listing
- User creation and updates
- User deletion
- Password management
- Credential verification
"""
import sqlite3


def get_user_salt(user_id, db_path):
    """
    Retrieve user's password salt from database
    
    Args:
        user_id: User ID
        db_path: Path to database file
        
    Returns:
        str: Password salt or None if user not found
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    result = conn.execute(
        'SELECT salt FROM user_credentials WHERE user_id = ?',
        (user_id,)
    ).fetchone()
    conn.close()
    return result['salt'] if result else None


def get_user_by_id(user_id, db_path):
    """Get user information by user ID"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    user = conn.execute('''
        SELECT u.id as user_id, u.firstname, u.lastname, u.email,
               uc.phone,
               ucred.needs_password_change,
               ur.role_name, ur.is_admin,
               us.status as status_name, us.is_protected
        FROM users u
        LEFT JOIN user_contacts uc ON u.id = uc.user_id
        LEFT JOIN user_credentials ucred ON u.id = ucred.user_id
        LEFT JOIN user_roles ur ON u.id = ur.user_id
        LEFT JOIN user_status us ON u.id = us.user_id
        WHERE u.id = ?
    ''', (user_id,)).fetchone()
    conn.close()
    return user


def get_all_users(db_path, status_filter=None, search_query=None):
    """Get all users with optional filtering"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    query = '''
        SELECT u.id, u.firstname, u.lastname, u.email,
               uc.phone,
               ur.role_name, ur.is_admin,
               us.status, us.is_protected
        FROM users u
        LEFT JOIN user_contacts uc ON u.id = uc.user_id
        LEFT JOIN user_roles ur ON u.id = ur.user_id
        LEFT JOIN user_status us ON u.id = us.user_id
        WHERE 1=1
    '''
    params = []
    
    if status_filter and status_filter != 'all':
        query += ' AND us.status = ?'
        params.append(status_filter)
    
    if search_query:
        query += ''' AND (u.firstname LIKE ? OR u.lastname LIKE ? 
                     OR u.email LIKE ? OR uc.phone LIKE ?)'''
        search_pattern = f'%{search_query}%'
        params.extend([search_pattern] * 4)
    
    query += ' ORDER BY u.id DESC'
    
    users = conn.execute(query, params).fetchall()
    conn.close()
    return users


def update_user_status(user_id, new_status, db_path):
    """Update user status"""
    conn = sqlite3.connect(db_path)
    conn.execute('UPDATE user_status SET status = ?, status_changed_at = CURRENT_TIMESTAMP WHERE user_id = ?',
                 (new_status, user_id))
    conn.commit()
    conn.close()


def delete_user(user_id, db_path):
    """Delete a user (CASCADE will handle related records)"""
    conn = sqlite3.connect(db_path)
    conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()


def update_user_info(user_id, firstname, lastname, email, phone, role, db_path):
    """Update user information"""
    conn = sqlite3.connect(db_path)
    
    # Update users table
    conn.execute('UPDATE users SET firstname = ?, lastname = ?, email = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
                 (firstname, lastname, email, user_id))
    
    # Update user_contacts table
    conn.execute('UPDATE user_contacts SET phone = ? WHERE user_id = ?',
                 (phone, user_id))
    
    # Update user_roles table
    conn.execute('UPDATE user_roles SET role_name = ?, is_admin = ? WHERE user_id = ?',
                 (role, 1 if role == 'admin' else 0, user_id))
    
    conn.commit()
    conn.close()


def update_user_password(user_id, password_hash, salt, db_path):
    """Update user password"""
    conn = sqlite3.connect(db_path)
    conn.execute('''UPDATE user_credentials 
                    SET password_hash = ?, salt = ?, needs_password_change = 0, last_password_change = CURRENT_TIMESTAMP 
                    WHERE user_id = ?''',
                 (password_hash, salt, user_id))
    conn.commit()
    conn.close()


def verify_user_credentials(email, password, check_password_func, db_path):
    """Verify user login credentials"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    user = conn.execute('''
        SELECT u.id as user_id, u.firstname, u.lastname, u.email,
               uc.password_hash, uc.salt, uc.needs_password_change,
               ur.role_name, ur.is_admin,
               us.status as status_name
        FROM users u
        JOIN user_credentials uc ON u.id = uc.user_id
        JOIN user_roles ur ON u.id = ur.user_id
        JOIN user_status us ON u.id = us.user_id
        WHERE u.email = ?
    ''', (email,)).fetchone()
    
    conn.close()
    
    if user and check_password_func(password, user['password_hash'], user['salt']):
        return user
    return None


def create_user(firstname, lastname, email, phone, password_hash, salt, db_path):
    """Create a new user"""
    conn = sqlite3.connect(db_path)
    
    # Insert into users table
    cursor = conn.execute(
        'INSERT INTO users (firstname, lastname, email) VALUES (?, ?, ?)',
        (firstname, lastname, email)
    )
    user_id = cursor.lastrowid
    
    # Insert into user_contacts table
    conn.execute(
        'INSERT INTO user_contacts (user_id, phone) VALUES (?, ?)',
        (user_id, phone)
    )
    
    # Insert into user_credentials table
    conn.execute(
        'INSERT INTO user_credentials (user_id, password_hash, salt, needs_password_change) VALUES (?, ?, ?, ?)',
        (user_id, password_hash, salt, 0)
    )
    
    # Insert into user_roles table (default: user)
    conn.execute(
        'INSERT INTO user_roles (user_id, role_name, is_admin) VALUES (?, ?, ?)',
        (user_id, 'user', 0)
    )
    
    # Insert into user_status table (default: Awaiting Approval)
    conn.execute(
        'INSERT INTO user_status (user_id, status) VALUES (?, ?)',
        (user_id, 'Awaiting Approval')
    )
    
    conn.commit()
    conn.close()
    return user_id


def set_needs_password_change(user_id, needs_change, db_path):
    """Set needs_password_change flag for user"""
    conn = sqlite3.connect(db_path)
    conn.execute('UPDATE user_credentials SET needs_password_change = ? WHERE user_id = ?',
                 (1 if needs_change else 0, user_id))
    conn.commit()
    conn.close()
