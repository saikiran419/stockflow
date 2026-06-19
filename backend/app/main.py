from decimal import Decimal

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import Base, engine, get_db
from app.crud import (
    cancel_order,
    create_customer,
    create_order,
    create_product,
    dashboard_summary,
    delete_customer,
    delete_product,
    get_customer,
    get_order,
    get_product,
    list_customers,
    list_orders,
    list_products,
    update_product,
)
from app.models import Customer, Order, OrderItem, Product
from app.schemas import (
    CustomerCreate,
    CustomerRead,
    DashboardSummary,
    OrderCreate,
    OrderItemRead,
    OrderRead,
    ProductCreate,
    ProductRead,
    ProductUpdate,
)

settings = get_settings()
app = FastAPI(title="StockFlow API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def to_product_read(product: Product) -> ProductRead:
    return ProductRead.model_validate(product)


def to_customer_read(customer: Customer) -> CustomerRead:
    return CustomerRead.model_validate(customer)


def to_order_read(order: Order) -> OrderRead:
    customer_name = order.customer.full_name if order.customer else None
    items = [
        OrderItemRead(
            id=item.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
            line_total=item.line_total,
            product_name=item.product.name if item.product else None,
            sku=item.product.sku if item.product else None,
        )
        for item in order.items
    ]
    return OrderRead(
        id=order.id,
        customer_id=order.customer_id,
        total_amount=Decimal(order.total_amount),
        status=order.status,
        items=items,
        customer_name=customer_name,
        created_at=order.created_at.isoformat() if order.created_at else None,
    )


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/products", response_model=ProductRead, status_code=201)
def api_create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    return to_product_read(create_product(db, payload))


@app.get("/products", response_model=list[ProductRead])
def api_list_products(db: Session = Depends(get_db)):
    return [to_product_read(product) for product in list_products(db)]


@app.get("/products/{product_id}", response_model=ProductRead)
def api_get_product(product_id: int, db: Session = Depends(get_db)):
    return to_product_read(get_product(db, product_id))


@app.put("/products/{product_id}", response_model=ProductRead)
def api_update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)):
    return to_product_read(update_product(db, product_id, payload))


@app.delete("/products/{product_id}", status_code=204)
def api_delete_product(product_id: int, db: Session = Depends(get_db)):
    delete_product(db, product_id)


@app.post("/customers", response_model=CustomerRead, status_code=201)
def api_create_customer(payload: CustomerCreate, db: Session = Depends(get_db)):
    return to_customer_read(create_customer(db, payload))


@app.get("/customers", response_model=list[CustomerRead])
def api_list_customers(db: Session = Depends(get_db)):
    return [to_customer_read(customer) for customer in list_customers(db)]


@app.get("/customers/{customer_id}", response_model=CustomerRead)
def api_get_customer(customer_id: int, db: Session = Depends(get_db)):
    return to_customer_read(get_customer(db, customer_id))


@app.delete("/customers/{customer_id}", status_code=204)
def api_delete_customer(customer_id: int, db: Session = Depends(get_db)):
    delete_customer(db, customer_id)


@app.post("/orders", response_model=OrderRead, status_code=201)
def api_create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    order = create_order(db, payload)
    return to_order_read(get_order(db, order.id))


@app.get("/orders", response_model=list[OrderRead])
def api_list_orders(db: Session = Depends(get_db)):
    return [to_order_read(order) for order in list_orders(db)]


@app.get("/orders/{order_id}", response_model=OrderRead)
def api_get_order(order_id: int, db: Session = Depends(get_db)):
    return to_order_read(get_order(db, order_id))


@app.delete("/orders/{order_id}", status_code=204)
def api_delete_order(order_id: int, db: Session = Depends(get_db)):
    cancel_order(db, order_id)


@app.get("/dashboard/summary", response_model=DashboardSummary)
def api_dashboard_summary(db: Session = Depends(get_db)):
    summary = dashboard_summary(db)
    return DashboardSummary(
        total_products=summary["total_products"],
        total_customers=summary["total_customers"],
        total_orders=summary["total_orders"],
        low_stock_products=[to_product_read(product) for product in summary["low_stock_products"]],
    )
