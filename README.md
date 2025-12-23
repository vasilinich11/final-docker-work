# Итоговая домашняя работа по дисциплине "Разработка информационных систем"

## Как запускать сервисы в Docker

### Собираем образы
```bash
docker build -t <dockerhub_user>/todo-service:latest todo_app/
docker build -t <dockerhub_user>/shorturl-service:latest shorturl_app/
```

### Создаем тома
```bash
docker volume create todo_data
docker volume create shorturl_data
```

### Запускаем контейнеры образов с монтированием томов
```bash
docker run -d \
  --name todo_svc \
  -p 8000:80 \
  -v todo_data:/app/data \
  <dockerhub_user>/todo-service:latest

docker run -d \
  --name shorturl_svc \
  -p 8001:80 \
  -v shorturl_data:/app/data \
  <dockerhub_user>/shorturl-service:latest
```

### Проверка доступов к сервисам
* todo_app — 127.0.0.1:8000/docs
* shorturl_app — 127.0.0.1:8001/docs

## Как запускать сервисы нативно (на примере todo_app)

### Создаем и активируем venv
```bash
cd todo_app && python -m venv .venv && source ./venv/bin/activate
```

### Устанавливаем зависимости
```bash
pip install -r requirements.txt
```

### Запускаем
```bash
uvicorn main:app --reload --port 8000
```

## Образы размещены здесь:
https://hub.docker.com/u/vasilinich17
