from fastapi import APIRouter

from app.mbot.auth.router import router as auth_router
from app.mbot.router.chat import router as chat_router

router = APIRouter()
router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(chat_router, tags=["chat"])
