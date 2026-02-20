"""
Authentication Routes
Handles login, registration, logout endpoints
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user, logout_user
from app.services.auth_service import AuthService

# Create blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""

    # If user already logged in, redirect to a temporary success page
    if current_user.is_authenticated:
        return redirect(url_for('auth.profile'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validate passwords match
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')

        # Register user
        success, message, user = AuthService.register_user(email, password)

        if success:
            flash(message, 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(message, 'error')
            return render_template('register.html')

    # GET request - show registration form
    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""

    # If user already logged in, redirect to profile
    if current_user.is_authenticated:
        return redirect(url_for('auth.profile'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False) == 'on'

        # Login user
        success, message, user = AuthService.login_user_account(email, password, remember)

        if success:
            flash(message, 'success')
            # Redirect to profile page (temporary until we build dashboard)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('auth.profile'))
        else:
            flash(message, 'error')
            return render_template('login.html')

    # GET request - show login form
    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Logout current user"""
    success, message = AuthService.logout_user_account()
    flash(message, 'success' if success else 'error')
    return redirect(url_for('auth.login'))


# API Endpoints (for AJAX/fetch requests)

@auth_bp.route('/api/register', methods=['POST'])
def api_register():
    """API endpoint for registration (JSON)"""
    data = request.get_json()

    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400

    email = data.get('email', '').strip()
    password = data.get('password', '')

    success, message, user = AuthService.register_user(email, password)

    if success:
        return jsonify({
            'success': True,
            'message': message,
            'user': user.to_dict()
        }), 201
    else:
        return jsonify({
            'success': False,
            'message': message
        }), 400


@auth_bp.route('/api/login', methods=['POST'])
def api_login():
    """API endpoint for login (JSON)"""
    data = request.get_json()

    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400

    email = data.get('email', '').strip()
    password = data.get('password', '')
    remember = data.get('remember', False)

    success, message, user = AuthService.login_user_account(email, password, remember)

    if success:
        return jsonify({
            'success': True,
            'message': message,
            'user': user.to_dict()
        }), 200
    else:
        return jsonify({
            'success': False,
            'message': message
        }), 401


@auth_bp.route('/api/logout', methods=['POST'])
@login_required
def api_logout():
    """API endpoint for logout (JSON)"""
    success, message = AuthService.logout_user_account()
    return jsonify({
        'success': success,
        'message': message
    }), 200


@auth_bp.route('/api/me')
@login_required
def api_current_user():
    """Get current logged-in user info"""
    return jsonify({
        'success': True,
        'user': current_user.to_dict()
    }), 200


@auth_bp.route('/profile')
@login_required
def profile():
    """Temporary profile page - shows login was successful"""
    return render_template('profile.html')