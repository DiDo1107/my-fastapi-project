# Отчёт по проекту «FastAPI Microservices»

## 1. Описание проекта

Проект состоит из двух микросервисов на FastAPI с хранением данных в SQLite:

- **ToDo-сервис** — создание, просмотр, обновление и удаление задач.
- **Short URL-сервис** — создание коротких ссылок, перенаправление и просмотр статистики.

Для обоих сервисов подготовлены Docker-образы. SQLite-файлы размещаются в каталоге `/app/data`, который можно подключить к именованным Docker-томам.

## 2. Ссылки

| Компонент | Ссылка |
| --- | --- |
| GitHub-репозиторий | https://github.com/DiDo1107/my-fastapi-project |
| Образ ToDo-сервиса (Docker Hub) | https://hub.docker.com/r/paket01/todo-service |
| Образ Short URL-сервиса (Docker Hub) | https://hub.docker.com/r/paket01/shorturl-service |

## 3. Структура репозитория

```text
fastapi-microservices/
├── todo_app/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── shorturl_app/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 4. Запуск через Docker

Создать именованные тома и запустить опубликованные образы:

```bash
docker volume create todo_data
docker volume create shorturl_data

docker run -d -p 8000:80 -v todo_data:/app/data paket01/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data paket01/shorturl-service:latest
```

Либо собрать и запустить сервисы из исходного кода:

```bash
docker compose up --build -d
```

После запуска:

- ToDo API: http://127.0.0.1:8000
- Short URL API: http://127.0.0.1:8001
- Swagger UI ToDo: http://127.0.0.1:8000/docs
- Swagger UI Short URL: http://127.0.0.1:8001/docs

## 5. Результаты проверки

Проверка выполнена на запущенных Docker-контейнерах.

### ToDo-сервис

| Эндпоинт | Метод | Статус | Результат |
| --- | --- | --- | --- |
| `/items` | POST | 201 | Тестовая задача создана |
| `/items` | GET | 200 | Список задач получен |
| `/items/{item_id}` | GET | 200 | Тестовая задача получена |
| `/items/{item_id}` | PUT | 200 | Задача обновлена |
| `/items/{item_id}` | DELETE | 204 | Тестовая задача удалена |

### Short URL-сервис

| Эндпоинт | Метод | Статус | Результат |
| --- | --- | --- | --- |
| `/shorten` | POST | 200 | Короткая ссылка создана (`short_id: -rXZYHzO`) |
| `/{short_id}` | GET | 307 | Выполнено перенаправление на исходный URL |
| `/stats/{short_id}` | GET | 200 | Статистика ссылки получена |

Swagger UI для обоих сервисов вернул HTTP 200 и открылся в браузере.

## 6. Примечания

- Запрос `HEAD /{short_id}` (например, `curl -I`) возвращает `405 Method Not Allowed`. Для перенаправления реализован `GET /{short_id}`.
- В конфигурации запуска используются именованные тома для SQLite. Отдельная проверка сохранения данных после остановки и повторного запуска контейнеров не выполнялась.
