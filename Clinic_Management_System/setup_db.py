# setup_db.py
from app import create_app, db
from app.models import Staff, Patient, Appointment, Medicine, Bill, Attendance

print("Creating application context...")
app = create_app()

with app.app_context():
    # Print what Flask-SQLAlchemy is ACTUALLY using
    print(f"🔍 Flask-SQLAlchemy URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
    
    print("Dropping all tables (if they exist)...")
    db.drop_all()
    
    print("Creating all tables...")
    db.create_all()
    
    print("Creating default admin user...")
    admin = Staff(name="Admin User", email="admin@clinic.com", role="admin")
    admin.set_password("AdminPass123")
    db.session.add(admin)
    db.session.commit()
    
    print("\n✅ SUCCESS! Database created successfully!")
    print("=" * 50)
    print("Database file: clinic_data.db")
    print("Default Admin Credentials:")
    print("  Email: admin@clinic.com")
    print("  Password: AdminPass123")
    print("=" * 50)