import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Session
from typing import Generator
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Получение URL базы данных из переменной окружения
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+psycopg2://fastuser:password@localhost:5432/twitter_clone_fastapi")
logger.info(f"DATABASE_URL из переменной окружения: {DATABASE_URL}")


class Base(DeclarativeBase):
    """
    Базовый класс для всех моделей SQLAlchemy в приложении.

    Все модели должны наследоваться от этого класса. Он предоставляет базовую функциональность
    для работы с ORM SQLAlchemy.
    """
    pass


# Создание движка SQLAlchemy для подключения к базе данных
engine = create_engine(DATABASE_URL)

"""
Движок SQLAlchemy, используемый для подключения к базе данных.

Этот движок создается с использованием URL базы данных, полученного из переменной окружения.
Он управляет подключением к базе данных и выполнением SQL-запросов.
"""

# Создание фабрики сессий SQLAlchemy
SessionLocal = sessionmaker[Session](autocommit=False, autoflush=False, bind=engine)
"""
Фабрика сессий SQLAlchemy.

Используется для создания новых сессий базы данных. Параметры:
- autocommit=False: Отключает автоматическую фиксацию транзакций.
- autoflush=False: Отключает автоматическую синхронизацию изменений в базе данных.
- bind=engine: Привязывает сессию к движку базы данных.
"""


def get_db() -> Generator[Session, None, None]:
    """
    Генератор для получения сессии базы данных.

    Этот генератор используется для управления жизненным циклом сессии базы данных.
    Он создает новую сессию при вызове и закрывает её после завершения работы.

    Yields:
        Session: Новая сессия базы данных.

    Usage:
        from sqlalchemy.orm import Session
        from your_module import get_db

        db: Session = next(get_db())
        # Выполнить операции с базой данных
        db.close()
    """
    db = SessionLocal()
    """
    Создание новой сессии базы данных.

    Использует фабрику сессий `SessionLocal` для создания новой сессии.
    """
    try:
        yield db
        """
        Возвращает сессию базы данных.

        Используется для выполнения операций с базой данных в контексте FastAPI.
        """
    finally:
        db.close()
        """
        Закрытие сессии базы данных.

        Гарантирует, что сессия будет закрыта после завершения операций,
        даже если произойдет ошибка.
        """
