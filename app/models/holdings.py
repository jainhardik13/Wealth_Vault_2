from datetime import datetime
from app.models.user import db


class ManualHolding(db.Model):
    """
    Manual Holdings - stocks added manually by user
    Used for non-Zerodha users or additional holdings
    """
    __tablename__ = 'manual_holdings'

    # Primary Key
    id = db.Column(db.Integer, primary_key=True)

    # Foreign Key
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)

    # Stock Information
    symbol = db.Column(db.String(50), nullable=False)  # e.g., 'RELIANCE', 'TCS'
    quantity = db.Column(db.Numeric(15, 4), nullable=False)  # Number of shares
    buy_price = db.Column(db.Numeric(15, 2), nullable=False)  # Price per share
    buy_date = db.Column(db.Date, nullable=False)  # Purchase date for XIRR calculation

    # Optional
    notes = db.Column(db.Text)  # User notes about the holding

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<ManualHolding {self.symbol} qty={self.quantity}>'

    def get_invested_amount(self):
        """Calculate total invested amount for this holding"""
        return float(self.quantity) * float(self.buy_price)

    def calculate_current_value(self, current_price):
        """Calculate current value given current market price"""
        return float(self.quantity) * current_price

    def calculate_pnl(self, current_price):
        """Calculate profit/loss for this holding"""
        invested = self.get_invested_amount()
        current = self.calculate_current_value(current_price)
        return {
            'invested': invested,
            'current': current,
            'pnl': current - invested,
            'pnl_percent': ((current - invested) / invested * 100) if invested > 0 else 0
        }

    def to_dict(self, current_price=None):
        """Convert holding to dictionary"""
        data = {
            'id': self.id,
            'symbol': self.symbol,
            'quantity': float(self.quantity),
            'buy_price': float(self.buy_price),
            'buy_date': self.buy_date.isoformat(),
            'invested_amount': self.get_invested_amount(),
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }

        # Add current market data if price provided
        if current_price:
            pnl_data = self.calculate_pnl(current_price)
            data.update({
                'current_price': current_price,
                'current_value': pnl_data['current'],
                'pnl': pnl_data['pnl'],
                'pnl_percent': pnl_data['pnl_percent']
            })

        return data