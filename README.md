# SMM Assistant Telegram Bot

Telegram-бот с AI-моделью для начинающего SMM-специалиста. Помогает с Instagram Stories, Reels, визуальными preset ideas, монтажом, подбором шрифтов и идеями контента.
Проект также содержит Telegram Mini App: рабочий кабинет для Profile, Ideas, Story/Reel Builder и Links.

## Возможности

- Свободный диалог с AI-помощником.
- `/preset` — идеи визуального preset для Stories или короткого видео.
- `/fonts` — подбор font pairs под нишу, настроение и формат.
- `/reels` — hook, сценарий по кадрам, pacing, transitions и CTA.
- `/idea` — идеи контента для awareness, trust, selling и engagement.
- `/save` — сохранение полезной ссылки в базу данных.
- `/links` — список сохраненных ссылок с краткими описаниями.
- `/linkdelete` — удаление сохраненной ссылки по ID.
- `/reset` — очистка истории диалога.
- Mini App — интерфейс для профиля бренда, генерации идей, сценариев и библиотеки ссылок.

## Что понадобится

- Python 3.11+.
- Node.js 20+ для Mini App frontend.
- Telegram bot token от BotFather.
- OpenRouter API key.
- PostgreSQL для Railway production.

## Как получить Telegram bot token

- Открой Telegram и найди `@BotFather`.
- Отправь команду `/newbot`.
- Укажи имя и username бота.
- Скопируй token, который выдаст BotFather.

## Как заменить зеленый avatar бота

Telegram не поддерживает отдельные иконки для каждой команды в command menu. Кружок слева — это общий avatar бота, поэтому он меняется один раз для всего бота через BotFather.

- Открой `@BotFather`.
- Отправь `/setuserpic`.
- Выбери своего бота.
- Загрузи квадратную картинку, например SMM-иконку с камерой, Stories-frame, палитрой или буквой `S` в фирменном стиле.
- После обновления avatar может появиться в Telegram не сразу, иногда нужно перезапустить приложение.

## Как получить OpenRouter API key

- Зарегистрируйся на https://openrouter.ai/.
- Открой раздел API Keys.
- Создай новый ключ.
- Пополни баланс или выбери доступную модель согласно условиям OpenRouter.

## Локальный запуск

```bash
cd C:\Users\User\smm-telegram-bot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Открой `.env` и замени значения:

```env
TELEGRAM_BOT_TOKEN=token_from_botfather
OPENROUTER_API_KEY=key_from_openrouter
AI_MODEL=openai/gpt-4o-mini
DATABASE_URL=sqlite:///./data/app.db
MINI_APP_URL=
BACKEND_CORS_ORIGINS=*
DEV_TELEGRAM_USER_ID=0
RUN_BOT_POLLING=1
```

Запусти только Telegram-бота локально:

```bash
python bot.py
```

Запусти backend API вместе с Telegram polling:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

После запуска открой своего бота в Telegram и отправь `/start`.

## Локальный запуск Mini App

В отдельном терминале:

```bash
cd C:\Users\User\smm-telegram-bot\webapp
npm install
npm run dev
```

Для локального теста вне Telegram можно временно указать в `.env`:

```env
DEV_TELEGRAM_USER_ID=123456789
```

В production это значение должно быть `0`, потому что backend проверяет Telegram `initData`.

## Примеры запросов

```text
/fonts Подбери шрифты для beauty-эксперта в стиле luxury
```

```text
/preset Сделай preset для сторис кофейни: теплый уютный стиль, утренний контент
```

```text
/reels Нужен Reels для начинающего SMM про ошибки в оформлении сторис
```

```text
Собери серию из 5 Stories для эксперта по макияжу, цель — запись на консультацию
```

## Сохранение полезных ссылок

Сохранить ссылку с описанием:

```text
/save https://example.com полезный сервис для SMM-идей
```

Сохранить ссылку без описания:

```text
/save https://example.com
```

В этом случае бот попробует получить `title` и `description` со страницы автоматически.

Показать свои ссылки:

```text
/links
```

Удалить ссылку по ID:

```text
/linkdelete 3
```

Ссылки хранятся в PostgreSQL на Railway. Для локальной разработки без `DATABASE_URL` используется SQLite fallback `data/app.db`. У каждого Telegram user свой список.

## Mini App API

- `GET /health` — проверка backend.
- `GET /api/profile` — получить профиль бренда.
- `POST /api/profile` — сохранить профиль бренда.
- `POST /api/ideas` — сгенерировать идеи.
- `POST /api/story` — собрать Stories-сценарий.
- `POST /api/reel` — собрать Reels-сценарий.
- `GET /api/links` — список ссылок.
- `POST /api/links` — сохранить ссылку.
- `DELETE /api/links/{id}` — удалить ссылку.

## Docker запуск

Backend:

```bash
docker build -t smm-telegram-bot .
docker run --env-file .env smm-telegram-bot
```

Frontend:

```bash
cd webapp
docker build --build-arg VITE_API_BASE_URL=https://your-backend.up.railway.app -t smm-telegram-mini-app .
docker run -p 4173:4173 smm-telegram-mini-app
```

## Деплой

Самый простой вариант после локальной проверки — Railway или VPS.

Для Railway:

- Загрузи проект в GitHub.
- Создай PostgreSQL plugin.
- Создай backend service из корня репозитория.
- Создай frontend service из папки `webapp`.
- В backend service добавь переменные окружения из `.env`, включая `DATABASE_URL` от PostgreSQL и `MINI_APP_URL`.
- В frontend service добавь `VITE_API_BASE_URL=https://your-backend.up.railway.app`.
- Backend должен запускаться через root `Dockerfile`.
- Frontend должен запускаться через `webapp/Dockerfile`.

## BotFather для Mini App

После деплоя frontend:

- `/setdomain` — укажи домен Mini App frontend.
- `/setmenubutton` — добавь кнопку открытия Mini App.
- В `MINI_APP_URL` backend service укажи тот же frontend URL.

Для VPS:

- Установи Docker.
- Скопируй проект на сервер.
- Создай `.env`.
- Запусти контейнер через `docker run --env-file .env smm-telegram-bot`.

## Настройки

- `AI_MODEL` — модель OpenRouter, например `openai/gpt-4o-mini`.
- `MAX_HISTORY_MESSAGES` — сколько последних сообщений хранить в памяти на пользователя.
- `OPENROUTER_BASE_URL` — по умолчанию `https://openrouter.ai/api/v1`.
- `DATABASE_URL` — PostgreSQL URL от Railway.
- `MINI_APP_URL` — публичный URL Mini App.
- `BACKEND_CORS_ORIGINS` — URL frontend для CORS или `*` на раннем этапе.
- `RUN_BOT_POLLING` — `1`, если backend service должен также запускать Telegram polling.

История хранится только в памяти процесса. После перезапуска бота контекст диалога очищается.
