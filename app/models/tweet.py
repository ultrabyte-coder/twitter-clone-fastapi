from sqlalchemy import Column, Integer, String, CheckConstraint, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from app.database import Base


class Tweet(Base):
    """
    Модель для представления твитов в системе.

    Эта модель описывает таблицу в базе данных, которая хранит информацию о твитах.
    Каждая запись в таблице представляет собой твит, созданный пользователем.

    Атрибуты:
        __tablename__ (str): Имя таблицы в базе данных.
        id (int): Уникальный идентификатор твита, первичный ключ.
        content (str): Содержимое твита.
        user_id (int): Идентификатор пользователя, создавшего твит.
        created_at (datetime): Временная метка создания твита.
    """

    __tablename__ = "tweets"
    __table_args__ = (
        CheckConstraint("LENGTH(content) <= 280", name="content_length_check"),
    )
    """
    Имя таблицы в базе данных.

    Таблица будет называться 'tweets' и хранить информацию о твитах, созданных пользователями.
    """

    id = Column(Integer, primary_key=True, index=True)
    """
    Уникальный идентификатор твита.

    Этот столбец является первичным ключом таблицы и автоматически индексируется для ускорения поиска.
    """

    content = Column(String(280), nullable=False)
    """
    Содержимое твита.

    Этот столбец хранит текст твита. Значение не может быть пустым (nullable=False).
    """

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    """
    Идентификатор пользователя, создавшего твит.

    Этот столбец является внешним ключом, ссылающимся на идентификатор пользователя в таблице 'users'.
    Значение не может быть пустым (nullable=False).
    """

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    """
    Временная метка создания твита.

    Этот столбец автоматически заполняется текущим временем на сервере при создании нового твита.
    Используется функция `func.now()` для получения текущего времени.
    """
