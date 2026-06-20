"""
Attendance service - ishchining ishga kelish/ketishini boshqarish.
"""
from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import Attendance, AttendanceStatus


async def get_today_attendance(session: AsyncSession, user_id: int) -> Attendance | None:
    result = await session.execute(
        select(Attendance).where(
            Attendance.user_id == user_id,
            Attendance.work_date == date.today(),
        )
    )
    return result.scalar_one_or_none()


async def check_in(session: AsyncSession, user_id: int, photo_url: str | None = None) -> Attendance:
    """Ishchini ishga keldi deb belgilaydi (Face ID rasm bilan)."""
    existing = await get_today_attendance(session, user_id)
    if existing:
        return existing

    attendance = Attendance(
        user_id=user_id,
        work_date=date.today(),
        check_in_time=datetime.now(),
        check_in_photo_url=photo_url,
        is_inside_shop=True,  # MVP bosqichida geolokatsiya tekshirilmaydi
        status=AttendanceStatus.CHECKED_IN,
    )
    session.add(attendance)
    await session.commit()
    await session.refresh(attendance)
    return attendance


async def check_out(session: AsyncSession, user_id: int, photo_url: str | None = None) -> Attendance | None:
    """Ishchini ishdan ketdi deb belgilaydi."""
    attendance = await get_today_attendance(session, user_id)
    if not attendance:
        return None

    attendance.check_out_time = datetime.now()
    attendance.check_out_photo_url = photo_url
    attendance.status = AttendanceStatus.CHECKED_OUT
    await session.commit()
    await session.refresh(attendance)
    return attendance


async def get_month_attendances(session: AsyncSession, user_id: int, year: int, month: int) -> list[Attendance]:
    result = await session.execute(
        select(Attendance).where(
            Attendance.user_id == user_id,
            Attendance.work_date >= date(year, month, 1),
            Attendance.work_date < date(year, month + 1, 1) if month < 12 else date(year + 1, 1, 1),
        )
    )
    return list(result.scalars().all())
