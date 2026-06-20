"""
User service - foydalanuvchilar bilan bog'liq barcha biznes-logika.
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import User, UserRole, UserStatus


async def get_user_by_telegram_id(session: AsyncSession, telegram_id: int) -> User | None:
    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    return result.scalar_one_or_none()


async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
    result = await session.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def create_user(
    session: AsyncSession,
    telegram_id: int,
    full_name: str,
    username: str | None = None,
    role: UserRole = UserRole.WORKER,
) -> User:
    user = User(
        telegram_id=telegram_id,
        full_name=full_name,
        username=username,
        role=role,
        status=UserStatus.PENDING,
        position="ichki do'kon ishchisi",
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    full_name: str,
    username: str | None = None,
) -> tuple[User, bool]:
    """Foydalanuvchini topadi yoki yangi yaratadi. (user, created) qaytaradi."""
    user = await get_user_by_telegram_id(session, telegram_id)
    if user:
        return user, False
    user = await create_user(session, telegram_id, full_name, username)
    return user, True
