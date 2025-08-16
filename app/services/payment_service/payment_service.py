from sqlalchemy.exc import NoResultFound, IntegrityError
from fastapi import HTTPException
import typing 
from typing import Optional
from app.repository.base import BaseService
from app.services.payment_service.models import (
    PaymentResponse,
    PaymentListResponse,
    WebhookPayload
)
from app.repository.accessors.payment_accessor import PaymentAccessor
from app.repository.accessors.account_accessor import AccountAccessor
import hashlib
from decimal import Decimal
if typing.TYPE_CHECKING:
    from app.api.app import Application


class PaymentService(BaseService):
    def __init__(self, app: "Application"):
        super().__init__(app=app)
        self._payment_accessor: Optional[PaymentAccessor] = None
        self._account_accessor: Optional[AccountAccessor] = None
        self._user_accessor = None


    @property
    def payment_accessor(self):
        if self._payment_accessor is None:
            self._payment_accessor = self.app.store.payment_accessor
            self.logger.info("Payment Accessor Initialized")
        return self._payment_accessor

    @property
    def account_accessor(self):
        if self._account_accessor is None:
            self._account_accessor = self.app.store.account_accessor
            self.logger.info("Account Accessor Initialized")
        return self._account_accessor


    @property
    def user_accessor(self):
        if self._user_accessor is None:
            self._user_accessor = self.app.store.user_accessor
            self.logger.info("User Accessor Initialized")
        return self._user_accessor


    async def process_webhook(self, payload: WebhookPayload):
        try:
            self.logger.info(f"Processing webhook for transaction {payload.transaction_id}")

            is_valid = self.verify_signature(
                transaction_id=str(payload.transaction_id),
                account_id=payload.account_id,
                amount=payload.amount,
                user_id=payload.user_id,
                signature=payload.signature
            )
            if not is_valid:
                self.logger.error("Invalid signature")
                raise HTTPException(
                    status_code=400,
                    detail="Invalid signature"
                )

            existing_payment = await self.payment_accessor.get_payment_by_transaction_id(
                transaction_id=payload.transaction_id
            )
            if existing_payment is not None:
                self.logger.info(f"Payment {payload.transaction_id} already processed")
                return  
            
            account = await self.account_accessor.get_account_by_id(payload.account_id)
            if not account:
                self.logger.info(f"Account {payload.account_id} not found, creating...")
                account = await self.account_accessor.create_account(
                    user_id=payload.user_id,
                    balance=0.00
                )
            elif account.user_id != payload.user_id:
                self.logger.error(f"Account {payload.account_id} does not belong to user {payload.user_id}")
                raise HTTPException(
                    status_code=400,
                    detail="Account does not belong to user"
                )

            payment = await self.payment_accessor.create_payment(
                transaction_id=payload.transaction_id,
                amount=payload.amount,
                account_id=payload.account_id,
                user_id=payload.user_id
            )

            await self.account_accessor.increase_account_balance(
                account_id=payload.account_id,
                amount=payload.amount
            )

            self.logger.info(f"Payment {payload.transaction_id} processed successfully")
            return

        except HTTPException:
            raise

        except Exception as err:
            self.logger.error(f"Unexpected error processing webhook: {str(err)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )


    async def get_payments_by_user_id(self, user_id: int) -> PaymentListResponse:
        try:
            payments = await self.payment_accessor.get_payments_by_user_id(user_id=user_id)

            payment_responses = [
                PaymentResponse(
                    id=p.id,
                    transaction_id=p.transaction_id,
                    amount=p.amount,
                    account_id=p.account_id,
                    user_id=p.user_id,
                    created_at=p.created_at
                ) for p in payments
            ]
            return PaymentListResponse(payments=payment_responses)
        
        except Exception as err:
            self.logger.error(f"Unexpected error fetching payments for user {user_id}: {str(err)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )


    async def get_payments_by_account_id(self, account_id: int) -> PaymentListResponse:
        try:
            payments = await self.payment_accessor.get_payments_by_account_id(account_id=account_id)
            payment_responses = [
                PaymentResponse(
                    id=p.id,
                    transaction_id=p.transaction_id,
                    amount=p.amount,
                    account_id=p.account_id,
                    user_id=p.user_id,
                    created_at=p.created_at
                ) for p in payments
            ]
            return PaymentListResponse(payments=payment_responses)
        except Exception as err:
            self.logger.error(f"Unexpected error fetching payments for account {account_id}: {str(err)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Internal server error"
            )
        

    def verify_signature(self, transaction_id: str, account_id: int, amount: Decimal, user_id: int, signature: str) -> bool:
        self.logger.info("Verifying signature...")
        secret_key = self.app.settings.SECRET_KEY

        message = f"{account_id}{amount}{transaction_id}{user_id}{secret_key}"
        expected_signature = hashlib.sha256(message.encode()).hexdigest()

        return expected_signature == signature