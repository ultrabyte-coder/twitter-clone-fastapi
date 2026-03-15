import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, Response
import os
from app.database import engine
from app.models import user, tweet, like, follower
from app.models.media import Media
from typing import Callable, Awaitable
from app.routers import tweets, users, likes, followers, media as media_router

# Настройка логирования
logging.basicConfig(level=logging.DEBUG)
"""
Настройка базового уровня логирования на DEBUG.

Это позволяет выводить отладочные сообщения в консоль для отслеживания работы приложения.
"""

app = FastAPI(
    title="Twitter Clone API",
    description="API for a Twitter-like application built with FastAPI.",
    version="1.0.0",
)
"""
Создание экземпляра FastAPI приложения.

- `title`: Название API.
- `description`: Описание API.
- `version`: Версия API.
"""

# Middleware для CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
"""
Добавление middleware для обработки CORS.

- `allow_origins=["*"]`: Разрешает запросы с любых источников.
- `allow_credentials=True`: Разрешает отправку учетных данных (cookies, заголовки авторизации).
- `allow_methods=["*"]`: Разрешает все HTTP-методы.
- `allow_headers=["*"]`: Разрешает все заголовки.
"""


# Middleware для логирования запросов
@app.middleware("http")
async def log_requests(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    """
    Middleware для логирования HTTP-запросов.

    Логирует каждый входящий запрос, включая метод и URL.

    Параметры:
        request (Request): Объект запроса FastAPI.
        call_next: Функция для передачи запроса дальше по цепочке middleware.

    Возвращает:
        Response: Ответ на запрос после обработки.
    """
    logging.debug(f"Request: {request.method} {request.url}")
    """
    Логирование входящего запроса.

    Выводит метод и URL запроса в отладочные логи.
    """
    response = await call_next(request)
    """
    Передача запроса дальше по цепочке middleware.

    Ожидает завершения обработки запроса и получает ответ.
    """
    return response
    """
    Возвращает ответ клиенту.
    """


# Подключение API роутеров
app.include_router(users.router)
app.include_router(tweets.router)
app.include_router(likes.router)
app.include_router(followers.router)
app.include_router(media_router.router)
"""
Подключение маршрутизаторов для различных частей API.

Каждый маршрутизатор обрабатывает запросы, связанные с определенной функциональностью:
- `users.router`: Обработка запросов, связанных с пользователями.
- `tweets.router`: Обработка запросов, связанных с твитами.
- `likes.router`: Обработка запросов, связанных с лайками.
- `followers.router`: Обработка запросов, связанных с подписчиками.
- `media_router.router`: Обработка запросов, связанных с медиафайлами.
"""

# Обслуживание статических файлов
app.mount("/css", StaticFiles(directory=os.path.join("frontend", "css")), name="css")
app.mount("/js", StaticFiles(directory=os.path.join("frontend", "js")), name="js")
app.mount("/favicon.ico", StaticFiles(directory="frontend"), name="favicon")


# Обработчик для фавикона
@app.get("/favicon.ico", include_in_schema=False)
async def get_favicon() -> FileResponse:
    return FileResponse(os.path.join("frontend", "favicon.ico"))


# Обслуживание index.html
@app.get("/", response_class=HTMLResponse)
async def read_index() -> str:
    with open(os.path.join("frontend", "index.html")) as f:
        return f.read()


"""
Обслуживание index.html.

При обращении к корневому маршруту возвращает содержимое файла index.html.
"""


@app.on_event("startup")
async def startup() -> None:
    """
    Функция, выполняемая при старте приложения.

    Создает все таблицы в базе данных, если они еще не существуют.
    """
    user.User.metadata.create_all(bind=engine)
    tweet.Tweet.metadata.create_all(bind=engine)
    like.Like.metadata.create_all(bind=engine)
    follower.Follower.metadata.create_all(bind=engine)
    Media.metadata.create_all(bind=engine)
    """
    Создание таблиц в базе данных.

    Использует метаданные моделей для создания таблиц, если они еще не существуют.
    """
