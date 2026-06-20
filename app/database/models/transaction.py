"""
BalanceTransaction modeli.
Ishchining balansiga qo'shilgan/ayrilgan har bir summa shu yerda saqlanadi
(bonus +5000, jarima -5000 kabi). Oylik bonus hisoblash shu jadval asosida bo'ladi.
"""
import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.engine import Base


class TransactionType(str, enum.Enum):
    BONUS = "bonus"      # ijobiy: + summasi (masalan topshiriq uchun)
    PENALTY = "penalty"  # salbiy: - summasi (jarima)


class BalanceTransaction(Base):
    __tablename__ = "balance_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    type: Mapped[TransactionType] = mapped_column(Enum(TransactionType), nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)  # har doim musbat son, type orqali +/- aniqlanadi
    reason: Mapped[str] = mapped_column(String(512), nullable=False)

    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)  # qaysi admin/manager berdi

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

    user: Mapped["User"] = relationship(back_populates="transactions", foreign_keys=[user_id])

    def __repr__(self) -> str:
        sign = "+" if self.type == TransactionType.BONUS else "-"
        return f"<Transaction {sign}{self.amount} user={self.user_id}>"
