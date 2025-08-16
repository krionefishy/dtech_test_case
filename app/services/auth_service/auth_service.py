from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import HTTPException, Depends
import typing
from app.services.auth_service.models import LoginRequest, LoginResponse
from app.repository.accessors.user_accessor import UserAccessor
from app.services.user_service.models import CurrentUserResponse
from app.repository.base import BaseService
import bcrypt
import jwt
if typing.TYPE_CHECKING:
    from app.api.app import Application


class AuthService(BaseService):
    def __init__(self, app: "Application"):
        super().__init__(app=app)
        self._user_accessor: Optional[UserAccessor] = None


    @property
    def user_accessor(self) -> UserAccessor:
        if self._user_accessor is None:
            self._user_accessor = self.app.store.user_accessor
            self.logger.info("User Accessor Initialized")
        return self._user_accessor


    def create_jwt_token(self, user_id: int, expires_delta: Optional[timedelta] = None) -> str:
        expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=30))
        to_encode = {"sub": str(user_id), "exp": expire}
        encoded_jwt = jwt.encode(
            to_encode,
            self.app.settings.SECRET_KEY,
            algorithm="HS256"
        )
        return encoded_jwt


    async def authenticate_user(self, email: str, password: str) -> Optional[dict]:
        try:
            self.logger.info("Authenticating user...")
            user = await self.user_accessor.get_user_by_email(email=email)
            if not user:
                return None
            
            if not self.verify_password(password, user.password_hash):
                return None

            return {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "is_admin": user.is_admin
            }
        
        except Exception as e:
            self.logger.error(f"Error during authentication: {str(e)}", exc_info=True)
            return None


    async def login(self, model: LoginRequest) -> LoginResponse:
        try:
            user_data = await self.authenticate_user(model.email, model.password)
            if not user_data:
                raise HTTPException(
                    status_code=401,
                    detail="Incorrect email or password",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            access_token = self.create_jwt_token(user_data["id"])
            return LoginResponse(access_token=access_token)

        except HTTPException:
            raise

        except Exception as e:
            self.logger.error(f"Unexpected error during login: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )
        
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())