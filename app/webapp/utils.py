"""
Base64 formatdagi rasmni diskka saqlash uchun utility.
Kelajakda S3/CDN ga almashtirish mumkin, interfeys o'zgarmaydi.
"""
import base64
import uuid
from pathlib import Path

UPLOAD_DIR = Path(__file__).resolve().parent / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def save_base64_photo(photo_base64: str, prefix: str = "photo") -> str:
    """
    'data:image/jpeg;base64,xxxx' formatidagi satrni qabul qiladi,
    diskka saqlaydi va public URL path qaytaradi.
    """
    if "," in photo_base64:
        header, encoded = photo_base64.split(",", 1)
    else:
        encoded = photo_base64

    file_bytes = base64.b64decode(encoded)
    filename = f"{prefix}_{uuid.uuid4().hex}.jpg"
    filepath = UPLOAD_DIR / filename

    with open(filepath, "wb") as f:
        f.write(file_bytes)

    return f"/static/uploads/{filename}"
