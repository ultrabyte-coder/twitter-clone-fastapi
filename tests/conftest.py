import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.database import get_db
from app.main import app
from app.models.user import User as DBUser
from app.models.follower import Follower as DBFollower
from app.models.tweet import Tweet as DBTweet
from app.models.media import Media as DBMedia

# URL для тестовой базы данных SQLite
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

# Создаем движок для тестовой базы данных
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})

# Создаем сессию для тестовой базы данных
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db() -> Generator[Session, None, None]:
    """
    Переопределяет зависимость получения сессии базы данных для тестирования.

    Эта функция создает новую сессию базы данных для каждого теста и закрывает её после завершения теста.

    Yields:
        Session: Сессия базы данных для тестирования.
    """
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


# Переопределяем зависимость получения сессии базы данных в приложении для тестирования
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def cleanup_database() -> None:
    """
    Фикстура для очистки базы данных перед каждым тестом.

    Эта фикстура удаляет все записи из таблиц базы данных перед выполнением каждого теста, чтобы обеспечить чистую среду для тестирования.
    """
    db = TestingSessionLocal()
    db.query(DBUser).delete()
    db.query(DBTweet).delete()
    db.query(DBFollower).delete()
    db.query(DBMedia).delete()
    db.commit()


# Создаем тестовый клиент для приложения FastAPI
client = TestClient(app)
