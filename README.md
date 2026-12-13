# Книга вкуса

Первая часть курсовой работы — асинхронный API каталога рецептов. Рабочий API — `/api/v1`. Для защиты API нужны Python 3.12, установленная PostgreSQL и Swagger в браузере.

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
4. Запусти API. При первом запуске он сам создаст таблицы в базе, которую ты указал в `.env`.

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
   ```

Для интерфейса Swagger нужен интернет. Открой [Swagger](http://127.0.0.1:8001/api/v1/docs) и [проверку БД](http://127.0.0.1:8001/health). При запуске появится `reports/word_report.docx`. Чтобы добавить примеры рецептов, выполни в другом терминале `.\.venv\Scripts\python.exe -m scripts.seed`. Учебные логины и пароли — `admin / admin12345!` и `reader / reader12345!`.

При повторном запуске существующие данные сохраняются. `create_all()` создаёт недостающие таблицы. Для базы с несовместимой старой схемой используй отдельную пустую базу.

Фотографии загружаются через `POST /api/v1/media`. Папку для них приложение создаёт при запуске.

## Что показать преподавателю

| Шаг | Что открыть или сделать |
|---|---|
| 1. ORM и создание таблиц | Запустить API на пустой БД. Показать таблицы в pgAdmin и вызов `create_all()` в `app/db/database.py`. |
| 2. Маршруты FastAPI | Открыть `app/api/v1`. Показать маршрут, асинхронный контроллер и `AsyncSession` из `app/db`. |
| 3. Схемы | Открыть `app/schemas`. Отправить оценку 11 через Swagger и получить 422. |
| 4. Аутентификация и роли | Войти через `POST /api/v1/auth/login`, вставить `access_token` через Authorize, показать `/auth/me` и модерацию. |
| 5. Word и Excel | Открыть автоматически созданный отчёт и скачать карточку одного рецепта в DOCX и XLSX. |
| 6. Документация | Открыть итоговую [курсовую в Word](docs/Курсовая_Барболин.docx) и [диаграмму классов](docs/diagrams/all_classes.svg). |
| 7. Демонстрация | Прочитать рецепт без токена, оставить отзыв как reader, одобрить как admin и снова прочитать публичные отзывы. |

В Swagger последний токен из Authorize применяется ко всем защищённым запросам. Для смены роли выполни новый вход и замени токен. Подробный сценарий есть в курсовой.

## Тесты

Создай отдельную базу `recipes_async_test`. Выполни в PowerShell, подставив свои реквизиты PostgreSQL:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:DATABASE_URL = "postgresql+asyncpg://recipes:recipes@127.0.0.1:5432/recipes_async_test"
.\.venv\Scripts\python.exe -m scripts.verify
Remove-Item Env:DATABASE_URL
```

Тесты сами создают недостающие таблицы в базе `recipes_async_test`. Команда сохраняет результат в `artifacts`.
