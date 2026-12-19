# Cloud Lab 1 — FastAPI + PostgreSQL (Docker / AWS)

Навчальний проєкт для лабораторної роботи №1 з хмарних технологій: REST API на Python (FastAPI) із підключенням до бази даних PostgreSQL, запакований у Docker-контейнер.

## Публічна адреса
* **Локально (Docker Compose):**
  * API Health check: `http://localhost:8000/health`
  * Інтерактивна документація (Swagger UI): `http://localhost:8000/docs`
* **У хмарі (AWS):** *(сюди додаси публічну адресу після розгортання через Terraform — Завдання 2–4)*

## Опис застосунку
REST API для керування списком нотаток (`items`). При старті застосунок автоматично ініціалізує таблицю в PostgreSQL (з механізмом повторних спроб підключення) і бере рядок підключення зі змінної середовища `DATABASE_URL`.

### Основні ендпоінти:
* `GET /health` — перевірка стану сервісу та з'єднання з БД.
* `GET /items` — отримання списку всіх записів із БД.
* `POST /items` — створення нового запису (`{"title": "..."}`).

### Технологічний стек:
* **Backend:** Python 3.12, FastAPI, Uvicorn
* **БД:** PostgreSQL 16 (`psycopg2-binary`)
* **Контейнеризація:** Docker (`python:3.12.8-slim`, non-root користувач `appuser`), Docker Compose (volume `pgdata` для збереження даних)

## Структура проєкту
```text
cloud_lab1/
├── app/
│   ├── __init__.py       # Маркер пакета Python
│   └── main.py           # Код REST API на FastAPI
├── requirements.txt      # Залежності Python
├── Dockerfile            # Збірка образу застосунку (non-root, кешування шарів)
├── compose.yaml          # Локальний запуск API + PostgreSQL із volume
├── .dockerignore         # Виключення зайвих файлів із Docker-контексту
├── .gitignore            # Виключення секретів, .venv та файлів Terraform
└── README.md             # Опис проєкту для здачі