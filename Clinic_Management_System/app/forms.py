# app/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, SelectField, IntegerField, DateField, DateTimeLocalField, DecimalField
from wtforms.validators import DataRequired, Email, Length, Optional, NumberRange, Regexp

# --- Auth Forms ---

class LoginForm(FlaskForm):
    """Staff Login Form"""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Sign In')

# --- Patient Forms ---

class PatientForm(FlaskForm):
    """Patient Registration/Update Form"""
    name = StringField('Full Name', validators=[DataRequired(), Length(max=150)])
    dob = DateField('Date of Birth', format='%Y-%m-%d', validators=[Optional()])
    phone = StringField('Phone Number', validators=[Optional(), Length(max=30)])
    email = StringField('Email', validators=[Optional(), Email(), Length(max=120)])
    address = TextAreaField('Address', validators=[Optional()])
    submit = SubmitField('Save Patient')


# app/forms.py (The AppointmentForm Class - Replace Existing)

# Replace AppointmentForm in app/forms.py with this:

class AppointmentForm(FlaskForm):
    """Appointment Booking Form with integrated New Patient fields."""
    
    # Choice field to determine which section to show/validate
    patient_type = SelectField(
        'Select Patient Type',
        choices=[('existing', 'Existing Patient'), ('new', 'New Patient / Walk-in')],
        default='existing',
        validators=[DataRequired()]
    )
    
    # Existing Patient Selection
    existing_patient_id = SelectField('Existing Patient', coerce=int, validators=[Optional()]) 
    
    # Fields for New Patient / Walk-ins
    new_patient_name = StringField('Patient Name', validators=[Optional(), Length(max=150)])
    new_patient_dob = DateField('Date of Birth (YYYY-MM-DD)', format='%Y-%m-%d', validators=[Optional()])  # ← NEW FIELD
    new_patient_phone = StringField('Mobile Number', validators=[Optional(), Length(max=30)])
    new_patient_address = StringField('City/Location', validators=[Optional(), Length(max=100)])

    # Scheduled Date and Time
    scheduled_date = DateField('Scheduled Date (YYYY-MM-DD)', format='%Y-%m-%d', validators=[DataRequired()])
    scheduled_time = StringField('Scheduled Time (HH:MM)', validators=[DataRequired(), Length(min=5, max=5)])
    
    reason = TextAreaField('Reason for Visit', validators=[DataRequired(), Length(max=255)])
    submit = SubmitField('Book Appointment')

# --- Inventory Forms ---

class MedicineForm(FlaskForm):
    """Medicine Inventory Form"""
    name = StringField('Medicine Name', validators=[DataRequired(), Length(max=150)])
    sku = StringField('SKU / Code', validators=[DataRequired(), Length(max=80), Regexp('^[A-Z0-9]+$', message="SKU must be uppercase letters and numbers.")])
    quantity = IntegerField('Current Stock Quantity', validators=[DataRequired(), NumberRange(min=0)])
    price = DecimalField('Unit Price (₹)', places=2, validators=[DataRequired(), NumberRange(min=0.01)])
    expiry_date = DateField('Expiry Date', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField('Save Medicine')

# --- Billing Forms (Restored and Fixed) ---

class BillForm(FlaskForm):
    """Form for creating a new bill/invoice."""
    patient_id = SelectField('Patient', coerce=int, validators=[DataRequired()])
    appointment_id = StringField('Appointment ID (Optional)', validators=[Optional()])
    service_amount = DecimalField('Service/Consultation Charge (₹)', places=2, validators=[DataRequired(), NumberRange(min=0)])
    # medicine_amount field is correctly OMITTED here, as its value comes from JavaScript/request.form
    is_paid = SelectField('Payment Status', choices=[(0, 'Unpaid'), (1, 'Paid')], coerce=int)
    submit = SubmitField('Finalize Bill')