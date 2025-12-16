# app/tasks.py
# Example placeholder for background job logic

from .models import Appointment, Medicine
from datetime import datetime, timedelta
from . import db, mail
from flask_mail import Message
from flask import current_app

def send_appointment_reminders():
    """Queries upcoming appointments and sends email reminders."""
    with current_app.app_context():
        # Logic to find appointments in the next 24 hours
        now = datetime.utcnow()
        upcoming = Appointment.query.filter(
            Appointment.status == 'scheduled',
            Appointment.scheduled_time.between(now, now + timedelta(hours=24))
        ).all()
        
        for appt in upcoming:
            # Example: Build a reminder email and use mail.send(Message(...))
            print(f"Sending reminder for Appointment ID {appt.id} to Patient {appt.patient.name}")

def check_inventory_low_stock():
    """Queries medicine with low stock and notifies the admin."""
    with current_app.app_context():
        low_stock_limit = 5
        low_stock = Medicine.query.filter(Medicine.quantity < low_stock_limit).all()
        
        if low_stock:
            print(f"Inventory Alert! {len(low_stock)} items are below stock threshold.")
            # Example: Send an email alert to the admin staff