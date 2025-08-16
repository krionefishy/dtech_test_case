from pydantic import BaseModel, field_validator
from decimal import Decimal
from uuid import UUID
from datetime import datetime
from typing import List, Optional


class PaymentCreateRequest(BaseModel):
    transaction_id: UUID
    amount: Decimal
    account_id: int
    user_id: int
    signature: str

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("Amount must be greater than zero")
        return v


class PaymentResponse(BaseModel):
    id: int
    transaction_id: UUID
    amount: Decimal
    account_id: int
    user_id: int
    created_at: datetime


class PaymentListResponse(BaseModel):
    payments: List[PaymentResponse]


class WebhookPayload(BaseModel):
    transaction_id: UUID
    user_id: int
    account_id: int
    amount: Decimal
    signature: str

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("Amount must be greater than zero")
        return v