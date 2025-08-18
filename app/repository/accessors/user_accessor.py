from app.repository.base import BaseAccessor
from sqlalchemy import select, update, exists, delete
from sqlalchemy.dialects.postgresql import insert
from typing import Optional, List 
from app.repository.models import UserModel
from sqlalchemy.exc import IntegrityError, NoResultFound


class UserAccessor(BaseAccessor):
    async def get_user_by_email(self, email: str) -> Optional[UserModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f'Getting user by email {email}')
                stmt = (select(UserModel)
                        .where(UserModel.email == email)
                )

                result = await session.execute(stmt)
                user = result.scalar_one_or_none()

                if user is None:
                    self.logger.warning("Fetched None")
                    raise NoResultFound("User Not Found")
            
                return user
                 
            except NoResultFound as err:
                self.logger.error(f"User Not Found")
                raise 

            except Exception as err:
                self.logger.error(f"Unexpected error {str(err)}", exc_info=True)
                raise 
    

    async def get_user_by_id(self, user_id: int) -> Optional[UserModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f'Getting user by id {user_id}')
                stmt = (select(UserModel)
                        .where(UserModel.id == user_id)
                )

                result = await session.execute(stmt)
                user = result.scalar_one_or_none()

                if user is None:
                    self.logger.warning("Fetched None")
                    raise NoResultFound("User Not Found")
            
                return user
                 
            except NoResultFound as err:
                self.logger.error(f"User Not Found")
                raise 

            except Exception as err:
                self.logger.error(f"Unexpected error {str(err)}", exc_info=True)
                raise 


    async def create_user(self, email: str, password_hash: str, full_name: str, is_admin: bool) -> Optional[UserModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Creating user with email {email}")
                stmt = (insert(UserModel)
                        .values(
                            email=email,
                            password_hash=password_hash,
                            full_name=full_name,
                            is_admin=is_admin
                        ).returning(UserModel.id))
                result = await session.execute(stmt)
                new_user_id = result.scalar_one()

                await session.commit()
                self.logger.info("User created successfully")

                user = await session.get(UserModel, new_user_id)
                
                if not user:
                    self.logger.critical(f"User with id {new_user_id} was created but not found")
                    raise RuntimeError("User created but not found in database")
                
                return user 
            
            except IntegrityError:
                await session.rollback()
                self.logger.error("Database Integrity Error")
                raise 
            
            except Exception as err:
                await session.rollback()
                self.logger.error(f"Unexpected error {str(err)}", exc_info=True)
                raise 


    async def update_user(self, user_id: int, email: str | None = None, password_hash: str | None = None, full_name: str | None = None):
        async with self.app.db.session() as session:
            try:
                self.logger.info("Checking if user already exists...")
                user_exists = await session.execute(
                    select(exists().where(UserModel.id == user_id))
                )

                if not user_exists.scalar_one():
                    raise NoResultFound("User does not exist")

                if email is not None:
                    self.logger.info("checking if email already taken...")
                    email_taken = await session.execute(
                        select(exists()
                            .where(
                                (UserModel.email == email)
                                &
                                (UserModel.id != user_id)))
                    )

                    if email_taken.scalar_one():
                        raise ValueError("email is already taken by other user")

                update_data = {}
                if email is not None:
                    update_data["email"] = email
                if full_name is not None:
                    update_data["full_name"] = full_name
                if password_hash is not None:
                    update_data["password_hash"] = password_hash


                stmt = (update(UserModel)
                        .where(UserModel.id == user_id)
                        .values(**update_data)
                )

                result = await session.execute(stmt)
                await session.commit()
                self.logger.info("User info updated successfully")

                if result.rowcount != 1:
                    self.logger.error("User info was not updated")
                    raise ValueError("User info was not updated")
                
                user = await session.get(UserModel, user_id)
                if not user: 
                    self.logger.critical("Updated user not found in db")
                    raise RuntimeError("Updated user not found in db")
                
                return user 
            
            except NoResultFound:
                await session.rollback()
                self.logger.error("User not found")
                raise 

            except IntegrityError:
                await session.rollback()
                self.logger.error("Database Integrity error")
                raise 

            except Exception as err:
                await session.rollback()
                self.logger.error(f"Unexpected error {str(err)}", exc_info=True)
                raise 


    async def delete_user(self, user_id: int) -> bool:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Deleting user {user_id}")
                stmt = (delete(UserModel)
                        .where(UserModel.id == user_id)
                )

                result = await session.execute(stmt)
                await session.commit()
                if result.rowcount != 1:
                    return False
                
                return True 
            
            except IntegrityError as e:
                await session.rollback()
                self.logger.error(f"Cannot delete user {user_id}: foreign key constraint", exc_info=True)
                raise ValueError("Cannot delete user: has dependent accounts or payments") from e
            
            except Exception as err:
                await session.rollback()
                self.logger.error(f"Unexpected error {str(err)}", exc_info=True)
                raise 


    async def get_all_users(self) -> List[UserModel]:
        async with self.app.db.session() as session:
            self.logger.info("Fetching users...")
            stmt = select(UserModel)

            result = await session.execute(stmt)
            users = result.scalars().all()
            self.logger.info(f"Fetched {len(users)} users")
            return users