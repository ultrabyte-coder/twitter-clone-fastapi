from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.follower import Follower as DBFollower
from app.models.user import User
from app.dependencies import get_current_user
from typing import Dict


# Создание маршрутизатора с префиксом /api/users
router = APIRouter(prefix="/api/users")
"""
Маршрутизатор FastAPI для обработки запросов, связанных с пользователями.

- `prefix="/api/users"`: Устанавливает префикс для всех маршрутов в этом маршрутизаторе.
"""


@router.post("/{user_id}/follow", status_code=status.HTTP_201_CREATED)
def follow_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, bool]:
    """
    Обработчик для подписки на пользователя.

    Этот обработчик позволяет текущему пользователю подписаться на другого пользователя.
    Если пользователь пытается подписаться на самого себя или уже подписан на пользователя,
    возвращается ошибка.

    Параметры:
        user_id (int): Идентификатор пользователя, на которого подписываются.
        db (Session): Сессия базы данных, используемая для выполнения запросов.
        current_user (User): Текущий аутентифицированный пользователь.

    Возвращает:
        dict: Сообщение об успешной подписке.

    Исключения:
        HTTPException: Возникает при попытке подписаться на самого себя или если пользователь не найден.
    """
    if user_id == current_user.id:
        """
        Проверка, что пользователь не пытается подписаться на самого себя.
        """
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot follow yourself"
        )
        """
        Исключение, возникающее при попытке подписаться на самого себя.
        """

    target_user = db.query(User).get(user_id)
    """
    Поиск пользователя, на которого пытаются подписаться.
    """
    if not target_user:
        """
        Проверка, что пользователь существует.
        """
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
        """
        Исключение, возникающее, если пользователь не найден.
        """

    existing_follow = (
        db.query(DBFollower)
        .filter_by(user_id=user_id, follower_id=current_user.id)
        .first()
    )
    """
    Проверка, что пользователь еще не подписан на целевого пользователя.
    """

    if existing_follow:
        """
        Проверка, что подписка еще не существует.
        """
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already following this user",
        )
        """
        Исключение, возникающее, если подписка уже существует.
        """

    new_follow = DBFollower(user_id=user_id, follower_id=current_user.id)
    """
    Создание новой записи подписки.
    """
    db.add(new_follow)
    db.commit()
    """
    Добавление новой подписки в базу данных и сохранение изменений.
    """
    return {"result": True}
    """
    Возвращает сообщение об успешной подписке.
    """


@router.delete("/{user_id}/follow")
def unfollow_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, bool]:
    """
    Обработчик для отписки от пользователя.

    Этот обработчик позволяет текущему пользователю отписаться от другого пользователя.
    Если подписка не найдена, возвращается ошибка.

    Параметры:
        user_id (int): Идентификатор пользователя, от которого отписываются.
        db (Session): Сессия базы данных, используемая для выполнения запросов.
        current_user (User): Текущий аутентифицированный пользователь.

    Возвращает:
        dict: Сообщение об успешной отписке.

    Исключения:
        HTTPException: Возникает, если подписка не найдена.
    """
    follow = (
        db.query(DBFollower)
        .filter_by(user_id=user_id, follower_id=current_user.id)
        .first()
    )
    """
    Поиск существующей подписки.
    """

    if not follow:
        """
        Проверка, что подписка существует.
        """
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Not following this user"
        )
        """
        Исключение, возникающее, если подписка не найдена.
        """

    db.delete(follow)
    db.commit()
    """
    Удаление подписки из базы данных и сохранение изменений.
    """
    return {"result": True}
    """
    Возвращает сообщение об успешной отписке.
    """
