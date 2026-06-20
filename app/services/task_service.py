"""
Task service - topshiriqlar bilan ishlash.
MVP bosqichida: tayyor shablonlar puldan tasodifiy tanlanadi (figma dizayndagi kabi).
Kelajakda: admin panel orqali manager/admin o'zi topshiriq yaratadi.
"""
import random

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import Task, TaskCompletion, TaskStatus
from app.services.balance_service import add_transaction
from app.database.models import TransactionType

# MVP uchun tayyor topshiriq shablonlari (figma dizayndagiga mos)
TASK_TEMPLATES = [
    {
        "title": "Tozalikga Rioya Qilish",
        "subtitle": "Hududiy tozalik",
        "description": "Hududiy tozalik rioya qilish va foto otchot qilish va pul ishlash.\nBiriktirilgan hududni artib chiqing!",
        "icon": "broom",
        "bonus_amount": 5000,
        "duration_hours": 1,
        "deadline_time": "15:00",
    },
    {
        "title": "Mahsulot Joylab Chiqish",
        "subtitle": "Polka Toldirish",
        "description": "Bo'sh polkalarni mahsulot bilan to'ldiring va tartibga soling.",
        "icon": "box",
        "bonus_amount": 5000,
        "duration_hours": 1,
        "deadline_time": "15:00",
    },
    {
        "title": "Vitrina Tozalash",
        "subtitle": "Ko'rgazma oynalari",
        "description": "Do'kon vitrinasini va ko'rgazma oynalarini tozalang.",
        "icon": "spray",
        "bonus_amount": 4000,
        "duration_hours": 1,
        "deadline_time": "16:00",
    },
    {
        "title": "Inventarizatsiya",
        "subtitle": "Mahsulotlarni sanash",
        "description": "Belgilangan bo'limdagi mahsulotlar sonini hisoblang va kiritmang.",
        "icon": "clipboard",
        "bonus_amount": 7000,
        "duration_hours": 2,
        "deadline_time": "17:00",
    },
]


async def seed_tasks_if_empty(session: AsyncSession):
    """Tasks jadvali bo'sh bo'lsa, shablonlardan dastlabki yozuvlarni yaratadi."""
    result = await session.execute(select(Task))
    existing = result.scalars().first()
    if existing:
        return

    for template in TASK_TEMPLATES:
        task = Task(**template)
        session.add(task)
    await session.commit()


async def get_random_tasks_for_today(session: AsyncSession, count: int = 2) -> list[Task]:
    """Bugungi kun uchun tasodifiy topshiriqlarni tanlaydi (MVP: doim shu jadvaldan random)."""
    result = await session.execute(select(Task))
    all_tasks = list(result.scalars().all())
    if not all_tasks:
        return []
    count = min(count, len(all_tasks))
    return random.sample(all_tasks, count)


async def get_task_by_id(session: AsyncSession, task_id: int) -> Task | None:
    return await session.get(Task, task_id)


async def complete_task(
    session: AsyncSession,
    user_id: int,
    task_id: int,
    photo_url: str,
) -> TaskCompletion:
    """
    Ishchi topshiriqni bajarganda chaqiriladi:
    1. TaskCompletion yozuvi yaratiladi (rasm bilan)
    2. Balansga avtomatik bonus qo'shiladi
    3. Notification yaratiladi (balance_service ichida)
    """
    task = await get_task_by_id(session, task_id)
    if not task:
        raise ValueError(f"Task {task_id} topilmadi")

    completion = TaskCompletion(
        user_id=user_id,
        task_id=task_id,
        photo_url=photo_url,
        status=TaskStatus.COMPLETED,
        bonus_given=task.bonus_amount,
    )
    session.add(completion)
    await session.commit()
    await session.refresh(completion)

    # Balansga bonus qo'shamiz
    await add_transaction(
        session=session,
        user_id=user_id,
        amount=task.bonus_amount,
        transaction_type=TransactionType.BONUS,
        reason=f"Topshiriq bajarildi: {task.title}",
    )

    return completion
