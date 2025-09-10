from pydantic import BaseModel, Field
from typing import List


class Item(BaseModel):
    sku: str
    name: str
    qty: int
    unit_price: float
    void: bool = False


class Discount(BaseModel):
    type: str  # "percent" or "amount"
    label: str
    value: float  # 0.10 for 10% if type == percent


class Transaction(BaseModel):
    transaction_id: str = Field(..., examples=["TXN-2025-000123"])
    store: int
    terminal: int
    employee_id: int
    employee_name: str
    start_time_utc: str
    end_time_utc: str
    items: List[Item] = []
    discounts: List[Discount] = []
    subtotal: float
    tax: float
    total: float
    payment_method: str
    cancelled: bool = False
