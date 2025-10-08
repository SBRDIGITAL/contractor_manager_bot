from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import (
    BigInteger, Column, Text, Boolean, TIMESTAMP, ForeignKey, 
    func, Index, String, Integer, UniqueConstraint, Sequence,
)
from sqlalchemy.dialects.postgresql import ENUM as PgEnum, ARRAY

try:
    from internal.enums import (
        UserRoleEnum, AnnouncementStatusEnum
    )
except ModuleNotFoundError:
    from app.internal.enums import (
        UserRoleEnum, AnnouncementStatusEnum
    )


class Base(DeclarativeBase):
    pass


class User(Base):
    """
    ## Модель пользователя (администраторов и менеджеров).
    
    Attributes:
        id (int): Первичный ключ.
        telegram_id (int): Telegram ID пользователя (уникальный).
        role (UserRoleEnum): Роль пользователя (admin или manager).
        first_name (str): Имя пользователя.
        last_name (str): Фамилия пользователя.
        phone_number (str): Номер телефона.
        is_active (bool): Активен ли пользователь (по умолчанию True).
        created_at (datetime): Дата создания записи.
        updated_at (datetime): Дата обновления записи.
    """
    __tablename__ = 'users'
    
    id = Column(BigInteger,
        Sequence(
            name='users_id_seq',
            start=-9223372036854775808,
            increment=1
        ),
        primary_key=True,
        autoincrement=True
    )
    telegram_id = Column(BigInteger, nullable=False, unique=True)
    role = Column(
        PgEnum(
            UserRoleEnum,
            name='user_role_enum',
            create_type=True
        ),
        nullable=False
    )
    first_name = Column(String(500), nullable=False)
    last_name = Column(String(500), nullable=True)
    phone_number = Column(String(100), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index('idx_users_telegram_id', telegram_id),
        Index('idx_users_role', role),
        Index('idx_users_phone_number', phone_number),
    )


class Contractor(Base):
    """
    ## Модель организации-подрядчика.
    
    Attributes:
        id (int): Первичный ключ.
        name (str): Название организации.
        inn (str): ИНН организации (уникальный).
        work_types (list[int]): Массив идентификаторов типов работ (бекенд, фронтенд и т.д.).
        description (str): Описание деятельности организации.
        contact_email (str): Контактный email.
        contact_phone (str): Контактный телефон.
        is_active (bool): Активна ли организация (по умолчанию True).
        created_at (datetime): Дата создания записи.
        updated_at (datetime): Дата обновления записи.
    """
    __tablename__ = 'contractors'
    
    id = Column(BigInteger,
        Sequence(
            name='contractors_id_seq',
            start=-9223372036854775808,
            increment=1
        ),
        primary_key=True,
        autoincrement=True
    )
    name = Column(String(500), nullable=False)
    inn = Column(String(50), nullable=False, unique=True)
    work_types = Column(ARRAY(Integer), nullable=False)  # Массив идентификаторов типов работ
    description = Column(Text, nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(100), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index('idx_contractors_name', name),
        Index('idx_contractors_inn', inn),
        Index('idx_contractors_is_active', is_active),
    )


class Manager(Base):
    """
    ## Модель менеджера организации.
    
    Attributes:
        id (int): Первичный ключ.
        user_id (int): Ссылка на пользователя (FK users.id).
        contractor_id (int): Ссылка на организацию (FK contractors.id).
        position (str): Должность менеджера в организации.
        is_active (bool): Активен ли менеджер (по умолчанию True).
        created_at (datetime): Дата создания записи.
        updated_at (datetime): Дата обновления записи.
    """
    __tablename__ = 'managers'
    
    id = Column(BigInteger,
        Sequence(
            name='managers_id_seq',
            start=-9223372036854775808,
            increment=1
        ),
        primary_key=True,
        autoincrement=True
    )
    user_id = Column(BigInteger, ForeignKey('users.id'), nullable=False)
    contractor_id = Column(BigInteger, ForeignKey('contractors.id'), nullable=False)
    position = Column(String(255), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index('idx_managers_user_id', user_id),
        Index('idx_managers_contractor_id', contractor_id),
        Index('idx_managers_is_active', is_active),
        UniqueConstraint(
            'user_id', 'contractor_id', name='uq_managers_user_contractor'
        ),
    )


