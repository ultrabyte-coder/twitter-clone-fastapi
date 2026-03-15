from app.models.user import User as DBUser
from .conftest import TestingSessionLocal, client


def test_create_user() -> None:
    """
    Тест для проверки функциональности создания пользователя.

    Этот тест проверяет, что можно создать нового пользователя через API, и что данные пользователя корректно сохраняются в базе данных.
    """
    # Отправляем запрос на создание пользователя
    response = client.post("/api/users", json={"name": "John Doe", "api_key": "a" * 32})
    # Проверяем, что запрос успешен и пользователь создан
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert "api_key" not in data  # API ключ не должен возвращаться в ответе
    assert "id" in data

    # Проверяем, что пользователь сохранился в БД
    db = TestingSessionLocal()
    user = db.query(DBUser).filter_by(id=data["id"]).first()
    assert user is not None
    assert user.name == "John Doe"


def test_get_user() -> None:
    """
    Тест для проверки функциональности получения информации о пользователе.

    Этот тест создает пользователя в базе данных и проверяет, что его можно получить через API.
    """
    # Создаем пользователя в базе данных
    user = DBUser(name="Jane Doe", api_key="b" * 32)
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    db.refresh(user)

    # Отправляем запрос на получение информации о пользователе
    response = client.get(f"/api/users/{user.id}")

    # Проверяем, что запрос успешен и данные пользователя возвращены
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Jane Doe"
    assert "api_key" not in data  # API ключ не должен возвращаться в ответе
    assert data["id"] == user.id
