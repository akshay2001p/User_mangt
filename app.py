import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify

from config import config
from database import init_db
from validators import validate_registration_data, validate_password
from auth import hash_password, check_password
from helpers import check_duplicate_user
from decorators import login_required, admin_required
from db_operations import (
    get_user_by_id, get_all_users, update_user_status,
    delete_user, update_user_info, update_user_password,
    verify_user_credentials, create_user, get_user_salt, set_needs_password_change
)

# Initialize Flask app
app = Flask(__name__)

# Load configuration
env = os.getenv('FLASK_ENV', 'development')
app.config.from_object(config[env])

# Constants
DB_PATH = app.config['DB_PATH']

# Initialize database on startup
init_db(app.config, DB_PATH)

# Routes

@app.route('/')
def index():
    """Index route - redirect to home or login"""
    return redirect(url_for('home' if 'user_id' in session else 'login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        # Extract and sanitize form data
        form_data = {
            'firstname': request.form['firstname'].strip(),
            'lastname': request.form.get('lastname', '').strip(),
            'email': request.form['email'].strip().lower(),
            'phone': request.form['phone'].strip() or None
        }

        # Validate registration data
        is_valid, error_message = validate_registration_data(
            form_data['firstname'], form_data['lastname'],
            form_data['email'], form_data['phone'], app.config
        )
        if not is_valid:
            flash(error_message)
            return render_template('register.html', **form_data)

        # Check for duplicate users
        is_duplicate, duplicate_error = check_duplicate_user(
            DB_PATH, form_data['email'], form_data['phone']
        )
        if is_duplicate:
            flash(duplicate_error)
            return render_template('register.html', **form_data)

        # Create user with placeholder password
        salt = os.urandom(app.config.get('SALT_LENGTH', 32)).hex()
        placeholder_hash = hash_password('', salt)
        
        create_user(
            form_data['firstname'], form_data['lastname'],
            form_data['email'], form_data['phone'],
            placeholder_hash, salt, DB_PATH
        )
        
        flash('Registration successful! Your account is awaiting admin approval.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        user = verify_user_credentials(email, password, check_password, DB_PATH)

        if user and user['status_name'] == 'Active':
            session['user_id'] = user['user_id']
            session['is_admin'] = bool(user['is_admin'])
            session['email'] = email
            
            # Check if user needs to change password (first login with temp password)
            if user['needs_password_change']:
                session['must_change_password'] = True
                flash('You must change your temporary password before continuing.')
                return redirect(url_for('change_password'))
            
            flash('Login successful!')
            return redirect(url_for('home'))
        
        flash('Invalid credentials or account not active. Contact admin if needed.')
    
    return render_template('login.html')


@app.route('/home')
@login_required
def home():
    """User dashboard"""
    # Redirect to change password if required
    if session.get('must_change_password'):
        flash('You must change your password first.')
        return redirect(url_for('change_password'))
    
    user = get_user_by_id(session['user_id'], DB_PATH)
    return render_template('home.html', user=user)


@app.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change user password"""
    must_change = session.get('must_change_password', False)
    
    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']

        # Validate password
        is_valid, error_message = validate_password(new_password, app.config)
        if not is_valid:
            flash(error_message)
            return render_template('change_password.html', must_change=must_change)
        
        # Check passwords match
        if new_password != confirm_password:
            flash('Passwords do not match.')
            return render_template('change_password.html', must_change=must_change)

        # Update password (this clears needs_password_change flag)
        salt = get_user_salt(session['user_id'], DB_PATH)
        new_hash = hash_password(new_password, salt)
        update_user_password(session['user_id'], new_hash, salt, DB_PATH)
        
        # Clear the forced password change flag from session
        session.pop('must_change_password', None)
        
        flash('Password changed successfully!')
        return redirect(url_for('home'))
    
    return render_template('change_password.html', must_change=must_change)


# Admin Routes

@app.route('/users')
@admin_required
def users():
    """Admin user management page"""
    return render_template('users.html')


@app.route('/api/users')
@admin_required
def api_users():
    """AJAX endpoint for user list"""
    keyword = request.args.get('keyword', '').strip() or None
    status_filter = request.args.get('status', 'all')
    status_filter = None if status_filter == 'all' else status_filter

    users_list = get_all_users(DB_PATH, status_filter, keyword)
    return jsonify([dict(user) for user in users_list])

@app.route('/approve/<int:user_id>')
@admin_required
def approve(user_id):
    """Approve pending user"""
    user = get_user_by_id(user_id, DB_PATH)
    
    if not user:
        flash('User not found.')
        return redirect(url_for('users'))
    
    if user['status_name'] == 'Active':
        flash('User is already active.')
        return redirect(url_for('users'))
    
    if user['is_protected']:
        flash('Cannot approve protected user.')
        return redirect(url_for('users'))

    # Set temporary password and activate
    salt = get_user_salt(user_id, DB_PATH)
    temp_password = f"{user['firstname']}#2021"
    temp_hash = hash_password(temp_password, salt)
    
    update_user_password(user_id, temp_hash, salt, DB_PATH)
    set_needs_password_change(user_id, True, DB_PATH)  # Require password change on first login
    update_user_status(user_id, 'Active', DB_PATH)
    
    flash(f'User approved! Temporary password: {temp_password}')
    return redirect(url_for('users'))


@app.route('/delete/<int:user_id>', methods=['POST'])
@admin_required
def delete_user_route(user_id):
    """Delete user"""
    user = get_user_by_id(user_id, DB_PATH)
    
    if user and user['is_protected']:
        flash('Cannot delete protected user.')
        return redirect(url_for('users'))

    delete_user(user_id, DB_PATH)
    flash('User deleted successfully.')
    return redirect(url_for('users'))

@app.route('/edit/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def edit(user_id):
    """Edit user information"""
    if request.method == 'POST':
        # Extract form data
        form_data = {
            'user_id': user_id,
            'firstname': request.form['firstname'].strip(),
            'lastname': request.form.get('lastname', '').strip(),
            'email': request.form['email'].strip().lower(),
            'phone': request.form['phone'].strip() or None,
            'role': request.form.get('role', 'user')
        }

        # Validate data
        is_valid, error_message = validate_registration_data(
            form_data['firstname'], form_data['lastname'],
            form_data['email'], form_data['phone'], app.config
        )
        if not is_valid:
            flash(error_message)
            return render_template('edit.html', user=form_data)

        # Check for duplicates (excluding current user)
        is_duplicate, duplicate_error = check_duplicate_user(
            DB_PATH, form_data['email'], form_data['phone'],
            exclude_user_id=user_id
        )
        if is_duplicate:
            flash(duplicate_error)
            return render_template('edit.html', user=form_data)

        # Update user
        update_user_info(
            user_id, form_data['firstname'], form_data['lastname'],
            form_data['email'], form_data['phone'],
            form_data['role'], DB_PATH
        )
        flash('User details updated successfully.')
        return redirect(url_for('users'))

    user = get_user_by_id(user_id, DB_PATH)
    if not user:
        flash('User not found.')
        return redirect(url_for('users'))
    
    return render_template('edit.html', user=user)


@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('Logged out successfully.')
    return redirect(url_for('login'))


# Application Entry Point
if __name__ == '__main__':
    # Development server
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=port)