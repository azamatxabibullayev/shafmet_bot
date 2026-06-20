"""
WebApp API router.
Frontend (figma dizayn asosidagi HTML/JS) shu endpointlarga so'rov yuboradi.
"""
import random
from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.engine import get_session
from app.database.models import User
from app.services import attendance_service, balance_service, task_service
from app.services.notify_service import notify_user
from app.webapp.deps import get_current_user
from app.webapp.schemas import (
    AttendanceOut,
    CheckInRequest,
    MonthlySummaryOut,
    NotificationOut,
    TaskCompleteRequest,
    TaskOut,
    TransactionOut,
    UserOut,
)
from app.webapp.utils import save_base64_photo

router = APIRouter(prefix="/api", tags=["webapp"])


# ---------------------------------------------------------------------------
# PROFIL / FOYDALANUVCHI
# ---------------------------------------------------------------------------

@router.get("/me", response_model=UserOut)
async def get_me(user: User = Depends(get_current_user)):
    return user


# ---------------------------------------------------------------------------
# DAVOMAT (ishga kelish / ketish, Face ID)
# ---------------------------------------------------------------------------

@router.get("/attendance/today")
async def get_today_status(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    attendance = await attendance_service.get_today_attendance(session, user.id)
    if not attendance:
        return {"checked_in": False, "checked_out": False}
    return {
        "checked_in": attendance.check_in_time is not None,
        "checked_out": attendance.check_out_time is not None,
        "check_in_time": attendance.check_in_time,
        "check_out_time": attendance.check_out_time,
    }


@router.post("/attendance/check-in", response_model=AttendanceOut)
async def check_in(
    data: CheckInRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    photo_url = save_base64_photo(data.photo_base64, prefix=f"checkin_{user.id}")
    attendance = await attendance_service.check_in(session, user.id, photo_url)
    return attendance


@router.post("/attendance/check-out", response_model=AttendanceOut)
async def check_out(
    data: CheckInRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    photo_url = save_base64_photo(data.photo_base64, prefix=f"checkout_{user.id}")
    attendance = await attendance_service.check_out(session, user.id, photo_url)
    return attendance


# ---------------------------------------------------------------------------
# TOPSHIRIQLAR
# ---------------------------------------------------------------------------

@router.get("/tasks/today", response_model=list[TaskOut])
async def get_today_tasks(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    await task_service.seed_tasks_if_empty(session)
    tasks = await task_service.get_random_tasks_for_today(session, count=2)
    return tasks


@router.get("/tasks/{task_id}", response_model=TaskOut)
async def get_task_detail(
    task_id: int,
    session: AsyncSession = Depends(get_session),
):
    task = await task_service.get_task_by_id(session, task_id)
    return task


@router.post("/tasks/complete")
async def complete_task(
    data: TaskCompleteRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    photo_url = save_base64_photo(data.photo_base64, prefix=f"task_{user.id}")
    completion = await task_service.complete_task(session, user.id, data.task_id, photo_url)

    # Telegram orqali xabar yuboramiz
    task = await task_service.get_task_by_id(session, data.task_id)
    await notify_user(
        telegram_id=user.telegram_id,
        title="🎁 Bonus qo'shildi!",
        message=f"\"{task.title}\" topshirig'i uchun +{task.bonus_amount:,.0f} so'm balansingizga qo'shildi.",
    )

    return {
        "success": True,
        "bonus_amount": completion.bonus_given,
        "new_balance": user.balance,
    }


# ---------------------------------------------------------------------------
# ISH KUNLARI (KALENDAR)
# ---------------------------------------------------------------------------

@router.get("/calendar/{year}/{month}")
async def get_month_calendar(
    year: int,
    month: int,
    user: User = Depends(get_current_user),
):
    """
    MVP: figma dizayndagi kabi tasodifiy ish/dam kunlari generatsiya qilinadi.
    Kelajakda: haqiqiy Attendance jadvali asosida hisoblanadi.
    """
    import calendar as cal_module

    days_in_month = cal_module.monthrange(year, month)[1]
    today_day = date.today().day if (date.today().year == year and date.today().month == month) else 0

    # Tasodifiy dam kunlarini tanlaymiz (2 kun, MVP uchun)
    off_days = sorted(random.sample(range(1, days_in_month + 1), k=min(2, days_in_month)))

    days = []
    for day in range(1, days_in_month + 1):
        days.append({
            "day": day,
            "is_off": day in off_days,
            "is_today": day == today_day,
        })

    return {
        "year": year,
        "month": month,
        "work_days": days_in_month - len(off_days),
        "off_days": len(off_days),
        "days": days,
    }


# ---------------------------------------------------------------------------
# BALANS / BONUSLAR / TRANSAKSIYALAR
# ---------------------------------------------------------------------------

@router.get("/balance/summary", response_model=MonthlySummaryOut)
async def get_balance_summary(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    today = date.today()
    summary = await balance_service.get_monthly_bonus_total(session, user.id, today.year, today.month)
    return MonthlySummaryOut(
        total_bonus=summary["total_bonus"],
        total_penalty=summary["total_penalty"],
        net_total=summary["net_total"],
        transactions_count=summary["transactions_count"],
        work_days=22,   # MVP: statik qiymat, keyin haqiqiy hisoblanadi
        off_days=8,
    )


@router.get("/balance/transactions", response_model=list[TransactionOut])
async def get_transactions(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    transactions = await balance_service.get_user_transactions(session, user.id)
    return transactions


# ---------------------------------------------------------------------------
# BILDIRISHNOMALAR
# ---------------------------------------------------------------------------

@router.get("/notifications", response_model=list[NotificationOut])
async def get_notifications(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    from sqlalchemy import select
    from app.database.models import Notification

    result = await session.execute(
        select(Notification)
        .where(Notification.user_id == user.id)
        .order_by(Notification.created_at.desc())
        .limit(50)
    )
    return list(result.scalars().all())
