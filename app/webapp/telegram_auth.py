"""
Telegram WebApp initData tasdiqlash.
Telegram WebApp har bir so'rovga "initData" yuboradi, biz buni BOT_TOKEN bilan
HMAC-SHA256 orqali tekshiramiz - shu orqali so'rov haqiqatan Telegramdan
kelganini va foydalanuvchi ID'sini ishonchli olamiz.
Docs: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
"""
import hashlib
import hmac
from urllib.parse import parse_qsl

from app.config import settings


def validate_init_data(init_data: str) -> dict | None:
    """
    initData satrini tekshiradi va to'g'ri bo'lsa parsed dict qaytaradi,
    noto'g'ri bo'lsa None qaytaradi.
    """
    try:
        parsed = dict(parse_qsl(init_data, strict_parsing=True))
    except ValueError:
        return None

    if "hash" not in parsed:
        return None

    received_hash = parsed.pop("hash")

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))

    secret_key = hmac.new(b"WebAppData", settings.BOT_TOKEN.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        return None

    return parsed


def is_dev_mode_bypass(init_data: str) -> bool:
    """
    MVP/dev rejimida brauzerdan to'g'ridan-to'g'ri ochib test qilish uchun
    'dev_mode' so'zi bilan boshlansa tekshiruvni o'tkazib yuboradi.
    PRODUCTIONDA BU FUNKSIYA OLIB TASHLANISHI SHART!
    """
    return settings.DEBUG and init_data == "dev_mode_bypass"
