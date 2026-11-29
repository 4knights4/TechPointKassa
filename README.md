# Tech Point

Веб-система учёта копицентра Tech Point: касса, заказы, кассовые смены, начисления и отчёты.
Требования — в «Tech Point — Техническое задание.docx» в корне проекта, порядок работ — в
«Tech Point — Задания для Codex.md».

Текущее состояние: задание 01 (основа приложения). Бизнес-модули добавляются следующими заданиями.

## Стек и почему он выбран

- **Python 3.12+ и Django 5.2 (LTS)** — серверные страницы, готовые вход, сессии, хеширование
  паролей, защита CSRF, админка и встроенные миграции. Для кассы с деньгами, сменами и ролями
  важнее надёжная серверная логика, чем сложный фронтенд. Поддержка 5.2 LTS — до апреля 2028.
- **PostgreSQL 16** — транзакции и блокировки строк для одновременных оплат, возвратов и закрытия
  смены (ТХ-03). Суммы будут храниться целыми тиынами.
- **Адаптивная вёрстка** без сборки фронтенда: одна страница работает в браузере телефона и
  компьютера (ОБ-02).
- **pytest + pytest-django** для автотестов, **ruff** для проверки стиля, **gunicorn** для запуска
  на сервере.

## Структура

```
config/          настройки Django, адреса, точки входа WSGI/ASGI
apps/core/       стартовая страница и проверка состояния сервера
templates/       общий шаблон страниц
static/          стили
*.docx, *.md      исходное ТЗ и задания (в корне, на них ссылаются задания)
```

## Установка (локально)

Нужны Python 3.12 или новее и PostgreSQL 16 (свой или через Docker).

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                 # Windows: copy .env.example .env
```

В `.env` замените `SECRET_KEY` на случайную строку, например вывод команды:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

## Подготовка базы

Вариант А, через Docker:

```bash
docker compose up -d db
```

Вариант Б, своя PostgreSQL:

```bash
sudo -u postgres psql -c "CREATE USER techpoint WITH PASSWORD 'techpoint' CREATEDB;"
sudo -u postgres createdb -O techpoint techpoint
```

Право `CREATEDB` нужно, чтобы автотесты могли создать и удалить временную базу `techpoint_test`.
Адрес базы задаётся в `.env` переменной `DATABASE_URL`.

Применить миграции:

```bash
python manage.py migrate
```

## Запуск

```bash
python manage.py runserver
```

- Стартовая страница: http://127.0.0.1:8000/
- Проверка состояния: http://127.0.0.1:8000/health/
  - база доступна: `200 {"status": "ok", "database": "ok"}`
  - база недоступна: `503 {"status": "error", "database": "unavailable"}`

Ожидание соединения с базой ограничено `DB_CONNECT_TIMEOUT` секундами (по умолчанию 3).

## Проверки

```bash
python manage.py check               # проверка конфигурации Django
python manage.py makemigrations --check --dry-run   # нет забытых миграций
pytest                               # автотесты на чистой тестовой базе
ruff check . && ruff format --check .  # стиль кода
```

`pytest` каждый раз создаёт чистую базу `techpoint_test`, применяет на ней все миграции и удаляет её
после прогона.

## Рабочая среда

Для сервера: `DEBUG=False`, свой `SECRET_KEY`, `ALLOWED_HOSTS` и `CSRF_TRUSTED_ORIGINS` с адресом
сайта, доступ только по HTTPS через обратный прокси (НФ-01). Запуск:

```bash
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn config.wsgi:application --bind 127.0.0.1:8000
```

Развёртывание, резервные копии и восстановление описываются в задании 20.
