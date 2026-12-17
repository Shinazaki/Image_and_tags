# Image & Tags Backend

## Стек

- **Python** 3.13 + **FastAPI** + **Uvicorn**
- **PostgreSQL 16** (SQLAlchemy 2 async + `asyncpg`)
- **Redis 7** (хранение активных `refresh`-токенов по `jti`)
- **MinIO** (S3-совместимое хранилище изображений и аватарок)

---
## Быстрый запуск всего стека в Docker

### 1. Клонируйте репозиторий

```bash
git clone <URL_репозитория>
cd RAF_image_tags_backend
```

### 2. Создайте файл `.env.docker`

Скопируйте шаблон `.env.docker.example` в `.env.docker` и заполните секреты и SMTP-данные:

**Linux / macOS:**
```bash
cp .env.docker.example .env.docker
```

**Windows (PowerShell):**
```powershell
Copy-Item .env.docker.example .env.docker
```

Что обязательно поменять в `.env.docker`:
- `SECRET_KEY_EMAIL` и `SECRET_KEY_JWT` — задайте случайные строки длиной **от 32 символов**.
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` — данные вашей почты для отправки писем подтверждения регистрации.

> В `.env.docker` адреса сервисов уже настроены под внутреннюю сеть Docker (`postgres`, `redis`, `minio:9000`), а `MINIO_PUBLIC_URL=http://localhost:9000` — чтобы ссылки на картинки открывались из браузера.

### 3. Соберите и запустите контейнеры

```bash
docker compose up -d --build
```

### 4. Проверьте работу

- **Swagger UI (документация API):** http://localhost:8000/docs
- **MinIO Console (веб-интерфейс хранилища):** http://localhost:9001 (`minioadmin` / `minioadmin` по умолчанию)
- **PostgreSQL:** `localhost:5432` (`project` / `oppai`, БД `images_tag_db`)
- **Redis:** `localhost:6379`

---