from app.repository.base import BaseAccessor
from sqlalchemy import select, update, exists
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import selectinload
from typing import Optional, List 
from app.repository.models import AccountModel, UserModel
from sqlalchemy.exc import IntegrityError, NoResultFound
from decimal import Decimal

class AccountAccessor(BaseAccessor):
    async def get_account_by_id(self, account_id: int) -> Optional[AccountModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Getting accound info {account_id}")
                stmt = (select(AccountModel)
                        .where(AccountModel.id == account_id))
                
                result = await session.execute(stmt)
                account = result.scalar_one()
                
                return account 
            
            except NoResultFound:
                self.logger.error("Account not found")
                raise 

            except Exception as err:
                self.logger.error(f"Unexcpected error {str(err)}", exc_info=True)
                raise 


    async def get_accounts_by_user_id(self, user_id: int) -> List[AccountModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Fetching all user {user_id} accounts")
                stmt = (
                    select(UserModel)
                    .options(selectinload(UserModel.accounts))
                    .where(UserModel.id == user_id)
                )
                result = await session.execute(stmt)
                user = result.scalar_one_or_none()
                if not user:
                    return []
                return user.accounts
        
            except NoResultFound:
                self.logger.error(f"User not found {user_id}")
                raise 

            except Exception as err:
                self.logger.error(f"Unexpected error {str(err)}", exc_info=True)
                raise

    
    async def create_account(self, user_id: int, balance: Decimal) -> Optional[AccountModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Creating account for user {user_id}")
                stmt = (insert(AccountModel)
                        .values(
                            user_id=user_id,
                            balance=balance
                        )
                        .returning(AccountModel.id))
                
                result = await session.execute(stmt)
                await session.commit()
                self.logger.info("account created successfully...")

                new_account_id = result.scalar_one()

                account = await session.get(AccountModel, new_account_id)

                if not account:
                    self.logger.critical("Account created, but not found in db...")
                    raise RuntimeError("Account created but not found in database")

                return account 
            
            except IntegrityError:
                await session.rollback()
                self.logger.error("Database Integrity Error")
                raise 

            except Exception as err:
                await session.rollback()
                self.logger.error(f"Unexpected error {str(err)}", exc_info = True)
                raise 
    

    async def increase_account_balance(self, account_id: int, amount: Decimal) -> AccountModel:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Increasing balance for account {account_id} by {amount}")

                account_exists = await session.execute(
                    select(exists().where(AccountModel.id == account_id))
                )
                if not account_exists.scalar():
                    self.logger.warning(f"Account {account_id} not found")
                    raise NoResultFound(f"Account with id {account_id} not found")

                
                stmt = (
                    update(AccountModel)
                    .where(AccountModel.id == account_id)
                    .values(balance=AccountModel.balance + amount)
                )

                result = await session.execute(stmt)
                await session.commit()

                if result.rowcount != 1:
                    self.logger.error(f"Failed to update balance for account {account_id}")
                    raise RuntimeError("Balance update failed")

                updated_account = await session.get(AccountModel, account_id)
                if not updated_account:
                    self.logger.critical(f"Account {account_id} vanished after update")
                    raise RuntimeError("Account not found after balance increase")

                self.logger.info(f"Balance increased: new balance = {updated_account.balance}")
                return updated_account

            except NoResultFound:
                await session.rollback()
                self.logger.error(f"Account {account_id} not found")
                raise

            except Exception as e:
                await session.rollback()
                self.logger.error(f"Unexpected error during balance increase: {str(e)}", exc_info=True)
                raise RuntimeError("Internal error during balance update") from e