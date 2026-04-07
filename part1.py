from flask import request, jsonify
from decimal import Decimal, InvalidOperation
from sqlalchemy.exc import IntegrityError

@app.route('/api/products', methods=['POST'])
@login_required  # enforce authentication
def create_product():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    # --- Input Validation ---
    required_fields = ['name', 'sku', 'price', 'warehouse_id']
    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {missing}"}), 400

    # Validate price is a valid decimal
    try:
        price = Decimal(str(data['price']))
        if price < 0:
            raise ValueError()
    except (InvalidOperation, ValueError):
        return jsonify({"error": "Price must be a non-negative number"}), 400

    # Validate initial_quantity (optional, defaults to 0)
    initial_quantity = data.get('initial_quantity', 0)
    if not isinstance(initial_quantity, int) or initial_quantity < 0:
        return jsonify({"error": "initial_quantity must be a non-negative integer"}), 400

    # Validate warehouse belongs to the authenticated company
    warehouse = Warehouse.query.filter_by(
        id=data['warehouse_id'],
        company_id=current_user.company_id
    ).first()
    if not warehouse:
        return jsonify({"error": "Warehouse not found or access denied"}), 404

    # Check SKU uniqueness platform-wide
    if Product.query.filter_by(sku=data['sku']).first():
        return jsonify({"error": f"SKU '{data['sku']}' already exists"}), 409

    # --- Atomic Transaction ---
    try:
        product = Product(
            name=data['name'].strip(),
            sku=data['sku'].strip().upper(),
            price=price,
            warehouse_id=data['warehouse_id']
        )
        db.session.add(product)
        db.session.flush()  # get product.id without committing yet

        inventory = Inventory(
            product_id=product.id,
            warehouse_id=data['warehouse_id'],
            quantity=initial_quantity
        )
        db.session.add(inventory)

        db.session.commit()  # single atomic commit

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Database integrity error — possible duplicate SKU"}), 409
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Product creation failed: {e}")
        return jsonify({"error": "Internal server error"}), 500

    return jsonify({"message": "Product created", "product_id": product.id}), 201