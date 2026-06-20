"""
Attendance (davomat) modeli.
Ishchining har kunlik kelish/ketish vaqtini, Face ID rasmini saqlaydi.
"""
import enum
from datetime import datetime, date

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.engine import Base


class AttendanceStatus(str, enum.Enum):
    CHECKED_IN = "checked_in"
    CHECKED_OUT = "checked_out"


class Attendance(Base):
    __tablename__ = "attendances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    work_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False, index=True)

    check_in_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    check_out_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    check_in_photo_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    check_out_photo_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    # Kelajakda geolokatsiya tekshiruvi uchun tayyor maydonlar
    check_in_latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    check_in_longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_inside_shop: Mapped[bool] = mapped_column(Boolean, default=True)  # MVP: doim True

    status: Mapped[AttendanceStatus] = mapped_column(Enum(AttendanceStatus), default=AttendanceStatus.CHECKED_IN)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="attendances")

    def __repr__(self) -> str:
        return f"<Attendance user={self.user_id} date={self.work_date} status={self.status}>"
