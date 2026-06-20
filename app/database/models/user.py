"""
User modeli.
Uch xil rol: admin, manager, worker (ishchi).
"""
import enum
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.engine import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    WORKER = "worker"


class UserStatus(str, enum.Enum):
    PENDING = "pending"      # Ro'yxatdan o'tgan, admin tasdiqlamagan
    ACTIVE = "active"        # Faol ishchi
    BLOCKED = "blocked"      # Bloklangan


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True, nullable=False)

    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone_number: Mapped[str | None] = mapped_column(String(32), nullable=True)
    position: Mapped[str | None] = mapped_column(String(255), nullable=True, default="ichki do'kon ishchisi")

    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.WORKER, nullable=False)
    status: Mapped[UserStatus] = mapped_column(Enum(UserStatus), default=UserStatus.PENDING, nullable=False)

    # Admin panelga kirish uchun (faqat admin/manager rolida ishlatiladi)
    login: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)

    photo_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    face_id_photo_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    balance: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    attendances: Mapped[list["Attendance"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    task_completions: Mapped[list["TaskCompletion"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    transactions: Mapped[list["BalanceTransaction"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", foreign_keys="[BalanceTransaction.user_id]"
    )
    notifications: Mapped[list["Notification"]] = relationship(back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User {self.full_name} ({self.role})>"
