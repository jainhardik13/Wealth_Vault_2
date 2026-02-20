"""
Authentication Service
Handles user registration, login, and password management
"""

from datetime import datetime
from flask_login import login_user, logout_user
from app.models import db, User
from app import bcrypt


class AuthService:
    """Service class for authentication operations"""

    @staticmethod
    def register_user(email, password):
        """
        Register a new user

        Args:
            email: User's email address
            password: Plain text password (will be hashed)

        Returns:
            tuple: (success: bool, message: str, user: User or None)
        """
        # Validate email
        email = email.lower().strip()
        if not email or '@' not in email:
            return False, "Invalid email address", None

        # Validate password
        if not password or len(password) < 6:
            return False, "Password must be at least 6 characters", None

        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return False, "Email already registered", None

        try:
            # Hash password
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

            # Create new user
            new_user = User(
                email=email,
                hashed_password=hashed_password,
                created_at=datetime.utcnow(),
                is_active=True
            )

            # Save to database
            db.session.add(new_user)
            db.session.commit()

            return True, "Registration successful", new_user

        except Exception as e:
            db.session.rollback()
            print(f"Registration error: {e}")
            return False, "Registration failed. Please try again.", None

    @staticmethod
    def login_user_account(email, password, remember=False):
        """
        Authenticate and login user

        Args:
            email: User's email
            password: Plain text password
            remember: Keep user logged in (session persistence)

        Returns:
            tuple: (success: bool, message: str, user: User or None)
        """
        # Normalize email
        email = email.lower().strip()

        # Find user
        user = User.query.filter_by(email=email).first()

        if not user:
            return False, "Invalid email or password", None

        # Check if user is active
        if not user.is_active:
            return False, "Account is disabled", None

        # Verify password
        if not bcrypt.check_password_hash(user.hashed_password, password):
            return False, "Invalid email or password", None

        try:
            # Update last login
            user.last_login = datetime.utcnow()
            db.session.commit()

            # Login user (Flask-Login)
            login_user(user, remember=remember)

            return True, "Login successful", user

        except Exception as e:
            db.session.rollback()
            print(f"Login error: {e}")
            return False, "Login failed. Please try again.", None

    @staticmethod
    def logout_user_account():
        """
        Logout current user

        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            logout_user()
            return True, "Logged out successfully"
        except Exception as e:
            print(f"Logout error: {e}")
            return False, "Logout failed"

    @staticmethod
    def change_password(user, old_password, new_password):
        """
        Change user password

        Args:
            user: User object
            old_password: Current password
            new_password: New password

        Returns:
            tuple: (success: bool, message: str)
        """
        # Verify old password
        if not bcrypt.check_password_hash(user.hashed_password, old_password):
            return False, "Current password is incorrect"

        # Validate new password
        if len(new_password) < 6:
            return False, "New password must be at least 6 characters"

        try:
            # Hash and update password
            user.hashed_password = bcrypt.generate_password_hash(new_password).decode('utf-8')
            db.session.commit()

            return True, "Password changed successfully"

        except Exception as e:
            db.session.rollback()
            print(f"Password change error: {e}")
            return False, "Failed to change password"

    @staticmethod
    def get_user_by_id(user_id):
        """Get user by ID"""
        return User.query.get(user_id)

    @staticmethod
    def get_user_by_email(email):
        """Get user by email"""
        return User.query.filter_by(email=email.lower().strip()).first()