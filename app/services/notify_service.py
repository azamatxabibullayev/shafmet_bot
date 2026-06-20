"""
Telegram notification service.
Balansga bonus/jarima qo'shilganda foydalanuvchiga bot orqali xabar yuboradi.
Bu modul bot instance'ga muhtoj, shuning uchun bot.py da global qilib o'rnatiladi.
"""
from aiogram import Bot

_bot_instance: Bot | None = None


def set_bot_instance(bot: Bot):
    global _bot_instance
    _bot_instance = bot


async def notify_user(telegram_id: int, title: str, message: str):
    """Foydalanuvchiga Telegram orqali bildirishnoma yuboradi."""
    if _bot_instance is None:
        return
    try:
        await _bot_instance.send_message(telegram_id, f"<b>{title}</b>\n\n{message}")
    except Exception:
        # Foydalanuvchi botni bloklagan bo'lishi mumkin - xato chiqarmaymiz
        pass
