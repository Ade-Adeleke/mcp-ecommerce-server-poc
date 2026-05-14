import logging
import os
import time
from fastapi import FastAPI, Depends, HTTPException, Query, Header, Request, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db, init_db, seed_data, DBProduct, DBCustomer, DBOrder, DBOrderItem
from models import (
    Product, ProductCreate, Customer, CustomerCreate,
    Order, OrderCreate, OrderItem, InventoryUpdate,
    SearchResponse, OrderStatus
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ecommerce_api")

API_KEY = os.getenv("API_KEY")


def verify_api_key(x_api_key: str | None = Header(default=None)) -> None:
    current_key = os.getenv("API_KEY", API_KEY)
    if not current_key:
        return
    if x_api_key != current_key:
        logger.warning("Unauthorized access attempt to protected endpoint")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")


app = FastAPI(title="E-commerce API", version="1.0.0")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start_time) * 1000
    logger.info(
        "Request %s %s -> %s (%.2f ms)",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


@app.on_event("startup")
def startup_event():
    init_db()
    seed_data()


@app.get("/")
def read_root():
    return {
        "message": "Welcome to E-commerce API",
        "endpoints": {
            "products": "/products",
            "customers": "/customers",
            "orders": "/orders",
            "search": "/search",
            "docs": "/docs"
        }
    }


@app.get("/products", response_model=List[Product])
def get_products(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(DBProduct)
    if category:
        query = query.filter(DBProduct.category == category)
    products = query.offset(skip).limit(limit).all()
    return products


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(DBProduct).filter(DBProduct.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/products", response_model=Product)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    logger.info("Creating product: %s", product.name)
    db_product = DBProduct(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@app.put("/products/{product_id}/inventory", response_model=Product)
def update_inventory(
    product_id: int,
    inventory: InventoryUpdate,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    product = db.query(DBProduct).filter(DBProduct.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product.stock = inventory.stock
    db.commit()
    db.refresh(product)
    logger.info("Updated inventory for product %s to %s", product_id, inventory.stock)
    return product


@app.get("/search", response_model=SearchResponse)
def search_products(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    products = db.query(DBProduct).filter(
        (DBProduct.name.contains(q)) | (DBProduct.description.contains(q))
    ).all()
    return SearchResponse(products=products, total=len(products))


@app.get("/customers", response_model=List[Customer])
def get_customers(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    customers = db.query(DBCustomer).offset(skip).limit(limit).all()
    return customers


@app.get("/customers/{customer_id}", response_model=Customer)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.query(DBCustomer).filter(DBCustomer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@app.post("/customers", response_model=Customer)
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    db_customer = db.query(DBCustomer).filter(DBCustomer.email == customer.email).first()
    if db_customer:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_customer = DBCustomer(**customer.dict())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    logger.info("Created customer id=%s email=%s", db_customer.id, db_customer.email)
    return db_customer


@app.get("/orders", response_model=List[Order])
def get_orders(
    skip: int = 0,
    limit: int = 100,
    customer_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(DBOrder)
    if customer_id:
        query = query.filter(DBOrder.customer_id == customer_id)
    orders = query.offset(skip).limit(limit).all()
    return orders


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(DBOrder).filter(DBOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.post("/orders", response_model=Order)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    customer = db.query(DBCustomer).filter(DBCustomer.id == order.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    total_amount = 0.0
    order_items = []
    
    for item in order.items:
        product = db.query(DBProduct).filter(DBProduct.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        
        if product.stock < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {product.name}. Available: {product.stock}"
            )
        
        product.stock -= item.quantity
        item_total = product.price * item.quantity
        total_amount += item_total
        
        order_items.append(DBOrderItem(
            product_id=product.id,
            quantity=item.quantity,
            price=product.price
        ))
    
    db_order = DBOrder(
        customer_id=order.customer_id,
        total_amount=total_amount,
        status="pending"
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    
    for order_item in order_items:
        order_item.order_id = db_order.id
        db.add(order_item)
    
    db.commit()
    db.refresh(db_order)
    logger.info(
        "Created order %s for customer %s total %.2f",
        db_order.id,
        order.customer_id,
        total_amount,
    )
    return db_order


@app.put("/orders/{order_id}/status", response_model=Order)
def update_order_status(
    order_id: int,
    status: OrderStatus,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key),
):
    order = db.query(DBOrder).filter(DBOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order.status = status
    db.commit()
    db.refresh(order)
    logger.info("Updated order %s status to %s", order_id, status)
    return order


@app.get("/categories", response_model=List[str])
def get_categories(db: Session = Depends(get_db)):
    categories = db.query(DBProduct.category).distinct().all()
    return [cat[0] for cat in categories]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
