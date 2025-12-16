# show_tables.py
from app import create_app
from app import db
from app.models import Patient, Bill
app = create_app()
with app.app_context():
    print("Patient.__tablename__ =", Patient.__tablename__)
    print("Bill.__tablename__    =", Bill.__tablename__)
