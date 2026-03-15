from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas import Tweet as TweetSchema, TweetCreate
from app.models.tweet import Tweet as DBTweet
from app.models.media import Media as DBMedia
from app.models.like import Like as DBLike
from app.models.user import User
from app.dependencies import get_current_user
import logging

# Создаем маршрутизатор FastAPI с префиксом для всех маршрутов
router = APIRouter(prefix="/api/tweets")

# Настраиваем логгер для логирования ошибок
logger = logging.getLogger(__name__)


@router.post("", response_model=TweetSchema, status_code=status.HTTP_201_CREATED)
def create_tweet(
    tweet: TweetCreate,  # Данные для создания твита
    db: Session = Depends(get_db),  # Сессия базы данных
    current_user: User = Depends(get_current_user),  # Текущий пользователь
) -> TweetSchema:
    """
    Обработчик для создания нового твита.

    Этот маршрут позволяет пользователю создавать новый твит.

    Args:
        tweet (TweetCreate): Данные для создания твита.
        db (Session): Сессия базы данных.
        current_user (User): Текущий пользователь, выполняющий запрос.

    Returns:
        Tweet: Созданный твит.

    Raises:
        HTTPException(500): Если происходит ошибка при создании твита.
    """
    try:
        # Создаем новый твит в базе данных
        db_tweet = DBTweet(**tweet.dict(), user_id=current_user.id)
        db.add(db_tweet)
        db.commit()
        db.refresh(db_tweet)
        return TweetSchema.from_orm(db_tweet)
    except Exception as e:
        # Откатываем изменения в случае ошибки и логируем её
        db.rollback()
        logger.error(f"Error creating tweet: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create tweet",
        )


@router.get("", response_model=List[TweetSchema])
def read_tweets(
    skip: int = 0,  # Количество твитов для пропуска
    limit: int = 10,  # Максимальное количество твитов для возврата
    db: Session = Depends(get_db),  # Сессия базы данных
    current_user: User = Depends(get_current_user),  # Текущий пользователь
) -> List[TweetSchema]:
    """
    Обработчик для получения списка твитов.

    Этот маршрут позволяет пользователю получать список твитов с пагинацией.

    Args:
        skip (int): Количество твитов для пропуска.
        limit (int): Максимальное количество твитов для возврата.
        db (Session): Сессия базы данных.
        current_user (User): Текущий пользователь, выполняющий запрос.

    Returns:
        List[Tweet]: Список твитов.

    Raises:
        HTTPException(400): Если заданный лимит превышает 100.
    """
    if limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit cannot exceed 100",
        )

    # Получаем твиты с учетом пагинации
    tweets = db.query(DBTweet).offset(skip).limit(limit).all()
    return [TweetSchema.from_orm(tweet) for tweet in tweets]


@router.delete("/{tweet_id}")
def delete_tweet(
    tweet_id: int,  # ID твита для удаления
    db: Session = Depends(get_db),  # Сессия базы данных
    current_user: User = Depends(get_current_user),  # Текущий пользователь
) -> JSONResponse:
    """
    Обработчик для удаления твита.

    Этот маршрут позволяет пользователю удалять твит, а также связанные с ним лайки и медиафайлы.

    Args:
        tweet_id (int): ID твита для удаления.
        db (Session): Сессия базы данных.
        current_user (User): Текущий пользователь, выполняющий запрос.

    Returns:
        dict: Результат операции.

    Raises:
        HTTPException(404): Если твит не найден или доступ запрещен.
        HTTPException(500): Если происходит ошибка при удалении твита.
    """
    try:
        # Проверяем, существует ли твит и принадлежит ли он текущему пользователю
        tweet = (
            db.query(DBTweet)
            .filter(DBTweet.id == tweet_id, DBTweet.user_id == current_user.id)
            .first()
        )

        if not tweet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tweet not found or access denied"
            )

        # Удаляем лайки, связанные с твитом
        db.query(DBLike).filter(DBLike.tweet_id == tweet_id).delete()

        # Удаляем медиафайлы, связанные с твитом
        db.query(DBMedia).filter(DBMedia.tweet_id == tweet_id).delete()

        # Удаляем твит
        db.delete(tweet)
        db.commit()

        return JSONResponse(content={"result": True})

    except Exception as e:
        # Откатываем изменения в случае ошибки и логируем её
        db.rollback()
        logger.error(f"Delete error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error: {str(e)}"
        )
