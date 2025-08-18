from fastapi import HTTPException, APIRouter, Depends
from app.api.dependencies import get_auth_service
from app.services.auth_service.models import LoginRequest, LoginResponse
from app.services.auth_service.auth_service import AuthService
import logging 

logger = logging.getLogger("Auth_router")

router = APIRouter(prefix='/auth', tags=["auth"])


@router.post("/login",
             response_model=LoginResponse,
             description="Authentification")
async def login(model: LoginRequest,
                service: AuthService = Depends(get_auth_service)):
    logger.info("received login request")
    return await service.login(
        model = model
    )