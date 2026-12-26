# Expense Tracker API

Учебный проект: REST API для учёта расходов на FastAPI + PostgreSQL.

## Возможности
- Создание, просмотр, обновление и удаление расходов (CRUD)
- Фильтрация по категории
- Валидация суммы, даты и категории через Pydantic

## Запуск
1. Установить зависимости: `pip install -r requirements.txt`
2. Создать БД PostgreSQL (`expenses`) и таблицу `expenses`
3. Запустить сервер: `python -m uvicorn server:app --reload`
4. Открыть документацию: http://127.0.0.1:8000/docs