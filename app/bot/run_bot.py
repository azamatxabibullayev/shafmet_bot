"""
Bot ishga tushirish nuqtasi.
Polling rejimida ishlaydi (MVP uchun eng oson va ishonchli usul).
"""
import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.bot.handlers import start
from app.bot.middlewares.db_middleware import DatabaseMiddleware
from app.config import settings
from app.database.engine import init_models
from app.services.notify_service import set_bot_instance

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


async def main():
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    # Database session middleware - har bir handlerga session beradi
    dp.message.middleware(DatabaseMiddleware())
    dp.callback_query.middleware(DatabaseMiddleware())

    # Handlerlarni ulash
    dp.include_router(start.router)

    # Notification servisi uchun bot instance'ni o'rnatamiz
    set_bot_instance(bot)

    # Jadvallarni yaratish (dev/MVP uchun; productionda Alembic ishlatiladi)
    await init_models()
    logger.info("Database jadvallari tayyor.")

    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("Shafmet bot ishga tushdi (polling rejimida)...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi.")
