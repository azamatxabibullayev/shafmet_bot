"""
Balance service - balansni boshqarish (bonus +, jarima -) va oylik hisobotlar.
Bu eng muhim biznes-logika: ishchining balansiga pul qo'shish/ayirish va
oylik umumiy bonusni hisoblash shu yerda amalga oshadi.
"""
from datetime import datetime
from calendar import monthrange

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import (
    BalanceTransaction,
    TransactionType,
    Notification,
    NotificationType,
    User,
)


async def add_transaction(
    session: AsyncSession,
    user_id: int,
    amount: float,
    transaction_type: TransactionType,
    reason: str,
    created_by_id: int | None = None,
) -> BalanceTransaction:
    """
    Balansga bonus qo'shadi yoki jarima yozadi, balansni yangilaydi
    va notification yaratadi (keyin bot orqali yuboriladi).
    """
    user = await session.get(User, user_id)
    if not user:
        raise ValueError(f"User {user_id} topilmadi")

    amount = abs(amount)  # har doim musbat saqlanadi, ishora `type` orqali aniqlanadi

    transaction = BalanceTransaction(
        user_id=user_id,
        type=transaction_type,
        amount=amount,
        reason=reason,
        created_by_id=created_by_id,
    )
    session.add(transaction)

    if transaction_type == TransactionType.BONUS:
        user.balance += amount
        notif_title = "🎁 Bonus qo'shildi!"
        notif_message = f"Sizning balansingizga +{amount:,.0f} so'm qo'shildi.\nSabab: {reason}"
        notif_type = NotificationType.BONUS
    else:
        user.balance -= amount
        notif_title = "⚠️ Jarima qo'llanildi"
        notif_message = f"Sizning balansingizdan -{amount:,.0f} so'm ayrildi.\nSabab: {reason}"
        notif_type = NotificationType.PENALTY

    notification = Notification(
        user_id=user_id,
        type=notif_type,
        title=notif_title,
        message=notif_message,
    )
    session.add(notification)

    await session.commit()
    await session.refresh(transaction)
    return transaction


async def get_user_balance(session: AsyncSession, user_id: int) -> float:
    user = await session.get(User, user_id)
    return user.balance if user else 0.0


async def get_monthly_bonus_total(session: AsyncSession, user_id: int, year: int, month: int) -> dict:
    """
    Berilgan oy uchun jami bonus, jami jarima va sof summani hisoblaydi.
    Profil sahifasidagi "bu oy qancha bonus oldim" statistikasi shu yerdan keladi.
    """
    start = datetime(year, month, 1)
    last_day = monthrange(year, month)[1]
    end = datetime(year, month, last_day, 23, 59, 59)

    result = await session.execute(
        select(BalanceTransaction).where(
            BalanceTransaction.user_id == user_id,
            BalanceTransaction.created_at >= start,
            BalanceTransaction.created_at <= end,
        )
    )
    transactions = result.scalars().all()

    total_bonus = sum(t.amount for t in transactions if t.type == TransactionType.BONUS)
    total_penalty = sum(t.amount for t in transactions if t.type == TransactionType.PENALTY)

    return {
        "total_bonus": total_bonus,
        "total_penalty": total_penalty,
        "net_total": total_bonus - total_penalty,
        "transactions_count": len(transactions),
    }


async def get_user_transactions(session: AsyncSession, user_id: int, limit: int = 20) -> list[BalanceTransaction]:
    result = await session.execute(
        select(BalanceTransaction)
        .where(BalanceTransaction.user_id == user_id)
        .order_by(BalanceTransaction.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())
