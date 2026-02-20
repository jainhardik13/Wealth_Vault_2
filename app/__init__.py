import os
from flask import Flask, redirect, url_for, render_template
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

# Import extensions
from app.models import db, User
from app.config import config

# Initialize extensions (will be bound to app later)
bcrypt = Bcrypt()
login_manager = LoginManager()


def create_app(config_name=None):
    """
    Application Factory Pattern
    Creates and configures the Flask application
    """

    # Create Flask app
    app = Flask(__name__, instance_relative_config=True)

    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app.config.from_object(config[config_name])

    # Ensure instance folder exists (for SQLite database)
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # Initialize extensions with app
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)

    # Configure Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login"""
        return User.query.get(int(user_id))

    # Create database tables
    with app.app_context():
        # This automatically creates all tables defined in models
        db.create_all()
        print("✅ Database tables created successfully!")

    # Register blueprints (routes)
    from app.routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    # Portfolio and Zerodha blueprints will be added later
    # from app.routes.portfolio import portfolio_bp
    # from app.routes.zerodha import zerodha_bp
    # app.register_blueprint(portfolio_bp)
    # app.register_blueprint(zerodha_bp)

    # Home route
    @app.route('/')
    def index():
        from flask_login import current_user
        if current_user.is_authenticated:
            # Redirect to dashboard if logged in (we'll create this next)
            return redirect(url_for('auth.login'))  # Temporarily redirect to login
        return render_template('landing.html') if os.path.exists(
            os.path.join(app.template_folder, 'landing.html')) else redirect(url_for('auth.login'))

    # Health check for Render
    @app.route('/health')
    def health():
        return {'status': 'healthy'}, 200

    return app