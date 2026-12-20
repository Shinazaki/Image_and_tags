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

Скопируйте шаблон `.env.docker.example` в `.env.docker` и заполните секреты и ключ Resend:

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
- `RESEND_API_KEY` и `RESEND_FROM` — API-ключ [Resend](https://resend.com) и адрес отправителя (подтверждённый домен) для отправки писем подтверждения регистрации.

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

## Локальный запуск (Python 3.13 на ПК + базы в Docker)

Удобно для разработки с автоперезагрузкой (`--reload`).

### 1. Поднимите только базы и хранилище

```bash
docker compose up -d postgres redis minio
```

### 2. Создайте виртуальное окружение и установите зависимости

**Windows (PowerShell):**
```powershell
py -3.13 -m venv back_end
back_end\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / macOS:**
```bash
python3.13 -m venv back_end
source back_end/bin/activate
pip install -r requirements.txt
```

### 3. Создайте файл `.env`

Скопируйте `.env.example` в `.env` (там адреса уже указаны как `localhost`):

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**
```bash
cp .env.example .env
```

Заполните в `.env`:
- `SECRET_KEY_EMAIL` и `SECRET_KEY_JWT` — случайные строки **от 32 символов**.
- `RESEND_API_KEY` и `RESEND_FROM` — ключ Resend и адрес отправителя.

### 4. Запустите бэкенд

```bash
cd src
uvicorn main:app --reload
```

Таблицы, расширение `pg_trgm` и индексы поиска создадутся автоматически при старте.

- **Swagger UI:** http://127.0.0.1:8000/docs
- **MinIO Console:** http://localhost:9001 (`minioadmin` / `minioadmin` по умолчанию)

---

## Запуск тестов

Тесты написаны на `pytest` и работают с фейковыми репозиториями и хранилищем из `tests/conftest.py`, поэтому **поднимать PostgreSQL, Redis и MinIO не нужно**. Путь к `src` уже настроен в `pytest.ini`.

Из корня репозитория (с активированным виртуальным окружением):

**Запустить все тесты:**
```bash
pytest -v
```

**Windows (PowerShell) без активации окружения:**
```powershell
back_end\Scripts\pytest.exe -v
```

**Запустить один файл с тестами:**
```bash
pytest tests/test_auth.py -v
pytest tests/test_post_auth.py -v
pytest tests/test_get_auth.py -v
pytest tests/test_posts.py -v
```

**Запустить конкретный тест:**
```bash
pytest tests/test_post_auth.py -k test_update_profile -v
```
