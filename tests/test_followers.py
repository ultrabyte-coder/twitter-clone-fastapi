from app.models.user import User as DBUser
from app.models.follower import Follower as DBFollower
from .conftest import TestingSessionLocal, client


def test_follow_user() -> None:
    """
    Тест для проверки функциональности подписки на пользователя.

    Этот тест создает двух пользователей и проверяет, что один пользователь может подписаться на другого.
    """
    # Создаем двух пользователей
    user1 = DBUser(name="User One", api_key="useroneapikey123456789012")
    user2 = DBUser(name="User Two", api_key="usertwoapikey123456789012")

    # Получаем сессию базы данных для тестирования
    db = TestingSessionLocal()

    # Добавляем пользователей в базу данных
    db.add(user1)
    db.add(user2)
    db.commit()
    db.refresh(user1)
    db.refresh(user2)

    # Пользователь 1 подписывается на пользователя 2
    response = client.post(
        f"/api/users/{user2.id}/follow", headers={"api-key": user1.api_key}
    )

    # Проверяем, что запрос успешен и подписка создана
    assert response.status_code == 201
    assert response.json()["result"] is True

    # Проверяем, что запись о подписке существует в базе данных
    follower = (
        db.query(DBFollower).filter_by(user_id=user2.id, follower_id=user1.id).first()
    )
    assert follower is not None


def test_unfollow_user() -> None:
    """
    Тест для проверки функциональности отписки от пользователя.

    Этот тест создает двух пользователей, один из которых подписан на другого, и проверяет, что можно отписаться.
    """
    # Создаем двух пользователей
    user1 = DBUser(name="User One", api_key="useroneapikey123456789012")
    user2 = DBUser(name="User Two", api_key="usertwoapikey123456789012")

    # Получаем сессию базы данных для тестирования
    db = TestingSessionLocal()

    # Добавляем пользователей в базу данных
    db.add(user1)
    db.add(user2)
    db.commit()

    # Создаем запись о подписке пользователя 1 на пользователя 2
    follower = DBFollower(user_id=user2.id, follower_id=user1.id)
    db.add(follower)
    db.commit()

    # Пользователь 1 отписывается от пользователя 2
    response = client.delete(
        f"/api/users/{user2.id}/follow", headers={"api-key": user1.api_key}
    )

    # Проверяем, что запрос успешен и подписка удалена
    assert response.status_code == 200
    assert response.json()["result"] is True

    # Проверяем, что запись о подписке больше не существует в базе данных
    follower = (
        db.query(DBFollower).filter_by(user_id=user2.id, follower_id=user1.id).first()
    )
    assert follower is None
