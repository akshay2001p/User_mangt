# User Management Flask Application - Project Structure

## Overview
This Flask application has been modularized into separate files for better code organization and maintainability.

## File Structure

```
UserMngmt_flask/
├── app.py                  # Main Flask application (routes and core logic)
├── config.py               # Configuration classes (Development/Production)
├── .env                    # Environment variables (SECRET_KEY, database config, etc.)
├── database.py             # Database schema and initialization
├── validators.py           # Input validation functions
├── auth.py                 # Password hashing utilities
├── helpers.py              # Database helper functions
├── decorators.py           # Flask decorators (@login_required, @admin_required)
├── db_operations.py        # Database CRUD operations
├── templates/              # HTML templates
│   ├── base.html
│   ├── register.html
│   ├── login.html
│   ├── home.html
│   ├── users.html
│   ├── edit.html
│   └── change_password.html
├── static/
│   ├── css/
│   │   └── style.css      # Application styles
│   └── js/
│       └── users.js       # AJAX user management
└── users.db                # SQLite database file
```

## Module Descriptions

### 1. **app.py** (Main Application)
- **Purpose**: Flask application initialization and route definitions
- **Key Components**:
  - Flask app initialization with configuration
  - Route handlers for all endpoints
  - Session management
  - Flash message handling
- **Routes**:
  - `/` - Index (redirects to home or login)
  - `/register` - User registration
  - `/login` - User login
  - `/home` - User dashboard
  - `/users` - Admin user management
  - `/api/users` - AJAX endpoint for user list
  - `/approve/<user_id>` - Approve pending users
  - `/delete/<user_id>` - Delete users
  - `/edit/<user_id>` - Edit user information
  - `/change_password` - Password change
  - `/logout` - Logout

### 2. **config.py** (Configuration)
- **Purpose**: Environment-based configuration management
- **Key Components**:
  - `Config` base class with common settings
  - `DevelopmentConfig` for development environment
  - `ProductionConfig` for production environment
  - Loads settings from `.env` file
- **Settings**:
  - SECRET_KEY, DB_PATH
  - Password requirements (min length, PBKDF2 iterations)
  - Name validation rules
  - Default admin credentials

### 3. **database.py** (Database Schema)
- **Purpose**: Database initialization and schema definition
- **Key Functions**:
  - `get_db(db_path)` - Get database connection
  - `init_db(app_config, db_path)` - Initialize database with tables
  - `hash_password_for_admin()` - Hash password for admin seeding
- **Database Schema** (5 normalized tables):
  1. **users** - Core user identity (id, firstname, lastname, email)
  2. **user_contacts** - Contact info (user_id, phone)
  3. **user_credentials** - Authentication (user_id, password_hash, salt)
  4. **user_roles** - Roles/permissions (user_id, is_admin, role_name)
  5. **user_status** - Account status (user_id, status)
- **Features**:
  - CASCADE DELETE on foreign keys
  - Admin user seeding

### 4. **validators.py** (Input Validation)
- **Purpose**: Validate user input data
- **Key Functions**:
  - `validate_email(email, config)` - Email format validation
  - `validate_phone(phone, config)` - Phone number validation
  - `validate_name(name, config)` - Name format validation
  - `validate_registration_data()` - Complete registration validation
  - `validate_password()` - Password strength validation
- **Validation Rules**:
  - Email: RFC-compliant format
  - Phone: 10 digits with optional country code
  - Name: 2-50 characters, letters/spaces/hyphens only
  - Password: Min 8 chars, uppercase, lowercase, digit, special char

### 5. **auth.py** (Authentication)
- **Purpose**: Password hashing and verification
- **Key Functions**:
  - `hash_password(password, salt)` - PBKDF2-SHA256 hashing
  - `check_password(password, stored_hash, salt)` - Password verification
- **Security**:
  - PBKDF2 with 100,000 iterations
  - 32-byte salt
  - SHA-256 hashing

