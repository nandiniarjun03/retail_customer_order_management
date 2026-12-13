from sqlalchemy import CheckConstraint, Column, DECIMAL, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from config.database import Base


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (CheckConstraint("order_amount > 0", name="check_order_amount_positive"),)

    order_id = Column(Integer, primary_key=True, autoincrement=True)
    order_reference = Column(String(150), nullable=False)
    order_amount = Column(DECIMAL(12, 2, asdecimal=False), nullable=False)
    payment_method = Column(String(100), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"), nullable=False)
    status = Column(String(20), nullable=False, default="Active")

    customer = relationship("Customer", back_populates="orders")
