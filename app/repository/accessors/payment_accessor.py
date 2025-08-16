from app.repository.base import BaseAccessor
from sqlalchemy import select, exists
from sqlalchemy.exc import IntegrityError, NoResultFound
from sqlalchemy.dialects.postgresql import insert 
from decimal import Decimal
from uuid import UUID 
from app.repository.models import PaymentModel
from typing import Optional, List 


class PaymentAccessor(BaseAccessor):
    async def create_payment(self, 
                             transaction_id: UUID, 
                             amount: Decimal, 
                             account_id: int, 
                             user_id: int) -> Optional[PaymentModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Creating payment {transaction_id}")
                stmt = (insert(PaymentModel)
                        .values(
                            transaction_id=transaction_id,
                            amount=amount,
                            account_id=account_id,
                            user_id=user_id,
                        ).returning(PaymentModel.id))
                
                result = await session.execute(stmt)
                await session.commit()
                self.logger.info("Payment created successfully")
                new_payment_id = result.scalar_one()

                payment = await session.get(PaymentModel, new_payment_id)

                return payment
            
            except IntegrityError:
                await session.rollback()
                self.logger.error("Database Integrity error")
                raise 

            except Exception as err:
                await session.rollback()
                self.logger.error(f"Unexpected error {str(err)}", exc_info=True)
                raise 

        
    async def get_payment_by_transaction_id(self, transaction_id: UUID) -> Optional[PaymentModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Getting payment {transaction_id}")
                stmt = (select(PaymentModel)
                            .where(PaymentModel.transaction_id == transaction_id))
                
                result = await session.execute(stmt)
                payment = result.scalar_one_or_none()

                if not payment:
                    self.logger.info(f"Payment with transaction_id {transaction_id} not found")
                else:
                    self.logger.info(f"Payment found: id={payment.id}, amount={payment.amount}")

                return payment 
            
            except Exception as err:
                self.logger.error(f"unexpected error {str(err)}", exc_info=True)
                raise 


    async def get_payments_by_user_id(self, user_id: int) -> List[PaymentModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Fetching payments for user {user_id}")
                stmt = (select(PaymentModel)
                        .where(PaymentModel.user_id == user_id))
                
                result = await session.execute(stmt)
                payments = result.scalars().all()

                self.logger.info(f"Fetched {len(payments)} payments")
                return payments

            except Exception as e:
                self.logger.error(f"Unexpected error fetching payments for user {user_id}: {str(e)}", exc_info=True)
                raise 

    
    async def get_payments_by_account_id(self, account_id: int) -> List[PaymentModel]:
        async with self.app.db.session() as session:
            try:
                self.logger.info(f"Fetching payments for account {account_id}")
                stmt = (select(PaymentModel)
                        .where(PaymentModel.account_id == account_id))
                
                result = await session.execute(stmt)
                payments = result.scalars().all()
                
                self.logger.info(f"Fetched {len(payments)} payments for account {account_id}")
                return payments

            except Exception as e:
                self.logger.error(f"Unexpected error fetching payments for account {account_id}: {str(e)}", exc_info=True)
                raise