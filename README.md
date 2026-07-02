# Сервис бронирования переговорных комнат

Веб-сервис для автоматизации бронирования переговорных комнат в коворкинге.

## Функциональность

- Регистрация и аутентификация пользователей с использованием JWT-токенов
- Две роли: сотрудник (`employee`) и администратор (`admin`)
- Просмотр списка всех комнат
- Просмотр доступности конкретной комнаты на дату
- Просмотр доступности всех комнат на дату единым запросом
- Создание бронирований для доступных временных слотов
- Отмена бронирований: сотрудники могут отменять только свои, администраторы — любые
- Просмотр своих бронирований

## Технологии

- Python 3.11+
- FastAPI
- SQLAlchemy 2.0
- PostgreSQL
- Poetry
- Pytest
- Docker и Docker Compose
- JWT

## Переменные окружения

Приложение использует настройки только из переменных окружения.
Для локального запуска скопируйте `.env.example` в `.env` и укажите параметры вашего локального PostgreSQL.

Пример `.env.example`:

```env
DATABASE_URL=postgresql+psycopg2://postgres:root@localhost:5432/booking_test
SECRET_KEY=I-want-to-get-a-job-in-it-plz123
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=booking
```

## Локальный запуск

### Требования

- Python 3.11+
- Poetry
- Локально установленный PostgreSQL

### 1. Установка зависимостей

```bash
poetry install
```

### 2. Подготовка окружения

```bash
cp .env.example .env
```

На Windows можно создать `.env` вручную на основе `.env.example`.

### 3. Убедитесь, что локальный PostgreSQL запущен

Пример локальной конфигурации:
- пользователь: `postgres`
- пароль: `root`
- база данных: `booking_test`

### 4. Запуск приложения

```bash
poetry run uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Сервис будет доступен по адресу:
- `http://127.0.0.1:8001`
- Swagger UI: `http://127.0.0.1:8001/docs`

## Запуск через Docker Compose

Этот режим поднимает полный стек приложения вместе с отдельным контейнером PostgreSQL.

```bash
docker compose up --build
```

После запуска сервис будет доступен по адресу:
- `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`

Остановка контейнеров:

```bash
docker compose down
```

Внутри Docker Compose приложение использует контейнерную БД по адресу `db:5432`, а не `localhost`.

## Тестовые данные

При первом запуске автоматически создаются:

### Комнаты
- Conference Room A
- Conference Room B
- Meeting Room 1

### Слоты
- 09:00-11:00
- 11:00-13:00
- 13:00-15:00
- 15:00-17:00
- 17:00-19:00

### Пользователь
- admin / admin123

## Примеры API

### Регистрация

```bash
curl -X POST "http://localhost:8000/auth/register" -H "Content-Type: application/json" -d '{"username":"john","password":"secret123","role":"employee"}'
```

### Получение токена

```bash
curl -X POST "http://localhost:8000/auth/token" -H "Content-Type: application/x-www-form-urlencoded" -d "username=john&password=secret123"
```

### Список комнат

```bash
curl "http://localhost:8000/rooms/"
```

### Доступность одной комнаты

```bash
curl "http://localhost:8000/rooms/1/availability?date=2024-01-20"
```

### Доступность всех комнат на дату

```bash
curl "http://localhost:8000/rooms/availability?date=2024-01-20"
```

### Создание бронирования

```bash
curl -X POST "http://localhost:8000/bookings/" -H "Authorization: Bearer YOUR_TOKEN" -H "Content-Type: application/json" -d '{"room_id":1,"slot_id":1,"date":"2024-01-20"}'
```

### Просмотр своих бронирований

```bash
curl "http://localhost:8000/bookings/" -H "Authorization: Bearer YOUR_TOKEN"
```

### Отмена бронирования

```bash
curl -X DELETE "http://localhost:8000/bookings/1" -H "Authorization: Bearer YOUR_TOKEN"
```

## Тесты

Юнит- и интеграционные тесты запускаются так:

```bash
poetry run pytest -v
```

Покрываются сценарии:
- регистрация и логин
- просмотр комнат и доступности
- просмотр доступности всех комнат на дату
- создание бронирования
- защита от двойного бронирования
- проверка прав на отмену бронирований

## Структура проекта

```text
meeting-room-booking/
├── app/
│   ├── models/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── init_db.py
│   └── main.py
├── tests/
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── poetry.lock
├── pyproject.toml
└── README.md
```
