if __name__ == "__main__":
    """
    Точка входа для запуска приложения FastAPI.

    Этот скрипт позволяет запустить приложение FastAPI с использованием сервера Uvicorn.
    """
    import uvicorn

    # Запускает приложение FastAPI с использованием Uvicorn.
    # Параметр `reload=True` позволяет автоматически перезагружать сервер при изменении кода.
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
