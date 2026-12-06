# Книга вкуса

Учебное АРМ хранения рецептов. Рабочий API — `/api/v1`. Для защиты API нужны Python 3.12, установленная PostgreSQL и Swagger в браузере.

## Запуск API в Windows

1. Создай в pgAdmin базу `recipes_async`. Запомни имя пользователя и пароль PostgreSQL.
2. Из папки проекта выполни в PowerShell:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   notepad .env
   ```

3. В `.env` укажи своего пользователя, пароль и порт в `DATABASE_URL`. Обычно порт — 5432. Если в пароле есть символы `@`, `:` или `/`, их нужно закодировать для URL. В `JWT_SECRET` запиши случайную строку. Её можно получить командой `py -3.12 -c "import secrets; print(secrets.token_urlsafe(48))"`.
4. Выполни миграции, добавь учебные записи и запусти API:

   ```powershell
   .\.venv\Scripts\python.exe -m scripts.prepare_assets
   .\.venv\Scripts\python.exe -m alembic upgrade head
   .\.venv\Scripts\python.exe -m scripts.seed
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
   ```

Открой [Swagger](http://127.0.0.1:8001/api/v1/docs) и [проверку БД](http://127.0.0.1:8001/health). При запуске появится `reports/word_report.docx`. Учебные логины и пароли — `admin / admin12345!` и `reader / reader12345!`.

## Что показать преподавателю

| Шаг | Что открыть или сделать |
|---|---|
| 1. ORM и миграции | Открыть `app/models` и `migrations`. Применить миграции на пустой БД. |
| 2. Маршруты FastAPI | Открыть `app/api/v1`. Показать маршрут, асинхронный контроллер и `AsyncSession` из `app/db`. |
| 3. Схемы | Открыть `app/schemas`. Отправить оценку 11 через Swagger и получить 422. |
| 4. Аутентификация и роли | Войти через `POST /api/v1/auth/login`, вставить `access_token` через Authorize, показать `/auth/me` и модерацию. |
| 5. Word и Excel | Открыть автоматически созданный отчёт и скачать карточку одного рецепта в DOCX и XLSX. |
| 6. Документация | Открыть [ТЗ](docs/TECHNICAL_SPEC.md), [его копию в Word](docs/TZ_API.docx) и [диаграмму классов](docs/diagrams/all_classes.svg). |
| 7. Демонстрация | Прочитать рецепт без токена, оставить отзыв как reader, одобрить как admin и снова прочитать публичные отзывы. |

В защищённых запросах Swagger использует последний токен из Authorize. Чтобы сменить роль, выполни новый вход и замени токен. Подробный порядок действий — в [сценарии защиты](docs/DEMO.md).

## Тесты и Django

Тесты запускаются на отдельной PostgreSQL-базе с суффиксом `_test`. Команды и описание проверок — в [docs/TESTING.md](docs/TESTING.md).

Django относится к отдельному этапу задания. Для запуска сайта с работающим API выполни в другом терминале:

```powershell
.\.venv\Scripts\python.exe web/manage.py migrate
.\.venv\Scripts\python.exe web/manage.py runserver 127.0.0.1:8000
```

Сайт откроется по адресу [127.0.0.1:8000](http://127.0.0.1:8000).
