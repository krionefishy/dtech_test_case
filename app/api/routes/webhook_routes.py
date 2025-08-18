from fastapi import APIRouter, Depends, status
from app.api.dependencies import get_payment_service
from app.services.payment_service.models import WebhookPayload
from app.services.payment_service.payment_service import PaymentService

router = APIRouter(prefix="/webhook", tags=["webhook"])


@router.post("/payment", status_code=status.HTTP_200_OK)
async def webhook_payment(
    payload: WebhookPayload,
    payment_service: PaymentService = Depends(get_payment_service)
):
    await payment_service.process_webhook(payload)
    return {"status": "ok"}