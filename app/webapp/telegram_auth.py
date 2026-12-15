import hashlib
import hmac
from urllib.parse import parse_qsl

from app.config import settings


def validate_init_data(init_data: str) -> dict | None:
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
    return settings.DEBUG and init_data == "dev_mode_bypass"
