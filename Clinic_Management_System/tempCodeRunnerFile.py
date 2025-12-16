# run.py
from app import create_app, db
from app.models import Staff

app = create_app()

# Ensure a default admin exists (idempotent — safe to keep)
with app.app_context():
    try:
        if Staff.query.count() == 0:
            admin = Staff(name="Admin User", email="admin@clinic.com", role="admin")
            admin.set_password("AdminPass123")   # change this password immediately after first login
            db.session.add(admin)
            db.session.commit()
            print("--- Default Admin Created: admin@clinic.com / AdminPass123 ---")
    except Exception as e:
        # If DB/tables are not ready yet (migrations not run), just print and continue.
        print("Could not create default admin (DB may not be initialized):", e)

if __name__ == "__main__":
    app.run(debug=True)
