from app.models.user import User as DBUser
from app.models.tweet import Tweet as DBTweet
from .conftest import TestingSessionLocal, client


def test_create_tweet() -> None:
    """
    Тест для проверки функциональности создания твита.

    Этот тест создает пользователя и проверяет, что пользователь может создать твит.
    """
    # Создаем пользователя
    user = DBUser(name="Tweet User", api_key="tweetuserapikey123456789012")

    # Получаем сессию базы данных для тестирования
    db = TestingSessionLocal()

    # Добавляем пользователя в базу данных
    db.add(user)
    db.commit()
    db.refresh(user)

    # Создаем твит от имени пользователя
    response = client.post(
        "/api/tweets",
        json={"content": "This is a test tweet!"},
        headers={"api-key": user.api_key},
    )

    # Проверяем, что запрос успешен и твит создан
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "This is a test tweet!"
    assert "id" in data
    assert data["user_id"] == user.id


def test_read_tweets() -> None:
    """
    Тест для проверки функциональности чтения твитов.

    Этот тест создает пользователя и твит, затем проверяет, что пользователь может прочитать список твитов.
    """
    # Создаем пользователя
    user = DBUser(name="Tweet Reader", api_key="tweetreaderapikey123456789012")

    # Получаем сессию базы данных для тестирования
    db = TestingSessionLocal()

    # Добавляем пользователя в базу данных
    db.add(user)
    db.commit()
    db.refresh(user)

    # Создаем твит от имени пользователя
    tweet = DBTweet(content="This is another test tweet!", user_id=user.id)
    db.add(tweet)
    db.commit()
    db.refresh(tweet)

    # Читаем список твитов
    response = client.get("/api/tweets", headers={"api-key": user.api_key})

    # Проверяем, что запрос успешен и твиты возвращены
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert data[0]["content"] == "This is another test tweet!"


def test_delete_tweet() -> None:
    """
    Тест для проверки функциональности удаления твита.

    Этот тест создает пользователя и твит, затем проверяет, что пользователь может удалить твит.
    """
    # Создаем пользователя
    user = DBUser(name="Tweet Deleter", api_key="tweetdeleterapikey123456789012")

    # Получаем сессию базы данных для тестирования
    db = TestingSessionLocal()

    # Добавляем пользователя в базу данных
    db.add(user)
    db.commit()
    db.refresh(user)

    # Создаем твит от имени пользователя
    tweet = DBTweet(content="This tweet will be deleted", user_id=user.id)
    db.add(tweet)
    db.commit()
    db.refresh(tweet)

    # Удаляем твит
    response = client.delete(
        f"/api/tweets/{tweet.id}", headers={"api-key": user.api_key}
    )

    # Проверяем, что запрос успешен и твит удален
    assert response.status_code == 200
    assert response.json()["result"] is True

    # Проверяем, что твит больше не существует
    response = client.get(f"/api/tweets/{tweet.id}", headers={"api-key": user.api_key})
    assert response.status_code == 405
