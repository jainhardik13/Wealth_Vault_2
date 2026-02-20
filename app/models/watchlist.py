from datetime import datetime
from app.models.user import db


class Watchlist(db.Model):
    """
    Watchlist - stocks user wants to monitor
    """
    __tablename__ = 'watchlist'

    # Primary Key
    id = db.Column(db.Integer, primary_key=True)

    # Foreign Key
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)

    # Stock Information
    symbol = db.Column(db.String(50), nullable=False)

    # Timestamp
    added_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Unique constraint: user cannot add same symbol twice
    __table_args__ = (
        db.UniqueConstraint('user_id', 'symbol', name='uq_user_symbol'),
    )

    def __repr__(self):
        return f'<Watchlist user_id={self.user_id} symbol={self.symbol}>'

    def to_dict(self, current_price=None, change_percent=None):
        """Convert watchlist item to dictionary"""
        data = {
            'id': self.id,
            'symbol': self.symbol,
            'added_at': self.added_at.isoformat()
        }

        # Add market data if provided
        if current_price:
            data['current_price'] = current_price
        if change_percent is not None:
            data['change_percent'] = change_percent

        return data