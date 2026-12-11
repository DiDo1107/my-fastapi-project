# FastAPI Microservices

Два микросервиса на базе FastAPI с хранением данных в SQLite:

* `todo_app` — ToDo-сервис (CRUD задач)
* `shorturl_app` — сервис сокращения ссылок с перенаправлением и статистикой

## Структура репозитория

```
fastapi-microservices/
├── todo_app/          # ToDo-сервис
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── shorturl_app/      # Сервис сокращения URL
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Требования

* Python 3.11+
* Docker (для запуска в контейнерах)

---

## 1. Локальный запуск (без Docker)

```bash
# ToDo-сервис (порт 8000)
cd todo_app
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000
```

```bash
# Сервис сокращения ссылок (порт 8001)
cd shorturl_app
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8001
```

Автоматическая документация: `http://127.0.0.1:8000/docs` и `http://127.0.0.1:8001/docs`.

> При локальном запуске файл базы создаётся по пути `/app/data` (или в папке, указанной в переменной окружения `DB_DIR`).

### Примеры проверки через curl (ToDo-сервис)

```bash
# Создать задачу
curl -X POST http://127.0.0.1:8000/items -H "Content-Type: application/json" \
  -d '{"title":"Изучить Docker","description":"Разобраться с томами","completed":false}'

# Список задач
curl http://127.0.0.1:8000/items

# Задача по ID
curl http://127.0.0.1:8000/items/1

# Обновить задачу
curl -X PUT http://127.0.0.1:8000/items/1 -H "Content-Type: application/json" \
  -d '{"title":"Изучить Docker","description":"Разобраться с томами","completed":true}'

# Удалить задачу
curl -X DELETE http://127.0.0.1:8000/items/1
```

### Примеры проверки через curl (Short URL)

```bash
# Создать короткую ссылку
curl -X POST http://127.0.0.1:8001/shorten -H "Content-Type: application/json" \
  -d '{"url":"https://example.com/very/long/link"}'

# Ответ будет примерно таким:
# {"short_id":"aBcDeFgH","short_url":"http://127.0.0.1:8001/aBcDeFgH","full_url":"https://example.com/very/long/link"}

# Переход по короткой ссылке (редирект)
curl -I http://127.0.0.1:8001/aBcDeFgH

# Статистика по ссылке
curl http://127.0.0.1:8001/stats/aBcDeFgH
```

---

## 2. Запуск через Docker (именованные тома)

Создай именованные тома и запусти контейнеры:

```bash
docker volume create todo_data
docker volume create shorturl_data

docker run -d -p 8000:80 -v todo_data:/app/data <твой_логин>/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data <твой_логин>/shorturl-service:latest
```

Или через `docker-compose`:

```bash
docker-compose up --build -d
```

После этого:
* ToDo-сервис: `http://localhost:8000` (документация `/docs`)
* Short URL: `http://localhost:8001` (документация `/docs`)

Данные SQLite лежат в именованных томах `todo_data` и `shorturl_data`, поэтому сохраняются после перезапуска контейнеров.

---

## 3. Сборка и публикация образов на Docker Hub

```bash
# Сборка
docker build -t <твой_логин>/todo-service:latest todo_app/
docker build -t <твой_логин>/shorturl-service:latest shorturl_app/

# Вход в Docker Hub
docker login

# Публикация
docker push <твой_логин>/todo-service:latest
docker push <твой_логин>/shorturl-service:latest
```

Затем образы можно запускать на любом хосте:

```bash
docker run -d -p 8000:80 -v todo_data:/app/data <твой_логин>/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data <твой_логин>/shorturl-service:latest
```

---

## 4. Загрузка кода на GitHub

```bash
git init
git add .
git commit -m "Initial commit: FastAPI microservices"
git branch -M main
git remote add origin https://github.com/<твой_логин>/my-fastapi-project.git
git push -u origin main
```

Создай публичный репозиторий `my-fastapi-project` на [github.com](https://github.com) заранее, а затем выполни команды выше.

## Проверочный чек-лист

- [x] ToDo-сервис на FastAPI с CRUD (`POST /items`, `GET /items`, `GET /items/{id}`, `PUT /items/{id}`, `DELETE /items/{id}`)
- [x] Сервис сокращения ссылок (`POST /shorten`, `GET /{short_id}`, `GET /stats/{short_id}`)
- [x] Хранение в SQLite, таблица создаётся автоматически при запуске
- [x] Dockerfile для каждого сервиса с `VOLUME /app/data` и `EXPOSE 80`
- [x] Автодокументация по адресу `/docs`
- [ ] Локальное тестирование через `curl` или Swagger UI (`/docs`)
- [ ] Исходный код в публичном репозитории на GitHub
- [ ] Образы собраны и опубликованы на Docker Hub