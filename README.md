# FastAPI Microservices: ToDo & Short URL

Два независимых FastAPI‑сервиса с хранением данных в SQLite и сборкой в Docker. Структура:

- `todo_app/` — CRUD для задач.
- `shorturl_app/` — сокращатель ссылок с редиректом и статистикой.

Оба сервиса имеют авто‑документацию Swagger по адресу `/docs` и используют том `./data` для файла базы данных `app.db`.

## Локальный запуск (без Docker)

Требования: Python 3.11+, `pip`.

```bash
cd todo_app
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
# в другом терминале для shorturl
cd ../shorturl_app
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Проверка:
- ToDo: `POST http://localhost:8000/items`, `GET http://localhost:8000/items`, `/docs`.
- Short URL: `POST http://localhost:8001/shorten`, `GET http://localhost:8001/{short_id}` (редирект), `GET http://localhost:8001/stats/{short_id}`, `/docs`.

## Сборка и запуск в Docker

Создайте тома для долговременного хранения SQLite:
```bash
docker volume create todo_data
docker volume create shorturl_data
```

Сборка образов:
```bash
docker build -t <dockerhub_login>/todo-service:latest todo_app/
docker build -t <dockerhub_login>/shorturl-service:latest shorturl_app/
```

Запуск:
```bash
docker run -d -p 8000:80 -v todo_data:/app/data <dockerhub_login>/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data <dockerhub_login>/shorturl-service:latest
```

Проверка — те же эндпоинты, что и в локальном запуске.

## Публикация в Docker Hub

```bash
docker login
docker push <dockerhub_login>/todo-service:latest
docker push <dockerhub_login>/shorturl-service:latest
```

## GitHub

1. Инициализируйте репозиторий в корне (`FinalWork`), добавьте файлы.
2. Создайте публичный репозиторий на GitHub (например, `my-fastapi-project`).
3. Добавьте remote и запушьте: `git remote add origin <repo-url>` и `git push -u origin main`.

## Мини‑чеклист

- [x] Два FastAPI‑сервиса: ToDo и Short URL.
- [x] SQLite с авто‑созданием таблиц.
- [x] Dockerfile для каждого сервиса, том `/app/data`.
- [x] Проверка через `/docs` и curl/postman.
- [ ] Опубликовать репозиторий на GitHub.
- [ ] Собрать и запушить образы на Docker Hub.


