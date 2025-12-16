from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import func, extract
from datetime import datetime, date, timedelta
from decimal import Decimal
from .forms import BillForm                  
from .models import Patient, Bill, Medicine, BillItem # CRITICAL: Added BillItem
from . import db
from sqlalchemy.orm.exc import NoResultFound 
from decimal import Decimal
from flask import request, render_template, redirect, url_for, flash
from app import db
from app.models import Bill, BillItem, Medicine

# Define the helper function for reading itemized data from the form
def process_bill_items():
    """
    Reads dynamic medicine quantity inputs from the form and returns the total 
    medicine cost and a list of BillItem objects ready to be saved.
    
    CRITICAL: This function now updates the Medicine stock.
    """
    from .models import Medicine, BillItem 
    
    medicine_total = Decimal('0.00')
    line_items = []
    
    # Iterate through form data looking for fields starting with 'med_qty_'
    for key, value in request.form.items():
        if key.startswith('med_qty_') and value and int(value) > 0:
            try:
                med_id = int(key.split('_')[2])
                quantity = int(value)
                
                medicine = Medicine.query.get(med_id)
                
                if medicine and quantity > 0:
                    # --- STOCK DECREMENT LOGIC ---
                    if medicine.quantity >= quantity:
                        medicine.quantity -= quantity # Decrement stock
                        
                        unit_price = medicine.price
                        subtotal = unit_price * quantity
                        medicine_total += subtotal
                        
                        # Create the BillItem object (ready for session)
                        line_items.append(BillItem(
                            medicine_id=med_id,
                            quantity=quantity,
                            unit_price=unit_price
                        ))
                    else:
                        flash(f'Insufficient stock for {medicine.name}. Available: {medicine.quantity}', 'warning')
                        continue # Skip this item due to low stock
                    # -----------------------------
                    
            except (ValueError, IndexError):
                continue
                
    return medicine_total, line_items

# DEFINE THE BILLING BLUEPRINT
billing_bp = Blueprint('billing', __name__, url_prefix='/billing', template_folder='templates')

# --- DASHBOARD AND LISTS ---

@billing_bp.route('/')
@login_required
def billing_dashboard():
    """Renders the main billing page and calculates KPIs."""
    today = date.today()
    outstanding_bills_query = db.session.query(func.sum(Bill.amount)).filter_by(is_paid=False).scalar()
    outstanding_bills = outstanding_bills_query if outstanding_bills_query is not None else 0.00
    todays_revenue_query = db.session.query(func.sum(Bill.amount)).filter(
        Bill.is_paid == True, extract('year', Bill.created_at) == today.year,
        extract('month', Bill.created_at) == today.month, extract('day', Bill.created_at) == today.day
    ).scalar()
    todays_revenue = todays_revenue_query if todays_revenue_query is not None else 0.00
    total_bills = db.session.query(Bill.id).count()

    context = {
        'title': 'Billing Dashboard',
        'outstanding_bills': outstanding_bills,
        'todays_revenue': todays_revenue,
        'total_bills': total_bills
    }
    return render_template('billing/dashboard.html', **context)

@billing_bp.route('/list')
@login_required
def list_bills():
    """Displays a list of all historical billing records."""
    bills = Bill.query.order_by(Bill.created_at.desc()).all()
    return render_template('billing/list_bills.html', bills=bills, title='Past Billing Records')

# --- CREATE, READ, UPDATE, DELETE ---

# app/billing.py

# Replace new_bill() in app/billing.py with this:

# Replace new_bill() in app/billing.py with this:

