"""
Pydantic schemalar - API javoblari uchun.
"""
from datetime import datetime, date

from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    full_name: str
    position: str | None
    photo_url: str | None
    balance: float
    role: str

    model_config = {"from_attributes": True}


class TaskOut(BaseModel):
    id: int
    title: str
    subtitle: str | None
    description: str | None
    icon: str
    bonus_amount: float
    duration_hours: float
    deadline_time: str

    model_config = {"from_attributes": True}


class AttendanceOut(BaseModel):
    id: int
    work_date: date
    check_in_time: datetime | None
    check_out_time: datetime | None
    status: str

    model_config = {"from_attributes": True}


class CheckInRequest(BaseModel):
    photo_base64: str  # "data:image/jpeg;base64,...." formatida frontend'dan keladi


class TaskCompleteRequest(BaseModel):
    task_id: int
    photo_base64: str


class NotificationOut(BaseModel):
    id: int
    type: str
    title: str
    message: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TransactionOut(BaseModel):
    id: int
    type: str
    amount: float
    reason: str
    created_at: datetime

    model_config = {"from_attributes": True}


class MonthlySummaryOut(BaseModel):
    total_bonus: float
    total_penalty: float
    net_total: float
    transactions_count: int
    work_days: int
    off_days: int
