import os
import sys
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

# Добавляем родительский каталог в системный путь для импорта из пакета app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base
from app.models.user import User
from app.models.tweet import Tweet
from app.models.like import Like
from app.models.follower import Follower
from app.models.media import Media

# Загружаем конфигурацию из контекста Alembic
config = context.config

# Настраиваем логирование с использованием указанного в контексте Alembic файла конфигурации
fileConfig(config.config_file_name)

# Устанавливаем целевые метаданные на метаданные из класса Base в модуле app.database
target_metadata = Base.metadata

def run_migrations_offline():
    """
    Запускает миграции в режиме 'offline'.

    Эта функция настраивает контекст Alembic для выполнения миграций в режиме offline,
    где не устанавливается живое соединение с базой данных. Использует URL SQLAlchemy из
    конфигурации для генерации SQL-скриптов.

    Параметры:
    Нет

    Возвращает:
    Нет
    """
    # Получаем URL SQLAlchemy из конфигурации
    url = config.get_main_option("sqlalchemy.url")

    # Настраиваем контекст Alembic для выполнения миграций в режиме offline
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    # Запускаем миграции в рамках транзакции
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    """
    Запускает миграции в режиме 'online'.

    Эта функция настраивает контекст Alembic для выполнения миграций в режиме online,
    где устанавливается живое соединение с базой данных. Использует конфигурацию SQLAlchemy
    для создания движка и подключения к базе данных.

    Параметры:
    Нет

    Возвращает:
    Нет
    """
    # Создаем движок из конфигурации SQLAlchemy
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    # Подключаемся к базе данных
    with connectable.connect() as connection:
        # Настраиваем контекст Alembic для выполнения миграций в режиме online
        context.configure(
            connection=connection, 
            target_metadata=target_metadata
        )
        # Запускаем миграции в рамках транзакции
        with context.begin_transaction():
            context.run_migrations()

# Проверяем, работает ли Alembic в режиме offline, и вызываем соответствующую функцию
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
