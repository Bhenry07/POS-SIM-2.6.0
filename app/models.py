from pydantic import BaseModel
from typing import List, Optional
import socket

class CatalogItem(BaseModel):
    sku: str
    name: str
    price: float
    description: str = ""

class TransactionItem(BaseModel):
    sku: str
    name: str
    price: float
    qty: float = 1.0

class TransactionRequest(BaseModel):
    items: List[TransactionItem]
    payment_method: str  # "CASH" | "CREDIT"

class NetcheckResult:
    @staticmethod
    def check(host: str, port: int):
        try:
            with socket.create_connection((host, port), timeout=3) as s:
                return True, "Connected (TCP)"
        except Exception as e:
            return False, str(e)
