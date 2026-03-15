from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.media import Media as DBMedia
from app.models.tweet import Tweet as DBTweet
from app.models.user import User
from app.dependencies import get_current_user
import os
import uuid
from typing import Dict, Union

# Создаем маршрутизатор FastAPI с префиксом для всех маршрутов
router = APIRouter(prefix="/api/medias")

# Разрешенные типы контента для загрузки
ALLOWED_CONTENT_TYPES = ["image/jpeg", "image/png", "video/mp4"]

# Максимальный размер загружаемого файла в байтах (10 МБ)
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("", status_code=status.HTTP_201_CREATED)
async def upload_media(
    file: UploadFile = File(...),  # Загружаемый файл
    tweet_id: int = Form(
        ..., description="ID твита для привязки медиа"
    ),  # ID твита, к которому привязывается медиа
    db: Session = Depends(get_db),  # Сессия базы данных
    current_user: User = Depends(get_current_user),  # Текущий пользователь
) -> Dict[str, Union[bool, int]]:
    """
    Обработчик для загрузки медиафайлов.

    Этот маршрут позволяет пользователю загружать медиафайлы (изображения или видео) и привязывать их к определенному твиту.

    Args:
        file (UploadFile): Загружаемый файл.
        tweet_id (int): ID твита, к которому привязывается медиафайл.
        db (Session): Сессия базы данных.
        current_user (User): Текущий пользователь, выполняющий запрос.

    Returns:
        dict: Словарь с результатом операции и ID загруженного медиафайла.

    Raises:
        HTTPException(404): Если твит не найден или доступ запрещен.
        HTTPException(415): Если тип медиафайла не поддерживается.
        HTTPException(413): Если размер файла превышает допустимый лимит.
    """

    # Проверяем, существует ли твит и принадлежит ли он текущему пользователю
    tweet = (
        db.query(DBTweet)
        .filter(DBTweet.id == tweet_id, DBTweet.user_id == current_user.id)
        .first()
    )

    if not tweet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tweet not found or access denied",
        )

    # Проверяем тип загружаемого файла
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported media type. Allowed types: {', '.join(ALLOWED_CONTENT_TYPES)}",
        )

    # Проверяем размер загружаемого файла
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max size: {MAX_FILE_SIZE // 1024 // 1024}MB",
        )

    # Создаем директорию для хранения медиафайлов, если она не существует
    os.makedirs("static/media", exist_ok=True)

    # Генерируем уникальное имя файла
    filename = f"{uuid.uuid4()}-{file.filename}"
    file_path = f"static/media/{filename}"

    # Сохраняем файл на диск
    with open(file_path, "wb") as buffer:
        content = await file.read()
        if not isinstance(content, bytes):
            raise TypeError("Expected bytes, got {}".format(type(content)))
        buffer.write(content)

    # Создаем запись в базе данных для загруженного медиафайла
    db_media = DBMedia(file_path=file_path, tweet_id=tweet_id)

    db.add(db_media)
    db.commit()
    db.refresh(db_media)

    # Возвращаем результат операции и ID загруженного медиафайла
    return {"result": True, "media_id": int(db_media.id)}
