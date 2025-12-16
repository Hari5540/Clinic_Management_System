# app/models.py - COMPLETE CORRECTED VERSION
from app import db
from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class Patient(db.Model):
    __tablename__ = 'patients'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    dob = db.Column(db.Date)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    appointments = db.relationship('Appointment', back_populates='patient', cascade='all, delete-orphan')
    bills = db.relationship('Bill', back_populates='patient', cascade='all, delete-orphan')


class Appointment(db.Model):
    __tablename__ = 'appointments'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    scheduled_time = db.Column(db.DateTime, nullable=False)  # ← ONLY ONE FIELD for date+time
    reason = db.Column(db.String(200))
    status = db.Column(db.String(20), default='scheduled')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', back_populates='appointments')


class Medicine(db.Model):
    __tablename__ = 'medicine'  # ← ADDED: explicit table name
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    sku = db.Column(db.String(80), unique=True, nullable=False)
    quantity = db.Column(db.Integer, default=0)
    price = db.Column(db.Numeric(10,2))
    expiry_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Bill(db.Model):
    __tablename__ = 'bills'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    service_amount = db.Column(db.Numeric(10,2), nullable=True, default=0.00)
    medicine_amount = db.Column(db.Numeric(10,2), nullable=True, default=0.00)
    amount = db.Column(db.Numeric(10,2), nullable=False, default=0.00)
    is_paid = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships (FIXED: removed duplicates)
    patient = db.relationship('Patient', back_populates='bills')
    items = db.relationship('BillItem', back_populates='bill', cascade='all, delete-orphan')


class BillItem(db.Model):
    __tablename__ = 'bill_items'
    id = db.Column(db.Integer, primary_key=True)
    bill_id = db.Column(db.Integer, db.ForeignKey('bills.id'), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=False)  # ← FIXED: 'medicine' not 'medicines'
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10,2), nullable=False)
    
    # Relationships
    bill = db.relationship('Bill', back_populates='items')
    medicine = db.relationship('Medicine')

    
class Staff(UserMixin, db.Model):
    __tablename__ = 'staff'  # ← ADDED: explicit table name
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(80), default='nurse')  # admin, doctor, nurse, cashier
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Attendance(db.Model):
    __tablename__ = 'attendance'  # ← ADDED: explicit table name
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    check_in = db.Column(db.DateTime)
    check_out = db.Column(db.DateTime)
    date = db.Column(db.Date, default=date.today)
    
    # Relationship
    staff = db.relationship('Staff', backref='attendance_records')