# check_bills.py
from app import create_app
from app.models import Bill

app = create_app()
with app.app_context():
    b = Bill.query.order_by(Bill.id.desc()).first()
    if not b:
        print("No bills found")
    else:
        print("Bill", b.id, "medicine_amount:", b.medicine_amount, "items:", len(b.items))
        for it in b.items:
            med_name = it.medicine.name if getattr(it, "medicine", None) else f"(medicine id {it.medicine_id})"
            print("ITEM:", it.id, "medicine:", med_name, "qty:", it.quantity, "unit:", it.unit_price)
