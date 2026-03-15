from datetime import datetime
from pydantic import BaseModel, Field, validator
from typing import List


class UserBase(BaseModel):
    """
    Базовая модель пользователя.

    Эта модель определяет основные поля и валидацию для пользователя.
    Используется как база для других моделей пользователя.

    Атрибуты:
        name (str): Имя пользователя. Должно содержать хотя бы одну букву и не более 255 символов.
    """

    name: str = Field(..., min_length=1, max_length=255, example="John Doe")
    """
    Имя пользователя.

    - `min_length=1`: Минимальная длина имени — 1 символ.
    - `max_length=255`: Максимальная длина имени — 255 символов.
    - `example="John Doe"`: Пример значения.
    """

    @validator("name")
    def name_must_contain_space(cls, v: str) -> str:
        """
        Валидатор для имени пользователя.

        Проверяет, что имя содержит хотя бы один пробел.

        Параметры:
            v (str): Значение имени для валидации.

        Возвращает:
            str: Значение имени, если оно прошло валидацию.

        Исключения:
            ValueError: Если имя не содержит пробел.
        """
        if " " not in v:
            raise ValueError("Name must contain a space")
        return v


class UserCreate(UserBase):
    """
    Модель для создания нового пользователя.

    Наследует поля и валидацию из `UserBase` и добавляет поле `api_key`.

    Атрибуты:
        api_key (str): API-ключ пользователя. Должен быть ровно 32 символа.
    """

    api_key: str = Field(
        ..., min_length=32, max_length=32, example="32characterslongapikey1234"
    )
    """
    API-ключ пользователя.

    - `min_length=32`: Минимальная длина ключа — 32 символа.
    - `max_length=32`: Максимальная длина ключа — 32 символа.
    - `example="32characterslongapikey1234"`: Пример значения.
    """


class User(UserBase):
    """
    Модель пользователя с дополнительными полями.

    Наследует поля и валидацию из `UserBase` и добавляет поле `id`.

    Атрибуты:
        id (int): Уникальный идентификатор пользователя.
    """

    id: int

    class Config:
        """
        Конфигурация модели.

        - `orm_mode = True`: Позволяет совместимость с ORM-моделями, такими как SQLAlchemy.
        """

        orm_mode = True


class MediaBase(BaseModel):
    """
    Базовая модель медиафайла.

    Определяет основные поля для медиафайла.

    Атрибуты:
        file_path (str): Путь к медиафайлу.
    """

    file_path: str


class MediaCreate(BaseModel):
    """
    Модель для создания нового медиафайла.

    Атрибуты:
        content (bytes): Содержимое медиафайла в виде байтов.
        filename (str): Имя медиафайла.
    """

    content: bytes
    filename: str


class Media(MediaBase):
    """
    Модель медиафайла с дополнительными полями.

    Наследует поля из `MediaBase` и добавляет поля `id` и `tweet_id`.

    Атрибуты:
        id (int): Уникальный идентификатор медиафайла.
        tweet_id (int): Идентификатор твита, к которому прикреплён медиафайл.
    """

    id: int
    tweet_id: int

    class Config:
        """
        Конфигурация модели.

        - `orm_mode = True`: Позволяет совместимость с ORM-моделями, такими как SQLAlchemy.
        """

        orm_mode = True


class TweetBase(BaseModel):
    """
    Базовая модель твита.

    Определяет основные поля для твита.

    Атрибуты:
        content (str): Содержимое твита. Должно быть от 1 до 280 символов.
    """

    content: str = Field(..., min_length=1, max_length=280, example="My first tweet!")
    """
    Содержимое твита.

    - `min_length=1`: Минимальная длина содержимого — 1 символ.
    - `max_length=280`: Максимальная длина содержимого — 280 символов.
    - `example="My first tweet!"`: Пример значения.
    """


class TweetCreate(TweetBase):
    """
    Модель для создания нового твита.

    Наследует поля и валидацию из `TweetBase`.
    """


class Tweet(TweetBase):
    """
    Модель твита с дополнительными полями.

    Наследует поля из `TweetBase` и добавляет поля `id`, `user_id`, `created_at` и `media`.

    Атрибуты:
        id (int): Уникальный идентификатор твита.
        user_id (int): Идентификатор пользователя, создавшего твит.
        created_at (datetime): Временная метка создания твита.
        media (List[Media]): Список медиафайлов, прикреплённых к твиту.
    """

    id: int
    user_id: int
    created_at: datetime
    media: List[Media] = []

    class Config:
        """
        Конфигурация модели.

        - `orm_mode = True`: Позволяет совместимость с ORM-моделями, такими как SQLAlchemy.
        """

        orm_mode = True


class Like(BaseModel):
    """
    Модель лайка.

    Определяет поля для лайка, который пользователь ставит твиту.

    Атрибуты:
        user_id (int): Идентификатор пользователя, поставившего лайк.
        tweet_id (int): Идентификатор твита, который был лайкнут.
    """

    user_id: int
    tweet_id: int

    class Config:
        """
        Конфигурация модели.

        - `orm_mode = True`: Позволяет совместимость с ORM-моделями, такими как SQLAlchemy.
        """

        orm_mode = True


class Follower(BaseModel):
    """
    Модель подписчика.

    Определяет поля для связи "подписчик" между пользователями.

    Атрибуты:
        user_id (int): Идентификатор пользователя, на которого подписываются.
        follower_id (int): Идентификатор пользователя, который подписывается.
    """

    user_id: int
    follower_id: int

    class Config:
        """
        Конфигурация модели.

        - `orm_mode = True`: Позволяет совместимость с ORM-моделями, такими как SQLAlchemy.
        """

        orm_mode = True
