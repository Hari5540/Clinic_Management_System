# app/appointments.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from datetime import datetime, date
from .models import Appointment, Patient
from .forms import AppointmentForm # Ensure this is imported
from . import db

appt_bp = Blueprint('appointments', __name__, url_prefix='/appointments', template_folder='templates')


@appt_bp.route('/')
@login_required
def list_appointments():
    """Displays a list of all scheduled, completed, and cancelled appointments."""
    
    # Query all appointments, ordered by scheduled time (upcoming first)
    appointments = Appointment.query.order_by(Appointment.scheduled_time.desc()).all()
    
    # Calculate today's pending count for display
    today = date.today()
    pending_today_count = Appointment.query.filter(
        Appointment.status == 'scheduled',
        Appointment.scheduled_time >= datetime.combine(today, datetime.min.time()),
        Appointment.scheduled_time < datetime.combine(today, datetime.max.time())
    ).count()

    context = {
        'title': 'Appointments Schedule',
        'appointments': appointments,
        'pending_today_count': pending_today_count
    }
    # This route requires the list.html template
    return render_template('appointments/list.html', **context)


# app/appointments.py (The new_appointment function - Replace Existing)

# app/appointments.py (The new_appointment function - Replace Existing)

# Replace new_appointment() in app/appointments.py with this:

@appt_bp.route('/new', methods=['GET','POST'])
@login_required
def new_appointment():
    """Handles creating a new appointment for existing or new patients."""
    form = AppointmentForm()
    
    # 1. Dynamically populate the existing patient dropdown
    patient_choices = [(p.id, f"{p.name} (Phone: {p.phone or 'N/A'})") 
                       for p in Patient.query.order_by(Patient.name).all()]
    form.existing_patient_id.choices = [(0, '--- Select Existing Patient ---')] + patient_choices
    
    if form.validate_on_submit():
        patient_type = form.patient_type.data
        patient_id = form.existing_patient_id.data
        
        # --- CRITICAL VALIDATION LOGIC ---
        final_patient_id = None
        new_name = None
        
        if patient_type == 'existing':
            if patient_id == 0:
                flash('Please select a patient from the dropdown.', 'danger')
                return render_template('appointments/form.html', form=form, title='New Appointment')
            final_patient_id = patient_id
            
        elif patient_type == 'new':
            new_name = form.new_patient_name.data
            if not new_name or not form.new_patient_phone.data:
                flash('New patient must have a Name and Mobile Number.', 'danger')
                return render_template('appointments/form.html', form=form, title='New Appointment')
            
            # Create New Patient record first
            new_patient = Patient(
                name=new_name,
                phone=form.new_patient_phone.data,
                address=form.new_patient_address.data
            )
            db.session.add(new_patient)
            db.session.flush()  # Commit new patient to get ID
            final_patient_id = new_patient.id

        # --- 3. Create Appointment Record ---
        
        # Parse scheduled_date - handle multiple formats
        scheduled_date_raw = form.scheduled_date.data
        
        # Convert to date object if it's a string
        if isinstance(scheduled_date_raw, str):
            # Try DD-MM-YYYY format (from your form: "17-11-2025")
            try:
                scheduled_date = datetime.strptime(scheduled_date_raw, '%d-%m-%Y').date()
            except ValueError:
                # Try YYYY-MM-DD format
                try:
                    scheduled_date = datetime.strptime(scheduled_date_raw, '%Y-%m-%d').date()
                except ValueError:
                    flash('Invalid date format. Expected DD-MM-YYYY or YYYY-MM-DD.', 'danger')
                    return render_template('appointments/form.html', form=form, title='New Appointment')
        else:
            # If already a date object, use directly
            scheduled_date = scheduled_date_raw
        
        # Parse time
        try:
            time_part = datetime.strptime(form.scheduled_time.data, '%H:%M').time()
        except ValueError:
            flash('Scheduled Time must be in HH:MM format (e.g., 14:30).', 'danger')
            return render_template('appointments/form.html', form=form, title='New Appointment')
            
        scheduled_dt = datetime.combine(scheduled_date, time_part)
        
        # Get reason from form
        reason = form.reason.data if hasattr(form, 'reason') else ''
        
        appt = Appointment(
            patient_id=final_patient_id, 
            scheduled_time=scheduled_dt,
            reason=reason,
            status='scheduled'
        )
        db.session.add(appt)
        db.session.commit()
        
        flash(f'Appointment booked for {new_name or "Existing Patient"} on {scheduled_dt.strftime("%Y-%m-%d %H:%M")}.', 'success')
        return redirect(url_for('appointments.list_appointments')) 
        
    return render_template('appointments/form.html', form=form, title='New Appointment')

