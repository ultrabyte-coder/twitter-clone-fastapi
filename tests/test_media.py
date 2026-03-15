from app.models.user import User as DBUser
from app.models.tweet import Tweet as DBTweet
from app.models.media import Media as DBMedia
from io import BytesIO
import base64
from .conftest import TestingSessionLocal, client


def test_upload_media() -> None:
    """
    Тест для проверки функциональности загрузки медиафайла.

    Этот тест создает пользователя и твит, затем проверяет, что пользователь может загрузить изображение и привязать его к твиту.
    """
    # Создаем пользователя
    user = DBUser(name="Media User", api_key="mediauserapikey123456789012")

    # Получаем сессию базы данных для тестирования
    db = TestingSessionLocal()

    # Добавляем пользователя в базу данных
    db.add(user)
    db.commit()
    db.refresh(user)

    # Создаем твит от имени пользователя
    tweet = DBTweet(content="This is a tweet with media!", user_id=user.id)
    db.add(tweet)
    db.commit()
    db.refresh(tweet)

    # Создаем временный файл изображения
    image_data = base64.b64decode(
        b"/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAMCAgMCAgMDAwMEAwMEBQgFBQQEBQoHBwYIDAoMDAsKCwsNDhIQDQ4RDgsLEBYQERMUFRUVDA8XGBYUGBIUFRT/2wBDAQMEBAUEBQkFBQkUDQsNFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBT/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAf/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFAEBAAAAAAAAAAAAAAAAAAAAAP/EABQRAQAAAAAAAAAAAAAAAAAAAAD/2gAMAwEAAhEDEQA/AL+AB//Z"
    )
    image_file = BytesIO(image_data)
    image_file.name = "test_image.jpg"

    # Загружаем изображение и привязываем его к твиту
    response = client.post(
        "/api/medias",
        files={"file": ("test_image.jpg", image_file, "image/jpeg")},
        data={"tweet_id": str(tweet.id)},
        headers={"api-key": user.api_key},
    )

    # Проверяем, что запрос успешен и медиафайл загружен
    assert response.status_code == 201
    data = response.json()
    assert data["result"] is True
    assert "media_id" in data

    # Проверяем, что запись о медиафайле существует в базе данных
    media = db.query(DBMedia).filter_by(id=data["media_id"]).first()
    assert media is not None
    assert media.tweet_id == tweet.id


def test_upload_invalid_media() -> None:
    """
    Тест для проверки обработки загрузки неподдерживаемого медиафайла.

    Этот тест создает пользователя и твит, затем проверяет, что система корректно обрабатывает попытку загрузки неподдерживаемого типа файла.
    """
    # Создаем пользователя
    user = DBUser(
        name="Invalid Media User", api_key="invalidmediauserapikey123456789012"
    )

    # Получаем сессию базы данных для тестирования
    db = TestingSessionLocal()

    # Добавляем пользователя в базу данных
    db.add(user)
    db.commit()
    db.refresh(user)

    # Создаем твит от имени пользователя
    tweet = DBTweet(
        content="This tweet should not accept invalid media!", user_id=user.id
    )
    db.add(tweet)
    db.commit()
    db.refresh(tweet)

    # Создаем временный текстовый файл
    text_data = b"Sample text content"
    text_file = BytesIO(text_data)
    text_file.name = "test_invalid.txt"

    # Пытаемся загрузить текстовый файл как медиафайл
    response = client.post(
        "/api/medias",
        files={"file": ("test_invalid.txt", text_file, "text/plain")},
        data={"tweet_id": str(tweet.id)},
        headers={"api-key": user.api_key},
    )

    # Проверяем, что запрос неуспешен из-за неподдерживаемого типа файла
    assert response.status_code == 415
