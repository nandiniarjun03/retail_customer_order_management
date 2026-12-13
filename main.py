from typing import List

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from config import settings
from config.database import Base, engine, get_db
from config.logger import logger
from models.customer_model import Customer
from models.order_model import Order
from schemas.customer_schema import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
    CustomerWithOrders,
)
from schemas.order_schema import OrderCreate, OrderResponse, OrderUpdate, OrderWithCustomer
from services import order_service, customer_service

try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables are ready")
except SQLAlchemyError as error:
    logger.error(
        f"Could not connect to the database ({type(error).__name__}). "
        f"Check your .env file, that MySQL is running, and that the database {settings.DB_NAME} exists."
    )
    raise

app = FastAPI(title=settings.APP_NAME)


@app.exception_handler(SQLAlchemyError)
def database_error_handler(request: Request, error: SQLAlchemyError):
    logger.error(f"Database error on {request.method} {request.url.path}: {type(error).__name__}")
    return JSONResponse(status_code=500, content={"detail": "A database error occurred"})


@app.post("/customers", response_model=CustomerResponse, status_code=201)
def create_customer(customer_data: CustomerCreate, db: Session = Depends(get_db)):
    return customer_service.create_customer(db, customer_data)


@app.get("/customers", response_model=List[CustomerResponse])
def get_all_customers(db: Session = Depends(get_db)):
    return customer_service.get_all_customers(db)


@app.get("/customers/{customer_id}", response_model=CustomerWithOrders)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    return customer_service.get_customer_or_404(db, customer_id)


@app.put("/customers/{customer_id}", response_model=CustomerResponse)
def update_customer(customer_id: int, customer_data: CustomerUpdate, db: Session = Depends(get_db)):
    return customer_service.update_customer(db, customer_id, customer_data)


@app.delete("/customers/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    customer_service.delete_customer(db, customer_id)
    return {"message": f"Customer with ID {customer_id} deleted successfully"}


@app.post("/orders", response_model=OrderResponse, status_code=201)
def create_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    return order_service.create_order(db, order_data)


@app.get("/orders", response_model=List[OrderResponse])
def get_all_orders(db: Session = Depends(get_db)):
    return order_service.get_all_orders(db)


@app.get("/orders/{order_id}", response_model=OrderWithCustomer)
def get_order(order_id: int, db: Session = Depends(get_db)):
    return order_service.get_order_or_404(db, order_id)


@app.put("/orders/{order_id}", response_model=OrderResponse)
def update_order(order_id: int, order_data: OrderUpdate, db: Session = Depends(get_db)):
    return order_service.update_order(db, order_id, order_data)


@app.delete("/orders/{order_id}")
def delete_order(order_id: int, db: Session = Depends(get_db)):
    order_service.delete_order(db, order_id)
    return {"message": f"Order with ID {order_id} deleted successfully"}
