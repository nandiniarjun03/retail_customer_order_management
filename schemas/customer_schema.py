from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.order_schema import OrderResponse


class CustomerCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    customer_name: str = Field(min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Literal["Active", "Inactive"] = "Active"


class CustomerUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    customer_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Optional[Literal["Active", "Inactive"]] = None


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: int
    customer_name: str
    description: Optional[str] = None
    status: str


class CustomerWithOrders(CustomerResponse):
    orders: List[OrderResponse] = []
