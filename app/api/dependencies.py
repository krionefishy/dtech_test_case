from fastapi import Depends, Request, HTTPException
from typing import Dict
import jwt
from app.services.auth_service.auth_service import AuthService
from app.services.payment_service.payment_service import PaymentService
from app.services.user_service.user_service import UserService
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_user_service(request: Request) -> UserService:
    return request.app.state.service.user_service


async def get_auth_service(request: Request) -> AuthService:
    return request.app.state.service.auth_service


async def get_payment_service(request: Request) -> PaymentService:
    return request.app.state.service.payment_service


async def get_current_user_data(
    auth_service: AuthService = Depends(get_auth_service),
    token: str = Depends(oauth2_scheme)
) -> Dict:
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            auth_service.app.settings.SECRET_KEY,
            algorithms=[auth_service.app.settings.ALGORITHM]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception

    user = await auth_service.user_accessor.get_user_by_id(int(user_id))
    if not user:
        raise credentials_exception

    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "is_admin": user.is_admin
    }

async def get_current_admin(
    current_user: dict = Depends(get_current_user_data)
) -> dict:
    if not current_user["is_admin"]:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return current_user