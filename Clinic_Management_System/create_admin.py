# create_admin.py
from app import create_app, db
from app.models import Staff
app = create_app()
with app.app_context():
    if Staff.query.filter_by(email='admin@clinic.com').first() is None:
        admin = Staff(name="Admin User", email="admin@clinic.com", role="admin")
        admin.set_password("AdminPass123")
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: admin@clinic.com / AdminPass123")
    else:
        print("Admin already exists.")
