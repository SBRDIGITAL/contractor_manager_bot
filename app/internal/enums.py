from enum import Enum


class UserRoleEnum(str, Enum):
    """Роли пользователей в системе"""
    ADMIN = "admin"
    MANAGER = "manager"


class AnnouncementStatusEnum(str, Enum):
    """Статусы объявлений о заказах"""
    DRAFT = "draft"  # Черновик
    ACTIVE = "active"  # Активный (идет сбор заявок)
    IN_PROGRESS = "in_progress"  # В работе (заявки не принимаются)
    COMPLETED = "completed"  # Завершен
    CANCELLED = "cancelled"  # Отменен
