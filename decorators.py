"""
Flask Route Decorators

Provides authentication and authorization decorators for route protection.
"""
from functools import wraps
from flask import session, flash, redirect, url_for


def login_required(f):
    """
    Decorator to require user authentication for a route
    
    Usage:
        @app.route('/protected')
        @login_required
        def protected_route():
            return "This requires login"
    
    Args:
        f: Function to decorate
        
    Returns:
        Wrapped function with login check
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.')
            return redirect(url_for('login'))
        
        # Check if password change is required (except for change_password route)
        if session.get('must_change_password') and f.__name__ != 'change_password':
            flash('You must change your password first.')
            return redirect(url_for('change_password'))
        
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """
    Decorator to require admin privileges for a route
    
    Usage:
        @app.route('/admin')
        @admin_required
        def admin_route():
            return "Admin only content"
    
    Args:
        f: Function to decorate
        
    Returns:
        Wrapped function with admin check
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.')
            return redirect(url_for('login'))
        if not session.get('is_admin'):
            flash('Access denied. Admin privileges required.')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function
