# 🐦 Twitter Clone FastAPI

**Twitter-like Microblogging Service Backend**

Бэкенд-сервис для корпоративной системы микроблогов с базовым функционалом Twitter.

Проект включает REST API, интеграцию с PostgreSQL, документацию Swagger и готов к развертыванию через Docker Compose.

---

## 📌 Основные возможности

- ✅ Создание/удаление твитов с медиа-вложениями
- ❤️ Система лайков и подписок
- 📰 Персонализированная лента новостей
- 👤 Управление профилем пользователя
- 📸 Загрузка медиафайлов
- 📖 Полноценная Swagger-документация

---

## 🛠 Технологический стек

| Категория | Технология |
|-----------|------------|
| **Framework** | FastAPI |
| **База данных** | PostgreSQL |
| **Контейнеризация** | Docker + Docker Compose |
| **Документация** | Swagger/OpenAPI |
| **Тестирование** | pytest + pytest-cov |

---

## 🚀 Быстрый старт

### Предварительные требования

- Docker Engine 20.10+
- Docker Compose 2.0+

### Запуск приложения

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com/ultrabyte-coder/twitter-clone-fastapi
   cd twitter-clone-fastapi
   ```

2. **Запустите сервисы:**
   ```bash
   docker-compose up -d --build  # собрать контейнер
   docker-compose up -d          # запустить контейнер
   ```

3. **Приложение будет доступно:**
   - 🌐 Страница проекта: http://127.0.0.1:8000
   - 📖 Swagger UI: http://127.0.0.1:8000/docs
   - 🗄️ PGAdmin (опционально): http://127.0.0.1:5050

---

## 📌 API Endpoints Overview

| Метод | Endpoint | Описание |
|-------|----------|----------|
| 🟢 **POST** | `/api/tweets` | Создать новый твит с возможностью прикрепления медиа |
| 🔴 **DELETE** | `/api/tweets/{id}` | Удалить твит по ID (только свои твиты) |
| 🟢 **POST** | `/api/medias` | Загрузить медиафайл (автоматически вызывается фронтендом) |
| 🟡 **POST** | `/api/tweets/{id}/likes` | Добавить лайк к указанному твиту |
| 🔴 **DELETE** | `/api/tweets/{id}/likes` | Убрать лайк с твита |
| 🟢 **POST** | `/api/users/{id}/follow` | Подписаться на пользователя по ID |
| 🔴 **DELETE** | `/api/users/{id}/follow` | Отписаться от пользователя |
| 🔵 **GET** | `/api/tweets` | Получить персональную ленту (твиты фоловингов + сортировка по популярности) |
| 🔵 **GET** | `/api/users/me` | Просмотреть свой профиль (подписчики/подписки) |
| 🔵 **GET** | `/api/users/{id}` | Получить публичную информацию о любом пользователе |

---

## 📊 Тестирование

Запустите тесты с покрытием:

```bash
docker-compose exec app pytest --cov=app --cov-report=term-missing
```

### Пример вывода:

```
----------- coverage: platform linux, python 3.12.9-final-0 -----------
Name                  Stmts   Miss  Cover   Missing
---------------------------------------------------
app/__init__.py           0      0    100%   
app/database.py          23      7    100%   66-81
app/dependencies.py      11      2     82%   36-41
app/main.py              49      9     82%   111, 117-118, 135-140
app/models/follower.py   11      0    100%
app/models/like.py       11      0    100%
...
---------------------------------------------------
TOTAL                   362     46     87%
```

---

## 🖼 Примеры использования

### Создание твита

```bash
curl -X POST 'http://127.0.0.1:8000/api/tweets' \
  -H 'api-key: test-key' \
  -H 'Content-Type: application/json' \
  -d '{"tweet_data": "Hello World!", "tweet_media_ids": [1,2]}'
```

### Получение ленты

```bash
curl -X GET 'http://127.0.0.1:8000/api/tweets' \
  -H 'api-key: test-key'
```

---

## 🛑 Остановка приложения

```bash
docker-compose down -v
```

---

## 📄 Лицензия

| Параметр | Значение |
|----------|----------|
| **Автор** | Александр Колесников |
| **Версия** | 1.0.0 |
| **Лицензия** | MIT |

---

<div align="center">

**Twitter Clone API** — v1.0.0

*API for a Twitter-like microblogging service*

</div>
