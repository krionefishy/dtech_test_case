from app.services.payment_service.payment_service import PaymentService
from app.services.user_service.user_service import UserService
from fastapi import APIRouter, Depends
from app.api.dependencies import get_current_user_data, get_user_service, get_payment_service
from app.services.user_service.models import (
    CurrentUserResponse,
    AccountResponse
)
from app.services.payment_service.models import PaymentListResponse
from typing import List 

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/me", response_model=CurrentUserResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user_data),
    user_service: UserService = Depends(get_user_service)
):
    return await user_service.get_current_user(current_user["id"])


@router.get("/accounts", response_model=List[AccountResponse])
async def get_user_accounts(
    current_user: dict = Depends(get_current_user_data),
    user_service: UserService = Depends(get_user_service)
):
    return await user_service.get_accounts_by_user_id(current_user["id"])


@router.get("/payments", response_model=PaymentListResponse)
async def get_user_payments(
    current_user: dict = Depends(get_current_user_data),
    payment_service: PaymentService = Depends(get_payment_service)
):
    return await payment_service.get_payments_by_user_id(current_user["id"])