"""
Barcha modellarni bir joydan import qilish uchun.
Bu fayl Alembic va init_models() uchun ham muhim - barcha modellar
Base.metadata ga ro'yxatdan o'tishi kerak.
"""
from app.database.models.user import User, UserRole, UserStatus
from app.database.models.attendance import Attendance, AttendanceStatus
from app.database.models.task import Task, TaskCompletion, TaskStatus
from app.database.models.transaction import BalanceTransaction, TransactionType
from app.database.models.notification import Notification, NotificationType

__all__ = [
    "User", "UserRole", "UserStatus",
    "Attendance", "AttendanceStatus",
    "Task", "TaskCompletion", "TaskStatus",
    "BalanceTransaction", "TransactionType",
    "Notification", "NotificationType",
]
