# app/inventory.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from .models import Medicine
from .forms import MedicineForm
from . import db

inventory_bp = Blueprint('inventory', __name__, url_prefix='/inventory', template_folder='templates')

@inventory_bp.route('/')
@login_required
def list_inventory():
    """Display a list of all medicines in stock."""
    medicines = Medicine.query.order_by(Medicine.name).all()
    return render_template('inventory/list.html', medicines=medicines, title='Inventory List')

@inventory_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_medicine():
    """Add a new medicine to the inventory."""
    form = MedicineForm()
    
    if form.validate_on_submit():
        # Check for unique SKU before adding
        if Medicine.query.filter_by(sku=form.sku.data).first():
            flash('SKU already exists. Please use a unique SKU.', 'danger')
            return render_template('inventory/form.html', form=form)
            
        medicine = Medicine(
            name=form.name.data,
            sku=form.sku.data,
            quantity=form.quantity.data,
            price=form.price.data,
            expiry_date=form.expiry_date.data
        )
        db.session.add(medicine)
        db.session.commit()
        flash(f'Medicine "{medicine.name}" added successfully.', 'success')
        return redirect(url_for('inventory.list_inventory'))
        
    return render_template('inventory/form.html', form=form, title='Add New Medicine')
# app/inventory.py (Add these routes below the new_medicine function)

@inventory_bp.route('/<int:med_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_medicine(med_id):
    """Handles updating an existing medicine record."""
    medicine = Medicine.query.get_or_404(med_id)
    # Populate the form with the existing medicine object data
    form = MedicineForm(obj=medicine) 

    if form.validate_on_submit():
        # Update the medicine object with new form data
        medicine.name = form.name.data
        medicine.sku = form.sku.data
        medicine.quantity = form.quantity.data
        medicine.price = form.price.data
        medicine.expiry_date = form.expiry_date.data
        
        # NOTE: Ensure SKU uniqueness check is handled if needed
        
        db.session.commit()
        flash(f'Medicine "{medicine.name}" updated successfully.', 'success')
        return redirect(url_for('inventory.list_inventory'))
        
    # GET request: render the form populated with existing data
    return render_template('inventory/form.html', 
                           form=form, 
                           title=f'Edit Medicine: {medicine.name}',
                           medicine=medicine) # Pass medicine object for delete button


@inventory_bp.route('/<int:med_id>/delete', methods=['POST'])
@login_required
def delete_medicine(med_id):
    """Deletes a medicine record."""
    medicine = Medicine.query.get_or_404(med_id)
    med_name = medicine.name
    
    # In a production app, check if this medicine is used in any current prescriptions/bills!
    
    db.session.delete(medicine)
    db.session.commit()
    
    flash(f'Medicine "{med_name}" has been removed from inventory.', 'danger')
    return redirect(url_for('inventory.list_inventory'))