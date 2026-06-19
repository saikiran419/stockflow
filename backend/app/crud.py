from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Customer, Order, OrderItem, Product
from app.schemas import CustomerCreate, OrderCreate, ProductCreate, ProductUpdate


def _handle_integrity_error(error: IntegrityError) -> None:
    message = str(error.orig).lower()
    if "sku" in message:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Product SKU must be unique") from error
    if "email" in message:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Customer email must be unique") from error
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Database constraint violation") from error


def create_product(db: Session, payload: ProductCreate) -> Product:
    product = Product(**payload.model_dump())
    db.add(product)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        _handle_integrity_error(error)
    db.refresh(product)
    return product


def list_products(db: Session) -> list[Product]:
    return db.query(Product).order_by(Product.id.desc()).all()


def get_product(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


def update_product(db: Session, product_id: int, payload: ProductUpdate) -> Product:
    product = get_product(db, product_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        _handle_integrity_error(error)
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> None:
    product = get_product(db, product_id)
    db.delete(product)
    db.commit()


def create_customer(db: Session, payload: CustomerCreate) -> Customer:
    customer = Customer(**payload.model_dump())
    db.add(customer)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        _handle_integrity_error(error)
    db.refresh(customer)
    return customer


def list_customers(db: Session) -> list[Customer]:
    return db.query(Customer).order_by(Customer.id.desc()).all()


def get_customer(db: Session, customer_id: int) -> Customer:
    customer = db.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    return customer


def delete_customer(db: Session, customer_id: int) -> None:
    customer = get_customer(db, customer_id)
    db.delete(customer)
    db.commit()


def create_order(db: Session, payload: OrderCreate) -> Order:
    customer = get_customer(db, payload.customer_id)
    _ = customer

    product_ids = [item.product_id for item in payload.items]
    products = db.query(Product).filter(Product.id.in_(product_ids)).with_for_update().all()
    product_map = {product.id: product for product in products}

    missing_products = [product_id for product_id in product_ids if product_id not in product_map]
    if missing_products:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Products not found: {missing_products}")

    for item in payload.items:
        product = product_map[item.product_id]
        if product.quantity_in_stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient inventory for product {product.id}",
            )

    order = Order(customer_id=payload.customer_id, total_amount=Decimal("0.00"), status="active")
    db.add(order)
    db.flush()

    total_amount = Decimal("0.00")
    for item in payload.items:
        product = product_map[item.product_id]
        product.quantity_in_stock -= item.quantity
        line_total = Decimal(product.price) * item.quantity
        total_amount += line_total
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=item.quantity,
                unit_price=product.price,
                line_total=line_total,
            )
        )

    order.total_amount = total_amount
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to create order") from error
    db.refresh(order)
    return order


def list_orders(db: Session) -> list[Order]:
    return db.query(Order).order_by(Order.id.desc()).all()


def get_order(db: Session, order_id: int) -> Order:
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


def cancel_order(db: Session, order_id: int) -> None:
    order = get_order(db, order_id)
    if order.status == "cancelled":
        return
    for item in order.items:
        product = db.get(Product, item.product_id)
        if product:
            product.quantity_in_stock += item.quantity
    order.status = "cancelled"
    db.commit()


def dashboard_summary(db: Session) -> dict:
    low_stock_threshold = 5
    total_products = db.query(func.count(Product.id)).scalar() or 0
    total_customers = db.query(func.count(Customer.id)).scalar() or 0
    total_orders = db.query(func.count(Order.id)).scalar() or 0
    low_stock_products = (
        db.query(Product)
        .filter(Product.quantity_in_stock <= low_stock_threshold)
        .order_by(Product.quantity_in_stock.asc(), Product.id.desc())
        .all()
    )
    return {
        "total_products": total_products,
        "total_customers": total_customers,
        "total_orders": total_orders,
        "low_stock_products": low_stock_products,
    }
