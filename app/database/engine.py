"""
Database engine va session factory.
SQLAlchemy 2.0 (async) + asyncpg driver.
"""
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    """Barcha modellar uchun asosiy class."""
    pass


engine = create_async_engine(
    settings.database_url,
    echo=False,
    pool_pre_ping=True,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncSession:
    """FastAPI dependency va bot ichida ham ishlatish uchun session generator."""
    async with async_session_maker() as session:
        yield session


async def init_models():
    """Jadvallarni yaratish (dev/MVP uchun). Productionda Alembic ishlatiladi."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
