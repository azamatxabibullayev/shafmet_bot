from aiogram import Bot

_bot_instance: Bot | None = None


def set_bot_instance(bot: Bot):
    global _bot_instance
    _bot_instance = bot


async def notify_user(telegram_id: int, title: str, message: str):
    if _bot_instance is None:
        return
    try:
        await _bot_instance.send_message(telegram_id, f"<b>{title}</b>\n\n{message}")
    except Exception:
        pass
