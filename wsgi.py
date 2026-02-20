"""
Production WSGI Runner
Used by Gunicorn in production (Render)
"""

import os
from dotenv import load_dotenv
from app import create_app

# Load environment variables
load_dotenv()

# Create app instance for production
app = create_app('production')

if __name__ == '__main__':
    # This won't be used in production (Gunicorn will import 'app')
    # But useful for testing production config locally
    app.run()