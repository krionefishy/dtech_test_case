from app.services.user_service.user_service import UserService
from fastapi import APIRouter, Depends
from app.api.dependencies import get_current_admin, get_user_service, get_payment_service
from app.services.user_service.models import (
    UserListResponse,
    UserResponse,
    UserCreateRequest,
    UserUpdateRequest,
    AccountResponse
)
from typing import List

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=UserListResponse)
async def get_all_users(
    admin: dict = Depends(get_current_admin),
    user_service: UserService = Depends(get_user_service)
):
    return await user_service.get_all_users()


@router.post("/users", response_model=UserResponse)
async def create_user(
    model: UserCreateRequest,
    admin: dict = Depends(get_current_admin),
    user_service: UserService = Depends(get_user_service)
):
    return await user_service.create_user(model)


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    model: UserUpdateRequest,
    admin: dict = Depends(get_current_admin),
    user_service: UserService = Depends(get_user_service)
):
    return await user_service.update_user(user_id, model)


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    admin: dict = Depends(get_current_admin),
    user_service: UserService = Depends(get_user_service)
):
    await user_service.delete_user(user_id)
    return {"status": "deleted"}


@router.get("/users/{user_id}/accounts", response_model=List[AccountResponse])
async def get_user_accounts(
    user_id: int,
    admin: dict = Depends(get_current_admin),
    user_service: UserService = Depends(get_user_service)
):

    return await user_service.get_accounts_by_user_id(user_id)