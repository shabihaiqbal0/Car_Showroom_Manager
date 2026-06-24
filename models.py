from dataclasses import dataclass, field
from datetime import date


@dataclass
class Customer:
    name: str
    phone: str
    car_name: str
    total_price: float
    advance_payment: float
    installment_amount: float
    installments_total: int
    next_due_date: date
    id: int = 0
    installments_paid: int = 0


@dataclass
class Payment:
    customer_id: int
    amount: float
    due_date: date
    status: str = "Pending"
    notes: str = ""
    id: int = 0
    paid_date: date | None = None