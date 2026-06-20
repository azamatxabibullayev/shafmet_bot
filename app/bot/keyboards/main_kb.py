"""
Bot uchun klaviaturalar.
"""
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

from app.config import settings


def webapp_open_keyboard() -> InlineKeyboardMarkup:
    """WebApp'ni ochish uchun tugma (asosiy menyu)."""
    builder = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📲 Shafmet ilovasini ochish",
                    web_app=WebAppInfo(url=settings.WEBAPP_URL),
                )
            ]
        ]
    )
    return builder


def webapp_reply_keyboard() -> ReplyKeyboardMarkup:
    """Reply klaviaturadagi doimiy WebApp tugmasi (pastdagi menyu)."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🏠 Ilovani ochish", web_app=WebAppInfo(url=settings.WEBAPP_URL))]
        ],
        resize_keyboard=True,
    )


def contact_request_keyboard() -> ReplyKeyboardMarkup:
    """Telefon raqamini so'rash uchun klaviatura (ro'yxatdan o'tishda)."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📞 Raqamni yuborish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
