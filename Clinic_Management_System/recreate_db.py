# recreate_db.py - IMPROVED VERSION with verification
import os
import sqlite3
from app import create_app, db

app = create_app()

with app.app_context():
    print("Dropping all existing tables...")
    db.drop_all()
    
    print("Creating all tables...")
    db.create_all()
    
    # Verify creation
    db_uri = app.config.get('SQLALCHEMY_DATABASE_URI')
    if 'sqlite:///' in db_uri:
        db_path = db_uri.replace('sqlite:///', '')
        
        if os.path.exists(db_path):
            file_size = os.path.getsize(db_path)
            print(f"\n✅ SUCCESS!")
            print(f"Database file created at: {db_path}")
            print(f"File size: {file_size} bytes")
            
            # Show appointments table structure
            print("\n📋 Appointments table structure:")
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(appointments)")
            columns = cursor.fetchall()
            for col in columns:
                print(f"   - {col[1]} ({col[2]})")
            conn.close()
        else:
            print(f"\n❌ ERROR: Database file not created!")
            print(f"Expected location: {db_path}")
            print(f"Check if the parent directory exists and has write permissions.")
    else:
        print(f"\n✅ Database created (non-SQLite)")