# shared/models.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class User(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    username: str
    email: str
    registration_date: datetime = Field(default_factory=datetime.utcnow)
    country: str
    city: str

class PaymentMethod(BaseModel):
    method_id: str = Field(..., description="Unique identifier for the payment method")
    user_id: str
    method_type: str # e.g., "credit_card", "debit_card", "paypal", "bank_transfer"
    card_last_four: Optional[str] = None
    bank_name: Optional[str] = None
    is_active: bool = True

class Transaction(BaseModel):
    transaction_id: str = Field(..., description="Unique identifier for the transaction")
    user_id: str
    payment_method_id: str
    amount: float
    currency: str
    transaction_date: datetime = Field(default_factory=datetime.utcnow)
    status: str # e.g., "completed", "pending", "failed"
    description: Optional[str] = None
    merchant_id: str

class Payment(BaseModel):
    # This might be an aggregation or specific payment event, distinct from a raw transaction
    payment_id: str = Field(..., description="Unique identifier for the payment")
    transaction_id: str
    user_id: str
    amount: float
    currency: str
    payment_date: datetime = Field(default_factory=datetime.utcnow)
    payment_type: str # e.g., "purchase", "refund", "subscription"
    status: str # "success", "failed", "refunded"
    fee_amount: Optional[float] = 0.0

class Location(BaseModel):
    location_id: str = Field(..., description="Unique identifier for the location")
    user_id: str
    latitude: float
    longitude: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ip_address: Optional[str] = None
    device_info: Optional[str] = None
