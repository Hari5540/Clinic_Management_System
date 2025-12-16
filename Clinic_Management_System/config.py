# Clinic_Management_System/config.py - PRODUCTION READY VERSION
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env if present (only for local development)
load_dotenv()

# --- Configuration for Local Development (SQLite) ---
# Get the base directory of the project
BASE_DIR = Path(__file__).resolve().parent

# Use instance folder for database (permanent location for local SQLite)
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)  # Create instance folder if it doesn't exist

DB_PATH = INSTANCE_DIR / "clinic.db"
DB_PATH_STR = str(DB_PATH).replace('\\', '/')

class Config:
    # Use environment variable for Secret Key (Crucial for Security)
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-must-be-long-change-in-production")
    
    # --- PRODUCTION / DEVELOPMENT DATABASE SWITCH ---
    # 1. Check for the DATABASE_URL environment variable (used by most production hosts like Render/Heroku)
    # 2. Fall back to local SQLite path if DATABASE_URL is not set (i.e., local development)
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or \
                              f"sqlite:///{DB_PATH_STR}"
                              
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Email configuration
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.googlemail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "true").lower() in ("true", "1", "t")
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    
    # Scheduler settings
    SCHEDULER_API_ENABLED = True