@appt_bp.route('/<int:appt_id>/status/<new_status>', methods=['POST'])
@login_required
def update_status(appt_id, new_status):
    """Updates the status of an appointment (e.g., completed, cancelled)."""
    valid_statuses = ['scheduled', 'completed', 'cancelled']
    if new_status not in valid_statuses:
        flash('Invalid status provided.', 'danger')
        return redirect(url_for('appointments.list_appointments'))

    appointment = Appointment.query.get_or_404(appt_id)
    appointment.status = new_status
    db.session.commit()

    flash(f'Appointment for {appointment.patient.name} marked as {new_status.capitalize()}.', 'success')
    return redirect(url_for('appointments.list_appointments'))

# app/appointments.py (Add these functions below update_status)

@appt_bp.route('/<int:appt_id>')
@login_required
def view_appointment(appt_id):
    """Displays detailed information for a specific appointment."""
    appointment = Appointment.query.get_or_404(appt_id)
    
    # We fetch the patient object via the relationship
    patient = appointment.patient
    
    context = {
        'title': f'Appointment #{appt_id} Details',
        'appt': appointment,
        'patient': patient
    }
    return render_template('appointments/view.html', **context)


@appt_bp.route('/<int:appt_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_appointment(appt_id):
    """Handles updating an existing appointment record."""
    appointment = Appointment.query.get_or_404(appt_id)
    
    # Use the AppointmentForm, but we need to pre-populate it correctly
    form = AppointmentForm()
    
    # Dynamic Patient Choices (same as new_appointment)
    patient_choices = [(p.id, f"{p.name} (Phone: {p.phone or 'N/A'})") 
                       for p in Patient.query.order_by(Patient.name).all()]
    form.existing_patient_id.choices = [(0, '--- Select Existing Patient ---')] + patient_choices

    if request.method == 'GET':
        # Pre-populate form fields using stored appointment data
        form.existing_patient_id.data = appointment.patient_id
        form.scheduled_date.data = appointment.scheduled_time.date()
        form.scheduled_time.data = appointment.scheduled_time.strftime('%H:%M')
        form.reason.data = appointment.reason
        
        # Determine if the patient attached to this appointment is registered or was a walk-in
        # For simplicity, we assume they are 'existing' for the edit screen.
        form.patient_type.data = 'existing' 
        
    if form.validate_on_submit():
        patient_type = form.patient_type.data
        patient_id = form.existing_patient_id.data
        final_patient_id = patient_id
        
        # NOTE: For simplicity, the edit screen will only allow changing the EXISTING patient's ID, 
        # not creating a *new* patient record here, to avoid complex data merging.
        if patient_type == 'new':
            flash("Cannot create new patient from the Appointment Edit screen. Please use the Patients module.", 'warning')
            return redirect(url_for('appointments.view_appointment', appt_id=appt_id))

        # Update Appointment Record
        try:
            time_part = datetime.strptime(form.scheduled_time.data, '%H:%M').time()
        except ValueError:
            flash('Scheduled Time must be in HH:MM format (e.g., 14:30).', 'danger')
            return render_template('appointments/form.html', form=form, title=f'Edit Appointment #{appt_id}')
            
        scheduled_dt = datetime.combine(form.scheduled_date.data, time_part)
        
        appointment.patient_id = final_patient_id
        appointment.scheduled_time = scheduled_dt
        appointment.reason = form.reason.data
        
        db.session.commit()
        
        flash(f'Appointment #{appt_id} updated successfully.', 'success')
        return redirect(url_for('appointments.view_appointment', appt_id=appt_id))
        
    return render_template('appointments/form.html', form=form, title=f'Edit Appointment #{appt_id}', appt=appointment) # Pass appt for title


@appt_bp.route('/<int:appt_id>/delete', methods=['POST'])
@login_required
def delete_appointment(appt_id):
    """Deletes an appointment record."""
    appointment = Appointment.query.get_or_404(appt_id)
    patient_name = appointment.patient.name
    
    # NOTE: In a real system, you would check if this appointment is linked to a finalized bill.
    db.session.delete(appointment)
    db.session.commit()
    
    flash(f'Appointment for {patient_name} has been deleted.', 'danger')
    return redirect(url_for('appointments.list_appointments'))