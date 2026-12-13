from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from config.logger import logger
from models.customer_model import Customer
from schemas.customer_schema import CustomerCreate, CustomerUpdate


def save_changes(db: Session, action: str):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        logger.error(f"Integrity error while trying to {action}")
        raise HTTPException(status_code=409, detail="This change conflicts with existing data")
    except SQLAlchemyError as error:
        db.rollback()
        logger.error(f"Database error while trying to {action}: {type(error).__name__}")
        raise HTTPException(status_code=500, detail="A database error occurred")


def get_customer_or_404(db: Session, customer_id: int):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if customer is None:
        logger.warning(f"Customer {customer_id} was not found")
        raise HTTPException(status_code=404, detail=f"Customer with ID {customer_id} not found")
    return customer


def check_name_is_free(db: Session, customer_name: str, current_id: int = 0):
    existing = db.query(Customer).filter(func.lower(Customer.customer_name) == customer_name.lower()).first()
    if existing is not None and existing.customer_id != current_id:
        logger.warning(f"Duplicate customer name rejected: {customer_name}")
        raise HTTPException(status_code=409, detail=f"Customer name '{customer_name}' already exists")


def create_customer(db: Session, customer_data: CustomerCreate):
    check_name_is_free(db, customer_data.customer_name)
    customer = Customer(
        customer_name=customer_data.customer_name,
        description=customer_data.description,
        status=customer_data.status,
    )
    db.add(customer)
    save_changes(db, "create a customer")
    db.refresh(customer)
    logger.info(f"Created customer {customer.customer_id}")
    return customer


def get_all_customers(db: Session):
    return db.query(Customer).order_by(Customer.customer_id).all()


def update_customer(db: Session, customer_id: int, customer_data: CustomerUpdate):
    customer = get_customer_or_404(db, customer_id)
    if customer_data.customer_name is not None:
        check_name_is_free(db, customer_data.customer_name, customer_id)
        customer.customer_name = customer_data.customer_name
    if customer_data.description is not None:
        customer.description = customer_data.description
    if customer_data.status is not None:
        customer.status = customer_data.status
    save_changes(db, f"update customer {customer_id}")
    db.refresh(customer)
    logger.info(f"Updated customer {customer_id}")
    return customer


def delete_customer(db: Session, customer_id: int):
    customer = get_customer_or_404(db, customer_id)
    order_count = len(customer.orders)
    if order_count > 0:
        logger.warning(f"Blocked deleting customer {customer_id} because it has {order_count} orders")
        raise HTTPException(
            status_code=409,
            detail=f"Customer with ID {customer_id} cannot be deleted because it has {order_count} order(s)",
        )
    db.delete(customer)
    save_changes(db, f"delete customer {customer_id}")
    logger.info(f"Deleted customer {customer_id}")