class OrderAnnouncement(Base):
    """
    ## Модель объявления о заказе.
    
    Attributes:
        id (int): Первичный ключ.
        created_by (int): Администратор, создавший анонс (FK users.id).
        title (str): Название заказа.
        description (str): Описание того, что нужно сделать.
        budget (int): Бюджет заказа.
        work_types (list[int]): Массив идентификаторов типов работ (для фильтрации).
        document_file_id (str): File ID документа в Telegram (опционально).
        document_file_name (str): Имя файла документа (опционально).
        status (AnnouncementStatusEnum): Статус анонса (draft, active, in_progress и т.д.).
        created_at (datetime): Дата создания записи.
        updated_at (datetime): Дата обновления записи.
        published_at (datetime): Дата публикации анонса.
    """
    __tablename__ = 'order_announcements'
    
    id = Column(BigInteger,
        Sequence(
            name='order_announcements_id_seq',
            start=-9223372036854775808,
            increment=1
        ),
        primary_key=True,
        autoincrement=True
    )
    created_by = Column(BigInteger, ForeignKey('users.id'), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    budget = Column(BigInteger, nullable=False)
    work_types = Column(ARRAY(Integer), nullable=False)  # Массив идентификаторов типов работ
    document_file_id = Column(Text, nullable=True)
    document_file_name = Column(String(500), nullable=True)
    status = Column(
        PgEnum(
            AnnouncementStatusEnum,
            name='announcement_status_enum',
            create_type=True
        ),
        nullable=False,
        default=AnnouncementStatusEnum.DRAFT
    )
    
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        nullable=False, server_default=func.now(), onupdate=func.now()
    )
    published_at = Column(
        TIMESTAMP(timezone=True), nullable=True
    )

    __table_args__ = (
        Index('idx_order_announcements_created_by', created_by),
        Index('idx_order_announcements_status', status),
        Index('idx_order_announcements_created_at', created_at),
        Index('idx_order_announcements_published_at', published_at),
    )


class AnnouncementResponse(Base):
    """
    ## Модель откликов на объявления о заказах.
    
    Таблица для хранения информации о том, какие организации
    готовы рассмотреть проект.
    
    Attributes:
        id (int): Первичный ключ.
        announcement_id (int): ID объявления (FK order_announcements.id).
        contractor_id (int): ID организации (FK contractors.id).
        manager_id (int): ID менеджера, откликнувшегося на заказ (FK managers.id).
        created_at (datetime): Дата отклика.
    """
    __tablename__ = 'announcement_responses'
    
    id = Column(BigInteger,
        Sequence(
            name='announcement_responses_id_seq',
            start=-9223372036854775808,
            increment=1
        ),
        primary_key=True,
        autoincrement=True
    )
    announcement_id = Column(
        BigInteger,
        ForeignKey('order_announcements.id'),
        nullable=False
    )
    contractor_id = Column(
        BigInteger,
        ForeignKey('contractors.id'),
        nullable=False
    )
    manager_id = Column(
        BigInteger,
        ForeignKey('managers.id'),
        nullable=False
    )
    
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index('idx_announcement_responses_announcement_id', announcement_id),
        Index('idx_announcement_responses_contractor_id', contractor_id),
        Index('idx_announcement_responses_manager_id', manager_id),
        UniqueConstraint(  # Ограничение уникальности по объявлению и подрядчику
            'announcement_id', 'contractor_id',
            name='uq_announcement_responses_announcement_contractor'
        ),
    )


# Объект метаданных для Alembic
metadata_obj = Base.metadata