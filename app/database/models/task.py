"""
Task (topshiriq) va TaskCompletion (bajarilgan topshiriq) modellari.
"""
import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.engine import Base


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    REJECTED = "rejected"


class Task(Base):
    """Topshiriq shabloni (manager/admin tomonidan yaratiladi, MVP'da random generatsiya qilinadi)."""
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    subtitle: Mapped[str] = mapped_column(String(255), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    icon: Mapped[str] = mapped_column(String(64), default="broom")  # frontend ikonka kodi
    bonus_amount: Mapped[float] = mapped_column(Float, default=5000.0)
    duration_hours: Mapped[float] = mapped_column(Float, default=1.0)
    deadline_time: Mapped[str] = mapped_column(String(16), default="15:00")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    completions: Mapped[list["TaskCompletion"]] = relationship(back_populates="task")


class TaskCompletion(Base):
    """Ishchining bitta topshiriqni bajarganligi haqidagi yozuv."""
    __tablename__ = "task_completions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id"), nullable=False, index=True)

    photo_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    status: Mapped[TaskStatus] = mapped_column(Enum(TaskStatus), default=TaskStatus.COMPLETED)
    bonus_given: Mapped[float] = mapped_column(Float, default=0.0)

    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="task_completions")
    task: Mapped["Task"] = relationship(back_populates="completions")
