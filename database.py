"""
Database Schema and Initialization

This module handles database creation, schema definition, and initial seeding.
Uses a normalized database structure with 5 related tables.
"""
import sqlite3
import os
import hashlib


def get_db(db_path):
    """
    Get database connection with Row factory
    
    Args:
        db_path: Path to SQLite database file
        
    Returns:
        sqlite3.Connection: Database connection object
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password_for_admin(password, salt, iterations=100000):
    """
    Hash password using PBKDF2-SHA256 for admin user seeding
    
    Args:
        password: Plain text password
        salt: Password salt
        iterations: Number of PBKDF2 iterations
        
    Returns:
        str: Hexadecimal password hash
    """
    return hashlib.pbkdf2_hmac(
        'sha256',
        password.encode(),
        salt.encode(),
        iterations
    ).hex()


def init_db(app_config, db_path):
    """Initialize database with normalized schema"""
    conn = get_db(db_path)
    cur = conn.cursor()
    
    # Table 1: users - Core user identity information
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            firstname TEXT NOT NULL,
            lastname TEXT,
            email TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table 2: user_contacts - Contact information (1:1 with users)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS user_contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            phone TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Table 3: user_credentials - Authentication data (1:1 with users)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS user_credentials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            needs_password_change INTEGER DEFAULT 0,
            last_password_change TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Table 4: user_roles - Role/permission management (1:1 with users)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS user_roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            is_admin INTEGER DEFAULT 0,
            role_name TEXT DEFAULT 'user',
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Table 5: user_status - Account status tracking (1:1 with users)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS user_status (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            status TEXT DEFAULT 'Awaiting Approval',
            status_changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status_changed_by INTEGER,
            is_protected INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (status_changed_by) REFERENCES users(id)
        )
    ''')
    
    # Seed admin if not exists
    admin_email = app_config['DEFAULT_ADMIN_EMAIL']
    cur.execute("SELECT id FROM users WHERE email = ?", (admin_email,))
    admin_user = cur.fetchone()
    
    if not admin_user:
        # Insert admin user
        cur.execute('''
            INSERT INTO users (firstname, lastname, email)
            VALUES (?, ?, ?)
        ''', (app_config['DEFAULT_ADMIN_FIRSTNAME'], app_config['DEFAULT_ADMIN_LASTNAME'], admin_email))
        admin_id = cur.lastrowid
        
        # Insert admin contact
        cur.execute('''
            INSERT INTO user_contacts (user_id, phone)
            VALUES (?, ?)
        ''', (admin_id, app_config['DEFAULT_ADMIN_PHONE']))
        
        # Insert admin credentials
        salt_length = app_config.get('SALT_LENGTH', 32)
        salt = os.urandom(salt_length).hex()
        password_hash = hash_password_for_admin(
            app_config['DEFAULT_ADMIN_PASSWORD'], 
            salt, 
            app_config.get('PBKDF2_ITERATIONS', 100000)
        )
        cur.execute('''
            INSERT INTO user_credentials (user_id, password_hash, salt, needs_password_change, last_password_change)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (admin_id, password_hash, salt, 0))
        
        # Insert admin role
        cur.execute('''
            INSERT INTO user_roles (user_id, is_admin, role_name)
            VALUES (?, ?, ?)
        ''', (admin_id, 1, 'admin'))
        
        # Insert admin status (Active and Protected)
        cur.execute('''
            INSERT INTO user_status (user_id, status, status_changed_by, is_protected)
            VALUES (?, ?, ?, ?)
        ''', (admin_id, 'Active', admin_id, 1))
    
    conn.commit()
    conn.close()
