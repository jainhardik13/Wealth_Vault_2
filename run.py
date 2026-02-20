"""
Development Runner
Run this file to start the development server
"""

import os
from dotenv import load_dotenv
from app import create_app

# Load environment variables from .env file
load_dotenv()

# Create app instance
app = create_app('development')

if __name__ == '__main__':
    print("🚀 Starting Portfolio Tracker in DEVELOPMENT mode...")
    print(f"📊 Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"🔑 Secret Key Set: {'Yes' if app.config['SECRET_KEY'] else 'No'}")
    print(f"🔗 Zerodha API Key Set: {'Yes' if app.config['ZERODHA_API_KEY'] else 'No'}")
    print(f"🤖 Gemini API Key Set: {'Yes' if app.config['GEMINI_API_KEY'] else 'No'}")
    print("\n" + "=" * 50)
    print("Server will start at: http://127.0.0.1:5000")
    print("=" * 50 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)