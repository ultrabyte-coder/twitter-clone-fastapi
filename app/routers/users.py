from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import User, UserCreate
from app.models.user import User as DBUser
from app.dependencies import get_current_user

# Создаем маршрутизатор FastAPI с префиксом для всех маршрутов
router = APIRouter(prefix="/api/users")


@router.post("", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(
    user: UserCreate,  # Данные для создания пользователя
    db: Session = Depends(get_db),  # Сессия базы данных
) -> User:
    """
    Обработчик для создания нового пользователя.

    Этот маршрут позволяет создавать нового пользователя с уникальным API ключом.

    Args:
        user (UserCreate): Данные для создания пользователя.
        db (Session): Сессия базы данных.

    Returns:
        User: Созданный пользователь.

    Raises:
        HTTPException(400): Если API ключ уже существует.
        HTTPException(500): Если происходит ошибка при создании пользователя.
    """
    # Проверяем уникальность API ключа
    existing_user = db.query(DBUser).filter(DBUser.api_key == user.api_key).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="API key already exists"
        )

    # Создаем нового пользователя
    new_user = DBUser(name=user.name, api_key=user.api_key)

    try:
        # Добавляем нового пользователя в базу данных
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception:
        # Откатываем изменения в случае ошибки
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating user",
        )

    return User.from_orm(new_user)


@router.get("/me", response_model=User)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    """
    Обработчик для получения информации о текущем пользователе.

    Этот маршрут возвращает информацию о текущем пользователе, выполняющем запрос.

    Args:
        current_user (User): Текущий пользователь, выполняющий запрос.

    Returns:
        User: Информация о текущем пользователе.
    """
    return current_user


@router.get("/{user_id}", response_model=User)
def get_user(
    user_id: int,  # ID пользователя для получения информации
    db: Session = Depends(get_db),  # Сессия базы данных
) -> User:
    """
    Обработчик для получения информации о пользователе по его ID.

    Этот маршрут позволяет получить информацию о пользователе по его уникальному ID.

    Args:
        user_id (int): ID пользователя для получения информации.
        db (Session): Сессия базы данных.

    Returns:
        User: Информация о пользователе.

    Raises:
        HTTPException(404): Если пользователь не найден.
    """
    # Получаем пользователя по ID
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return User.from_orm(user)
