"""
Start handler.
- /start bosilganda foydalanuvchi avtomatik ro'yxatdan o'tadi (status=PENDING)
- Admin/manager xabardor qilinadi (kelajakda admin panel orqali tasdiqlash bo'ladi)
- MVP bosqichida: status tekshirilmasdan ham WebApp ochiladi (chunki admin panel hali yo'q)
"""
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards.main_kb import webapp_reply_keyboard, webapp_open_keyboard
from app.config import settings
from app.services.user_service import get_or_create_user

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession):
    user, created = await get_or_create_user(
        session=session,
        telegram_id=message.from_user.id,
        full_name=message.from_user.full_name,
        username=message.from_user.username,
    )

    if created:
        text = (
            f"Assalomu alaykum, <b>{message.from_user.full_name}</b>! 👋\n\n"
            "Siz <b>Shafmet</b> tizimiga muvaffaqiyatli ro'yxatdan o'tdingiz.\n\n"
            "🔑 Tizimga kirish uchun login va parolingizni administratordan oling.\n\n"
            "Quyidagi tugma orqali ilovani ochishingiz mumkin 👇"
        )
        # Kelajakda: bu yerda barcha adminlarga "yangi foydalanuvchi ro'yxatdan o'tdi" xabari yuboriladi
        for admin_id in settings.admin_ids_list:
            try:
                await message.bot.send_message(
                    admin_id,
                    f"🆕 Yangi foydalanuvchi ro'yxatdan o'tdi:\n"
                    f"👤 {message.from_user.full_name}\n"
                    f"🆔 <code>{message.from_user.id}</code>\n"
                    f"@{message.from_user.username or '—'}",
                )
            except Exception:
                pass
    else:
        text = (
            f"Xush kelibsiz, <b>{message.from_user.full_name}</b>! 👋\n\n"
            "Ishingizni davom ettirish uchun ilovani oching 👇"
        )

    await message.answer(text, reply_markup=webapp_reply_keyboard())
    await message.answer(
        "Yoki shu yerdan to'g'ridan-to'g'ri oching:",
        reply_markup=webapp_open_keyboard(),
    )


@router.message(F.text == "🏠 Ilovani ochish")
async def open_webapp_text(message: Message):
    # Reply keyboard tugmasi web_app bilan kelganda Telegram avtomatik ochadi,
    # bu handler faqat fallback sifatida turadi.
    await message.answer("Ilovani pastdagi tugma orqali oching 👇", reply_markup=webapp_open_keyboard())
