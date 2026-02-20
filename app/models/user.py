from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

# Initialize SQLAlchemy (will be bound to app later)
db = SQLAlchemy()


class User(UserMixin, db.Model):
    """
    User model - supports both manual login and Zerodha OAuth

    UserMixin provides:
    - is_authenticated, is_active, is_anonymous properties
    - get_id() method for Flask-Login
    """
    __tablename__ = 'users'

    # Primary Key
    id = db.Column(db.Integer, primary_key=True)

    # Authentication
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    hashed_password = db.Column(db.String(255), nullable=False)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime)

    # Status
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    # Zerodha Integration (nullable - only if user connects)
    zerodha_user_id = db.Column(db.String(100), index=True)
    zerodha_access_token = db.Column(db.Text)
    zerodha_token_created_at = db.Column(db.DateTime)

    # Relationships
    manual_holdings = db.relationship('ManualHolding', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    watchlist = db.relationship('Watchlist', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.email}>'

    def has_zerodha_connected(self):
        """Check if user has connected Zerodha account"""
        return self.zerodha_access_token is not None

    def is_zerodha_token_valid(self):
        """
        Check if Zerodha token is still valid
        Zerodha tokens expire at end of day (around 3:30 AM IST)
        """
        if not self.zerodha_token_created_at:
            return False

        # Simple check: token created today
        from datetime import date
        return self.zerodha_token_created_at.date() == date.today()

    def to_dict(self):
        """Convert user to dictionary (excluding sensitive data)"""
        return {
            'id': self.id,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'has_zerodha': self.has_zerodha_connected(),
            'zerodha_token_valid': self.is_zerodha_token_valid() if self.has_zerodha_connected() else False
        }