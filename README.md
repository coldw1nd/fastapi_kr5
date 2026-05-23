# FastAPI Task Manager

REST API для управления задачами и WebSocket-чат с разделением по комнатам. Архитектура построена на базе FastAPI с использованием внедрения зависимостей и ролевой модели.

## Локальный запуск

Создайте виртуальное окружение, установите зависимости и запустите сервер:

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger UI будет доступен по адресу: `http://localhost:8000/docs`

## Запуск через Docker

Для сборки и запуска контейнера используйте команду:

```bash
docker compose up --build
```

## Тестирование

Проект покрыт интеграционными тестами. Для их запуска выполните:

```bash
pytest
```