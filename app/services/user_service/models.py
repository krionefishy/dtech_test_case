from pydantic import BaseModel, EmailStr, field_validator
from uuid import UUID
from datetime import datetime
from typing import List
from decimal import Decimal

class UserCreateRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str

    @field_validator("password")
    @classmethod
    def password_must_be_secure(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long")
        return v


class UserUpdateRequest(BaseModel):
    email: EmailStr | None = None
    full_name: str | None = None
    password: str | None = None

    @field_validator("password")
    @classmethod
    def password_must_be_secure(cls, v: str | None) -> str | None:
        if v is not None and len(v) < 6:
            raise ValueError("Password must be at least 6 characters long")
        return v


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    is_admin: bool
    created_at: datetime


class UserListResponse(BaseModel):
    users: List[UserResponse]


class CurrentUserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str


class AccountResponse(BaseModel):
    id: int
    balance: Decimal