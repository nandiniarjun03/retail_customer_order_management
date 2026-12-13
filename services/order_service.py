from fastapi import HTTPException
from sqlalchemy.orm import Session

from config.logger import logger
from models.customer_model import Customer
from models.order_model import Order
from schemas.order_schema import OrderCreate, OrderUpdate
from services.customer_service import save_changes


def get_order_or_404(db: Session, order_id: int):
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if order is None:
        logger.warning(f"Order {order_id} was not found")
        raise HTTPException(status_code=404, detail=f"Order with ID {order_id} not found")
    return order


def check_customer_can_take_orders(db: Session, customer_id: int):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if customer is None:
        logger.warning(f"Order rejected because customer {customer_id} does not exist")
        raise HTTPException(status_code=404, detail=f"Customer with ID {customer_id} not found")
    if customer.status != "Active":
        logger.warning(f"Order rejected because customer {customer_id} is inactive")
        raise HTTPException(
            status_code=400,
            detail=f"Customer with ID {customer_id} is inactive, so orders cannot be assigned to it",
        )


def create_order(db: Session, order_data: OrderCreate):
    check_customer_can_take_orders(db, order_data.customer_id)
    order = Order(
        order_reference=order_data.order_reference,
        order_amount=order_data.order_amount,
        payment_method=order_data.payment_method,
        customer_id=order_data.customer_id,
        status=order_data.status,
    )
    db.add(order)
    save_changes(db, "create a order")
    db.refresh(order)
    logger.info(f"Created order {order.order_id}")
    return order


def get_all_orders(db: Session):
    return db.query(Order).order_by(Order.order_id).all()


def update_order(db: Session, order_id: int, order_data: OrderUpdate):
    order = get_order_or_404(db, order_id)
    if order_data.customer_id is not None and order_data.customer_id != order.customer_id:
        check_customer_can_take_orders(db, order_data.customer_id)
        order.customer_id = order_data.customer_id
    if order_data.order_reference is not None:
        order.order_reference = order_data.order_reference
    if order_data.order_amount is not None:
        order.order_amount = order_data.order_amount
    if order_data.payment_method is not None:
        order.payment_method = order_data.payment_method
    if order_data.status is not None:
        order.status = order_data.status
    save_changes(db, f"update order {order_id}")
    db.refresh(order)
    logger.info(f"Updated order {order_id}")
    return order


def delete_order(db: Session, order_id: int):
    order = get_order_or_404(db, order_id)
    db.delete(order)
    save_changes(db, f"delete order {order_id}")
    logger.info(f"Deleted order {order_id}")
