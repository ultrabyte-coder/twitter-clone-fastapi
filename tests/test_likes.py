from app.models.user import User as DBUser
from app.models.tweet import Tweet as DBTweet
from .conftest import TestingSessionLocal, client


def test_like_tweet() -> None:
    """
    Тест для проверки функциональности лайка твита.

    Этот тест создает пользователя и твит, затем проверяет, что пользователь может поставить лайк твиту.
    """
    # Создаем пользователя
    user = DBUser(name="Test User", api_key="test_api_key")

    # Получаем сессию базы данных для тестирования
    db = TestingSessionLocal()

    # Добавляем пользователя в базу данных
    db.add(user)
    db.commit()
    db.refresh(user)

    # Создаем твит от имени пользователя
    tweet = DBTweet(content="Test content", user_id=user.id)
    db.add(tweet)
    db.commit()
    db.refresh(tweet)

    # Пользователь ставит лайк твиту
    response = client.post(
        f"/api/tweets/{tweet.id}/likes", headers={"api-key": "test_api_key"}
    )

    # Проверяем, что запрос успешен и лайк установлен
    assert response.status_code == 200
    assert response.json() == {"result": True}


def test_unlike_tweet() -> None:
    """
    Тест для проверки функциональности удаления лайка с твита.

    Этот тест создает пользователя и твит, затем проверяет, что пользователь может удалить свой лайк с твита.
    """
    # Создаем пользователя
    user = DBUser(name="Test User", api_key="test_api_key")

    # Получаем сессию базы данных для тестирования
    db = TestingSessionLocal()

    # Добавляем пользователя в базу данных
    db.add(user)
    db.commit()
    db.refresh(user)

    # Создаем твит от имени пользователя
    tweet = DBTweet(content="Test content", user_id=user.id)
    db.add(tweet)
    db.commit()
    db.refresh(tweet)

    # Сначала лайкаем, чтобы потом можно было удалить
    client.post(f"/api/tweets/{tweet.id}/likes", headers={"api-key": "test_api_key"})

    # Пользователь удаляет свой лайк с твита
    response = client.delete(
        f"/api/tweets/{tweet.id}/likes", headers={"api-key": "test_api_key"}
    )

    # Проверяем, что запрос успешен и лайк удален
    assert response.status_code == 200
    assert response.json() == {"result": True}
