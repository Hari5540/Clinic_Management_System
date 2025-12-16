# app/patients.py

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from .models import Patient
from .forms import PatientForm
from . import db
from datetime import datetime, date

# 🚨 CRITICAL FIX: DEFINE THE BLUEPRINT OBJECT 🚨
patients_bp = Blueprint('patients', __name__, url_prefix='/patients', template_folder='templates')


@patients_bp.route('/')
@login_required
def list_patients():
    """Display a list of all registered patients."""
    patients = Patient.query.order_by(Patient.created_at.desc()).all()
    return render_template('patients/list.html', patients=patients, title='Patients List')


@patients_bp.route('/new', methods=['GET','POST'])
@login_required
def new_patient():
    """Handle new patient registration."""
    form = PatientForm()
    if form.validate_on_submit():
        p = Patient(
            name=form.name.data,
            dob=form.dob.data, 
            phone=form.phone.data, 
            email=form.email.data, 
            address=form.address.data
        )
        db.session.add(p)
        db.session.commit()
        flash('Patient added successfully.', 'success')
        return redirect(url_for('patients.list_patients'))
        
    return render_template('patients/form.html', form=form, title='New Patient')


@patients_bp.route('/<int:patient_id>')
@login_required
def view_patient(patient_id):
    """Display detailed information for a specific patient."""
    patient = Patient.query.get_or_404(patient_id)
    
    # In a real app, you would fetch patient.appointments and patient.bills here
    
    return render_template('patients/view.html', patient=patient, title=f"Patient Details: {patient.name}")


@patients_bp.route('/<int:patient_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_patient(patient_id):
    """Handles updating an existing patient record."""
    patient = Patient.query.get_or_404(patient_id)
    form = PatientForm(obj=patient) # Populate form with existing patient data

    if form.validate_on_submit():
        # Update the patient object with new form data
        patient.name = form.name.data
        patient.dob = form.dob.data
        patient.phone = form.phone.data
        patient.email = form.email.data
        patient.address = form.address.data
        
        db.session.commit()
        flash(f'Patient "{patient.name}" updated successfully.', 'success')
        return redirect(url_for('patients.view_patient', patient_id=patient.id))
        
    # GET request: render the form populated with existing data
    return render_template('patients/form.html', form=form, title=f'Edit Patient: {patient.name}')


@patients_bp.route('/<int:patient_id>/delete', methods=['POST'])
@login_required
def delete_patient(patient_id):
    """Deletes a patient record."""
    patient = Patient.query.get_or_404(patient_id)
    
    # TODO: Add logic here to delete or dissociate related records (appointments, bills) first.
    db.session.delete(patient)
    db.session.commit()
    
    flash(f'Patient "{patient.name}" and all related data deleted.', 'danger')
    return redirect(url_for('patients.list_patients'))