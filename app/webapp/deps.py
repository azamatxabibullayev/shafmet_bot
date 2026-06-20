"""
FastAPI uchun umumiy dependency'lar.
"""
import json

from fastapi import Header, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.engine import get_session
from app.database.models import User
from app.services.user_service import get_or_create_user, get_user_by_telegram_id
from app.webapp.telegram_auth import validate_init_data, is_dev_mode_bypass


async def get_current_user(
    x_telegram_init_data: str = Header(..., alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_session),
) -> User:
    """
    Header'dan kelgan Telegram initData'ni tekshiradi va foydalanuvchini qaytaradi.
    Agar foydalanuvchi DB'da bo'lmasa - avtomatik yaratadi (start bosmagan bo'lsa ham).
    """
    if is_dev_mode_bypass(x_telegram_init_data):
        # Faqat lokal test uchun - DEV_TELEGRAM_ID bilan ishlaydi
        user = await get_user_by_telegram_id(session, 111111111)
        if not user:
            user, _ = await get_or_create_user(session, 111111111, "Test Foydalanuvchi (DEV)")
        return user

    parsed = validate_init_data(x_telegram_init_data)
    if parsed is None:
        raise HTTPException(status_code=401, detail="Telegram initData yaroqsiz")

    user_data = json.loads(parsed.get("user", "{}"))
    telegram_id = user_data.get("id")
    if not telegram_id:
        raise HTTPException(status_code=401, detail="Foydalanuvchi ma'lumotlari topilmadi")

    full_name = f"{user_data.get('first_name', '')} {user_data.get('last_name', '')}".strip()
    username = user_data.get("username")

    user, _ = await get_or_create_user(session, telegram_id, full_name or "Foydalanuvchi", username)
    return user
