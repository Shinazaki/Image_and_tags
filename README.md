# Подслушано РАФ (Image & Tags)

Веб-приложение для публикации постов с изображениями и тегами, поиска по ленте (включая нечёткий поиск с опечатками) и управления профилем.

**Сайт:** https://shinazaki.tech  
**API:** https://api.shinazaki.tech/docs

---

## Структура репозитория

Код разделён по веткам:

| Ветка | Назначение |
| --- | --- |
| `main` | Общая информация о проекте и навигация по веткам |
| `backend` | Бэкенд на **FastAPI** (PostgreSQL, Redis, MinIO, Docker Compose, тесты на pytest) |
| `frontend` | Фронтенд на **React + TypeScript + Vite** |

> Прочие ветки (`auth`, `posts`, `data_base`, `api_test`, `likes`) — рабочие/архивные ветки отдельных фич.

---

## Как клонировать

Клонировать обе основные части в разные папки:

```bash
# Бэкенд
git clone -b backend https://github.com/Shinazaki/Image_and_tags.git backend

# Фронтенд
git clone -b frontend https://github.com/Shinazaki/Image_and_tags.git frontend
```

---

## Подробные инструкции

- Запуск бэкенда (локально и в Docker), переменные окружения и запуск тестов: см. `README.md` в ветке [`backend`](https://github.com/Shinazaki/Image_and_tags/tree/backend).
- Локальный запуск фронтенда, команды сборки и маршруты: см. `README.md` в ветке [`frontend`](https://github.com/Shinazaki/Image_and_tags/tree/frontend).

---
## Design (made by Shinazaki)
https://www.figma.com/design/EDNzjrQNhVEIzmuSJy12gN/RAF_images?node-id=0-1&t=mh5mzqn5eRBE1WXk-1