### 6. **helpers.py** (Helper Functions)
- **Purpose**: Database helper functions
- **Key Functions**:
  - `check_duplicate_user()` - Check for duplicate email/phone
- **Features**:
  - Prevents duplicate registrations
  - Supports exclusion during updates

### 7. **decorators.py** (Flask Decorators)
- **Purpose**: Route protection and authorization
- **Key Decorators**:
  - `@login_required` - Requires user to be logged in
  - `@admin_required` - Requires admin privileges
- **Features**:
  - Session-based authentication
  - Automatic redirection

### 8. **db_operations.py** (Database Operations)
- **Purpose**: Database CRUD operations for users
- **Key Functions**:
  - `get_user_by_id()` - Fetch user by ID
  - `get_all_users()` - List users with filters
  - `update_user_status()` - Change user status
  - `delete_user()` - Delete user record
  - `update_user_info()` - Update user details
  - `update_user_password()` - Change password
  - `verify_user_credentials()` - Login verification
  - `create_user()` - Create new user
- **Features**:
  - Row-factory for dict-like results
  - JOIN queries across normalized tables
  - Search and filter support

## Database Schema (Normalized)

### users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    firstname TEXT NOT NULL,
    lastname TEXT,
    email TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### user_contacts Table
```sql
CREATE TABLE user_contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    phone TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
)
```

### user_credentials Table
```sql
CREATE TABLE user_credentials (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    needs_password_change INTEGER DEFAULT 0,
    last_password_change TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
)
```

### user_roles Table
```sql
CREATE TABLE user_roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    is_admin INTEGER DEFAULT 0,
    role_name TEXT DEFAULT 'user',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
)
```

### user_status Table
```sql
CREATE TABLE user_status (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    status TEXT DEFAULT 'Awaiting Approval',
    status_changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status_changed_by INTEGER,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
)
```

## Security Features

1. **Password Security**:
   - PBKDF2-SHA256 hashing
   - 100,000 iterations
   - 32-byte salt per user
   - Secure password requirements

2. **Input Validation**:
   - Email format validation
   - Phone number validation
   - Name format validation
   - Password strength validation
   - Duplicate checking

3. **Access Control**:
   - Session-based authentication
   - Role-based authorization
   - Admin-only routes
   - Protected admin accounts

4. **Configuration**:
   - Environment variables (.env)
   - Secret key management
   - Configurable security settings

## Quick Start

### 1. Setup Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
# venv\Scripts\activate   # On Windows
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
Edit `.env` file with your settings (or use defaults)

### 4. Run Application
```bash
python3 app.py
```

### 5. Access Application
- Navigate to `http://localhost:5000`
- Default admin: `admin@example.com` / `adminpass`

## Installation Script (One Command)
```bash
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && python3 app.py
```

## Key Features

- **User Registration**: Self-registration with admin approval
- **User Authentication**: Secure login with password hashing
- **User Management**: Admin panel for user approval/deletion/editing
- **Role Management**: Admin and regular user roles
- **Status Management**: Track user status (Pending, Active)
- **Search & Filter**: AJAX-powered user search
- **Password Management**: Password change with strength validation
- **Form Validation**: Client and server-side validation
- **Flash Messages**: Auto-dismiss notifications (5 seconds)
- **Responsive Design**: Mobile-friendly UI

## Benefits of Modular Structure

1. **Separation of Concerns**: Each module has a single responsibility
2. **Maintainability**: Easier to locate and update code
3. **Testability**: Modules can be tested independently
4. **Reusability**: Functions can be imported across modules
5. **Scalability**: Easy to add new features
6. **Readability**: Cleaner, more organized codebase
7. **Collaboration**: Multiple developers can work on different modules

## Module Dependencies

```
app.py
├── config.py
├── database.py
├── validators.py
├── auth.py
├── helpers.py
├── decorators.py
└── db_operations.py
    ├── auth.py
    └── database.py
```

## Next Steps

- Add unit tests for each module
- Implement email notifications
- Add password reset functionality
- Enhance logging
- Add user profile pictures
- Implement audit trails
