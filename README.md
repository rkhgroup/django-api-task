# Tasks API (Django REST + JWT)

Простое API задач с регистрацией, JWT-авторизацией и CRUD.

## Стек
- Python 3.11+
- Django 5 + DRF
- SQLite (по умолчанию) или PostgreSQL (Docker Compose)
- JWT через `djangorestframework-simplejwt`
- Фильтрация по статусу и дате, пагинация

## Локальный запуск (без Docker)
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Сервер: http://127.0.0.1:8000

## Запуск в Docker
```bash
docker compose up --build
```
Приложение: http://localhost:8000

## Структура
```
config/                 # настройки Django
tasks/
  models.py             # модель Task
  serializers.py
  views.py              # Register/Login/Logout + CRUD задач
  urls.py               # маршруты API
  permissions.py
tests/                  # базовые API-тесты (DRF APITestCase)
```

## Аутентификация
Все эндпоинты, кроме регистрации и логина, требуют заголовок:
```
Authorization: Bearer <access>
```

## Эндпоинты и примеры
Базовый префикс: `/api/`

### Регистрация — `POST /api/auth/register/`
```json
{ "username": "alice", "password": "password123" }
```

### Логин — `POST /api/auth/login/`
```json
{ "username": "alice", "password": "password123" }
```
**Ответ:**
```json
{ "refresh": "<refresh>", "access": "<access>" }
```

### Обновить access — `POST /api/auth/refresh/`
```json
{ "refresh": "<refresh>" }
```

### Logout — `POST /api/auth/logout/` (с `Authorization`)
```json
{ "refresh": "<refresh>" }
```

### Создать задачу — `POST /api/tasks/`
```json
{ "title": "Buy milk", "description": "2L", "due_date": "2025-08-20", "status": "pending" }
```

### Список задач (пагинация + фильтры)
`GET /api/tasks/?status=pending&date_from=2025-08-01&date_to=2025-08-31`

### Детали — `GET /api/tasks/{id}/`
### Обновить — `PATCH /api/tasks/{id}/`  
Например:
```json
{ "status": "done" }
```

### Удалить — `DELETE /api/tasks/{id}/`

---

## GUI для API
В проект включён `task_api_gui.py` — это простой Tkinter-интерфейс для работы с API.

### Запуск GUI
```bash
python task_api_gui.py
```

В GUI можно:
- Зарегистрироваться / войти / выйти
- Создавать задачи
- Просматривать, фильтровать и удалять задачи
- Обновлять статус задач

---

## Автор
Проект разработан в учебных целях для демонстрации навыков работы с Django REST Framework, JWT и интеграции с графическим интерфейсом.