@billing_bp.route('/billing/new', methods=['GET', 'POST'])
@login_required
def new_bill():
    form = BillForm()
    
    # ✅ CRITICAL FIX: Populate patient choices
    patients = Patient.query.order_by(Patient.name).all()
    form.patient_id.choices = [(0, '--- Select Patient ---')] + [
        (p.id, f"{p.name} (Phone: {p.phone or 'N/A'})") for p in patients
    ]
    
    # Load medicines for the bill form
    medicines = Medicine.query.order_by(Medicine.name).all()

    if form.validate_on_submit():
        # Validate patient selection
        patient_id = form.patient_id.data
        if patient_id == 0:
            flash('Please select a patient.', 'danger')
            return render_template('billing/bill_form.html', form=form, medicines=medicines, title="Create Bill")
        
        # Gather basic values from the form
        service_amount = Decimal(str(form.service_amount.data or '0'))
        
        # Handle is_paid field
        is_paid = False
        try:
            if form.is_paid.data is not None:
                is_paid = bool(int(form.is_paid.data))
        except Exception:
            is_paid = False

        try:
            # Create bill (no nested transaction - Flask-SQLAlchemy manages it)
            new_bill = Bill(
                patient_id=patient_id,
                service_amount=service_amount,
                medicine_amount=Decimal('0.00'),
                amount=Decimal('0.00'),
                is_paid=is_paid
            )
            db.session.add(new_bill)
            db.session.flush()  # Ensure new_bill.id is available

            medicine_total = Decimal('0.00')

            # Process medicine quantities
            for med in medicines:
                qty_raw = request.form.get(f"med_qty_{med.id}", "0")
                try:
                    qty = int(qty_raw)
                except Exception:
                    qty = 0

                if qty <= 0:
                    continue

                # Stock check
                if med.quantity < qty:
                    db.session.rollback()
                    flash(
                        f"Not enough stock for {med.name}. "
                        f"Available {med.quantity}, requested {qty}",
                        "danger"
                    )
                    return render_template('billing/bill_form.html', form=form, medicines=medicines, title="Create Bill")

                # Calculate prices
                unit_price = Decimal(str(med.price))
                subtotal = unit_price * qty
                medicine_total += subtotal

                # Create BillItem
                item = BillItem(
                    bill_id=new_bill.id,
                    medicine_id=med.id,
                    quantity=qty,
                    unit_price=unit_price
                )
                db.session.add(item)

                # Decrement medicine stock
                med.quantity = med.quantity - qty
                db.session.add(med)

            # Update bill totals
            new_bill.medicine_amount = medicine_total
            new_bill.amount = service_amount + medicine_total
            db.session.add(new_bill)
            
            # Commit the transaction
            db.session.commit()

            flash("Bill created successfully.", "success")
            return redirect(url_for('billing.view_bill', bill_id=new_bill.id))

        except Exception as e:
            db.session.rollback()
            flash(f"Could not create bill: {e}", "danger")
            return render_template('billing/bill_form.html', form=form, medicines=medicines, title="Create Bill")

    # GET or validation failed: render form
    return render_template('billing/bill_form.html', form=form, medicines=medicines, title="Create Bill")

@billing_bp.route('/<int:bill_id>')
@login_required
def view_bill(bill_id):
    """Displays the detailed view of a single bill using stored breakdown."""
    bill = Bill.query.get_or_404(bill_id)
    
    context = {
        'bill': bill, 
        'title': f'Bill #{bill.id} Details',
        'service_charge': bill.service_amount, 
        'medicine_charge': bill.medicine_amount 
    }
    
    return render_template('billing/view_bill.html', **context)


@billing_bp.route('/<int:bill_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_bill(bill_id):
    """Handles editing a bill (amount, status, etc.)."""
    bill = Bill.query.get_or_404(bill_id)
    medicines = Medicine.query.order_by(Medicine.name).all()
    
    form = BillForm(obj=bill)
    form.patient_id.choices = [(p.id, f"{p.name} (ID: {p.id})") 
                               for p in Patient.query.order_by(Patient.name).all()]
    
    if request.method == 'GET':
        form.service_amount.data = bill.service_amount
        
        # NOTE: Loading item quantities back into the form is complex.
        # For now, we rely on the totals being correct and user re-entering items.
        
    if form.validate_on_submit():
        # 1. REVERSE STOCK for previous items (REQUIRED BEFORE DELETING)
        old_items = db.session.query(BillItem).filter_by(bill_id=bill.id).all()
        for item in old_items:
            medicine = Medicine.query.get(item.medicine_id)
            if medicine:
                medicine.quantity += item.quantity # Add stock back
        
        # 2. Delete old line items
        db.session.query(BillItem).filter_by(bill_id=bill.id).delete() 
        db.session.flush()

        # 3. PROCESS NEW LINE ITEMS (Stock is reduced here)
        medicine_total, line_items = process_bill_items()

        service = form.service_amount.data or 0
        total_amount = service + medicine_total
        
        # 4. Update Bill record
        bill.patient_id = form.patient_id.data
        bill.service_amount = service
        bill.medicine_amount = medicine_total 
        bill.amount = total_amount
        bill.is_paid = form.is_paid.data
        
        # 5. Attach new BillItem objects
        for item in line_items:
            item.bill_id = bill.id
            db.session.add(item)
        
        db.session.commit()
        
        flash(f'Bill #{bill.id} updated successfully. Stock re-calculated.', 'success')
        return redirect(url_for('billing.view_bill', bill_id=bill.id))
        
    return render_template('billing/bill_form.html', form=form, title=f'Edit Bill #{bill.id}', medicines=medicines, bill=bill)

@billing_bp.route('/<int:bill_id>/delete', methods=['POST'])
@login_required
def delete_bill(bill_id):
    """Deletes a bill record."""
    bill = Bill.query.get_or_404(bill_id)
    bill_id_num = bill.id 
    
    # REVERSE STOCK on deletion
    old_items = db.session.query(BillItem).filter_by(bill_id=bill.id).all()
    for item in old_items:
        medicine = Medicine.query.get(item.medicine_id)
        if medicine:
            medicine.quantity += item.quantity # Add stock back
    
    db.session.delete(bill)
    db.session.commit()
    flash(f'Bill #{bill_id_num} deleted successfully. Stock reversed.', 'danger')
    return redirect(url_for('billing.list_bills'))
