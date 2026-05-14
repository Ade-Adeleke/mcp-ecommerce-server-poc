from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import enum

SQLALCHEMY_DATABASE_URL = "sqlite:///./ecommerce.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class OrderStatusEnum(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class DBProduct(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)
    price = Column(Float)
    category = Column(String, index=True)
    stock = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    order_items = relationship("DBOrderItem", back_populates="product")


class DBCustomer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String, nullable=True)
    address = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    orders = relationship("DBOrder", back_populates="customer")


class DBOrder(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    status = Column(Enum(OrderStatusEnum), default=OrderStatusEnum.PENDING)
    total_amount = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("DBCustomer", back_populates="orders")
    items = relationship("DBOrderItem", back_populates="order", cascade="all, delete-orphan")


class DBOrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer)
    price = Column(Float)

    order = relationship("DBOrder", back_populates="items")
    product = relationship("DBProduct", back_populates="order_items")


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_data():
    db = SessionLocal()
    
    if db.query(DBProduct).count() > 0:
        db.close()
        return
    
    products = [
        DBProduct(name="Laptop", description="High-performance laptop", price=999.99, category="Electronics", stock=50),
        DBProduct(name="Smartphone", description="Latest model smartphone", price=699.99, category="Electronics", stock=100),
        DBProduct(name="Headphones", description="Noise-cancelling headphones", price=199.99, category="Electronics", stock=75),
        DBProduct(name="Desk Chair", description="Ergonomic office chair", price=299.99, category="Furniture", stock=30),
        DBProduct(name="Standing Desk", description="Adjustable standing desk", price=499.99, category="Furniture", stock=20),
        DBProduct(name="Coffee Maker", description="Programmable coffee maker", price=89.99, category="Appliances", stock=40),
        DBProduct(name="Blender", description="High-speed blender", price=129.99, category="Appliances", stock=35),
        DBProduct(name="Running Shoes", description="Professional running shoes", price=149.99, category="Sports", stock=60),
        DBProduct(name="Yoga Mat", description="Premium yoga mat", price=39.99, category="Sports", stock=80),
        DBProduct(name="Water Bottle", description="Insulated water bottle", price=24.99, category="Sports", stock=100),
    ]
    
    customers = [
        DBCustomer(name="John Doe", email="john@example.com", phone="555-0101", address="123 Main St, City, State"),
        DBCustomer(name="Jane Smith", email="jane@example.com", phone="555-0102", address="456 Oak Ave, City, State"),
        DBCustomer(name="Bob Johnson", email="bob@example.com", phone="555-0103", address="789 Pine Rd, City, State"),
    ]
    
    db.add_all(products)
    db.add_all(customers)
    db.commit()
    db.close()
