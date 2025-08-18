from sqlalchemy.exc import NoResultFound, IntegrityError
from fastapi import HTTPException
import typing 
from typing import Optional
from app.repository.base import BaseService
from app.services.user_service.models import (
    UserCreateRequest,
    UserUpdateRequest,
    UserResponse,
    UserListResponse,
    CurrentUserResponse
)
from app.repository.models import UserModel
from app.services.user_service.models import UserCreateRequest, UserUpdateRequest, AccountResponse
import bcrypt
if typing.TYPE_CHECKING:
    from app.api.app import Application
from app.repository.accessors.account_accessor import AccountAccessor
from app.repository.accessors.user_accessor import UserAccessor
from typing import List


class UserService(BaseService):
    def __init__(self, app: "Application"):
        super().__init__(app=app)
        self._user_accessor: Optional[UserAccessor] = None 
        self._account_accessor: Optional[AccountAccessor] = None 


    @property
    def user_accessor(self):
        if self._user_accessor is None:
            self._user_accessor = self.app.store.user_accessor
            self.logger.info("Database Accessor Initialized")

        return self._user_accessor
    

    @property
    def account_accessor(self):
        if self._account_accessor is None:
            self._account_accessor = self.app.store.account_accessor
            self.logger.info("Database Accessor Initialized")

        return self._account_accessor


    async def create_user(self, model: UserCreateRequest) -> UserResponse:
        try:
            password_hash = self.hash_password(model.password)
            user = await self.user_accessor.create_user(
                email=model.email,
                password_hash=password_hash,
                full_name=model.full_name,
                is_admin=False
            )
            return UserResponse(
                id=user.id,
                email=user.email,
                full_name=user.full_name,
                is_admin=user.is_admin,
                created_at=user.created_at
            )
        
        except IntegrityError:
            self.logger.error("Database integrity error during user creation")
            raise HTTPException(
                status_code=500,
                detail="User with this email already exists"
            )
        
        except Exception as err:
            self.logger.error(f"Unexpected error during user creation: {str(err)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )


    async def update_user(self, user_id: int, model: UserUpdateRequest) -> UserResponse:
        try:
            password_hash = None
            if model.password is not None:
                password_hash = self.hash_password(model.password)

            updated_user = await self.user_accessor.update_user(
                user_id=user_id,
                email=model.email,
                full_name=model.full_name,
                password_hash=password_hash
            )
            return UserResponse(
                id=updated_user.id,
                email=updated_user.email,
                full_name=updated_user.full_name,
                is_admin=updated_user.is_admin,
                created_at=updated_user.created_at
            )

        except NoResultFound:
            self.logger.error(f"User {user_id} not found during update")
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
        
        except ValueError as e:
            self.logger.error(f"Validation error during user update: {str(e)}")
            raise HTTPException(
                status_code=400,
                detail=str(e)
            )
        
        except Exception as err:
            self.logger.error(f"Unexpected error during user update: {str(err)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )


    async def delete_user(self, user_id: int) -> bool:
        try:
            result = await self.user_accessor.delete_user(user_id=user_id)

            if not result:
                raise NoResultFound(f"User {user_id} not found")
            self.logger.info("User deleted successfully")
            return result
        
        except NoResultFound:
            self.logger.error(f"User {user_id} not found during deletion")
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
        
        except Exception as err:
            self.logger.error(f"Unexpected error during user deletion: {str(err)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )


    async def get_user_by_id(self, user_id: int) -> UserResponse:
        try:
            user = await self.user_accessor.get_user_by_id(user_id=user_id)
            if not user:
                raise NoResultFound(f"User {user_id} not found")
            
            return UserResponse(
                id=user.id,
                email=user.email,
                full_name=user.full_name,
                is_admin=user.is_admin,
                created_at=user.created_at
            )
        
        except NoResultFound:
            self.logger.error(f"User {user_id} not found")
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
        
        except Exception as err:
            self.logger.error(f"Unexpected error fetching user {user_id}: {str(err)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )


    async def get_all_users(self) -> UserListResponse:
        try:
            users = await self.user_accessor.get_all_users()
            user_responses = [
                UserResponse(
                    id=user.id,
                    email=user.email,
                    full_name=user.full_name,
                    is_admin=user.is_admin,
                    created_at=user.created_at
                ) for user in users
            ]

            return UserListResponse(users=user_responses)
        
        except Exception as err:
            self.logger.error(f"Unexpected error fetching all users: {str(err)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )


    async def get_current_user(self, user_id: int) -> Optional[CurrentUserResponse]:
        try:
            user = await self.user_accessor.get_user_by_id(user_id=user_id)
            if not user:
                raise NoResultFound(f"User {user_id} not found")
            
            return CurrentUserResponse(
                id=user.id,
                email=user.email,
                full_name=user.full_name
            )
        
        except NoResultFound:
            self.logger.error(f"User {user_id} not found")
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )
        
        except Exception as err:
            self.logger.error(f"Unexpected error fetching current user {user_id}: {str(err)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )


    async def get_accounts_by_user_id(self, user_id: int) -> List[AccountResponse]:
        try:
            self.logger.info(f"Fetching accounts for user {user_id}")
            accounts = await self.account_accessor.get_accounts_by_user_id(user_id=user_id)
            return [AccountResponse(
                id = account.id,
                balance=account.balance)
                
                for account in accounts]
        
        except Exception as e:
            self.logger.error(f"Error fetching accounts for user {user_id}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Failed to fetch accounts"
            )

    async def get_accounts_by_email(self, email: str) -> List[AccountResponse]:
        try:
            self.logger.info(f"Fetching accounts for user with email {email}")
            user = await self.user_accessor.get_user_by_email(email=email)
            if not user:
                self.logger.warning(f"User with email {email} not found")
                raise HTTPException(status_code=404, detail="User not found")

            accounts = await self.account_accessor.get_accounts_by_user_id(user_id=user.id)
            return [AccountResponse(
                id = account.id,
                balance=account.balance)
                
                for account in accounts]
        
        except HTTPException:
            raise
        
        except Exception as e:
            self.logger.error(f"Error fetching accounts by email {email}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Failed to fetch accounts"
            )
    

    def hash_password(self, password: str) -> str:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()