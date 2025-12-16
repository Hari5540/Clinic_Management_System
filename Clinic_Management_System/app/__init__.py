# app/__init__.py
from flask import Flask, render_template, url_for, redirect
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, current_user
from flask_mail import Mail
from apscheduler.schedulers.background import BackgroundScheduler
import atexit

# Initialize extensions outside the factory
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
mail = Mail()
scheduler = BackgroundScheduler()

def create_app(test_config=None):
    # Setup App
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object('config.Config')

    # Initialize extensions with the app
    db.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'
    
    # Scheduler Setup (Start)
    def dummy_job():
        # This function runs every 60 minutes in the background
        pass
    
    if not scheduler.running:
        scheduler.add_job(dummy_job, 'interval', minutes=60, id='heartbeat', replace_existing=True)
        scheduler.start()
        # Shut down the scheduler when exiting the app
        atexit.register(lambda: scheduler.shutdown())

    # Blueprint Registration
    from .auth import auth_bp
    from .patients import patients_bp
    from .appointments import appt_bp
    from .inventory import inventory_bp
    from .billing import billing_bp # Placeholder for later

    app.register_blueprint(auth_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(appt_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(billing_bp) # Uncomment when implemented
    
    # Main/Index Route
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return render_template('index.html')
        # Redirect unauthenticated users to login page
        return redirect(url_for('auth.login')) 
        
    return app

# User loader for Flask-Login (requires models to be imported)
from .models import Staff
@login_manager.user_loader
def load_user(user_id):
    return Staff.query.get(int(user_id))