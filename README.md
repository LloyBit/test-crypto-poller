# Тестовое задание на позицию junior backend разработчика

## Launch

Запуск через Docker Compose:

```bash
docker-compose up -d
```

Приложение доступно на `http://localhost:8000`. API документация: `http://localhost:8000/docs`.

Сервисы:

- `app` - FastAPI приложение (порт 8000)
- `celery_worker` - обработчик фоновых задач
- `celery_beat` - планировщик периодических задач
- `postgres` - база данных (порт 5432)

## Description

Сервис для сбора и хранения цен криптовалют с биржи Deribit. Периодически опрашивает API Deribit для получения index price по BTC/USD и ETH/USD, сохраняет данные в PostgreSQL и предоставляет REST API для получения исторических данных.

API endpoints:

- `GET /api/v1/prices/` - все сохраненные данные по тикеру
- `GET /api/v1/prices/latest` - последняя цена по тикеру
- `GET /api/v1/prices/by-date` - цены за период

## Design decisions

1. **Архитектура**: Clean Architecture с разделением на слои application, infrastructure, presentation. Микросервисная структура: FastAPI для API, Celery для фоновых задач, PostgreSQL для хранения данных.

2. **Разделение ответственности**: Celery worker выполняет периодический опрос Deribit API (каждую минуту) и сохранение данных. FastAPI обрабатывает HTTP запросы и предоставляет доступ к данным через REST API.

3. **Dependency Injection**: Использование контейнеров (InfrastructureContainer, ServicesContainer) для управления зависимостями. Ленивая инициализация компонентов через property getters.

4. **Repository Pattern**: Абстракция доступа к данным через репозитории (PriceTickRepository), изоляция бизнес-логики от деталей реализации БД.

5. **Service Layer**: Бизнес-логика вынесена в сервисы (PriceService), работающие с репозиториями. Презентационный слой взаимодействует только с сервисами.

6. **Async I/O**: Использование aiohttp для асинхронных операций с внешними API, не улучшает производительность, имплементировано для демонстрационных целей.

7. **Database**: PostgreSQL с SQLAlchemy ORM. Миграции через Alembic. Индексы на (ticker, timestamp) для оптимизации запросов по тикерам и времени.

8. **Celery Broker**: Redis используется как broker и result backend для Celery.

9. **Middleware**: ExceptionMiddleware для централизованной обработки исключений, LoggingMiddleware для логирования запросов. Порядок middleware важен для корректной обработки ошибок.

10. **Configuration**: Pydantic Settings для управления конфигурацией через переменные окружения и .env файл. Типизированные настройки с валидацией.

11. **Database Connection Management**: DatabaseHelper управляет пулом соединений и транзакциями. Подключение инициализируется в lifespan FastAPI, закрывается при shutdown.
