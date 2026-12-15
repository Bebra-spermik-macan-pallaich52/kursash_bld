# Книга вкуса

Асинхронный API для хранения рецептов. Рассчитывает стоимость блюда и время приготовления, переводит единицы измерения и формирует карточки рецептов в Word и Excel.

## Установка

Понадобятся Python 3.10 или новее и PostgreSQL. Если у вас уже установлен Python 3.10, 3.11 или 3.12, обновлять его не нужно. Команды выполняйте в PowerShell из папки проекта.

1. Создайте и активируйте виртуальное окружение.

   ```powershell
   python --version
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Установите зависимости и создайте файл настроек. pip сам подберёт версии библиотек в пределах диапазонов из `requirements.txt`. Копировать пример нужно только при первой установке.

   ```powershell
   python -m pip install -r requirements.txt
   Copy-Item .env.example .env
   notepad .env
   ```

3. В pgAdmin создайте пустую базу `recipes_async`. В файле `.env` укажите пользователя PostgreSQL, пароль и порт. Пример для локального сервера выглядит так.

   ```dotenv
   DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@127.0.0.1:5432/recipes_async
   JWT_SECRET=YOUR_RANDOM_SECRET
   ```

   Замените `YOUR_PASSWORD` своим паролем. В адресе подключения символы `@`, `:` и `/` в пароле записываются как `%40`, `%3A` и `%2F`. Для `JWT_SECRET` скопируйте результат команды и сохраните файл.

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

4. Для демонстрации можно загрузить примеры рецептов и учебные учётные записи в локальную базу.

   ```powershell
   python -m scripts.seed
   ```

5. Запустите приложение.

   ```powershell
   python -m uvicorn app.main:app --port 8001
   ```

При запуске API и при загрузке примеров `create_all()` создаёт недостающие таблицы. Существующие таблицы и их структура сохраняются. При старте API формируется отчёт `reports/word_report.docx`.

[Открыть Swagger](http://127.0.0.1:8001/api/v1/docs) · [Проверить подключение к БД](http://127.0.0.1:8001/health)

Для загрузки интерфейса Swagger нужен интернет. Чтобы остановить сервер, нажмите Ctrl+C.

## Структура проекта

```text
app/
├── main.py        Запуск приложения
├── api/v1/        Маршруты FastAPI
├── controllers/   Обработка запросов
├── models/        Таблицы SQLModel
├── schemas/       Проверка входных данных и формат ответов
├── db/            Подключение к PostgreSQL и сессии
└── core/          Настройки, безопасность, расчёты и отчёты
docs/              Курсовая работа, диаграммы и тестовая документация
scripts/           Загрузка примеров и запуск проверок
tests/             Автотесты
```

## Использование

1. В Swagger раскройте `GET /api/v1/recipes`, нажмите **Try it out → Execute** и скопируйте `id` рецепта. Без входа можно читать рецепты и скачивать их в DOCX и XLSX.
2. Выполните `POST /api/v1/auth/login`. После загрузки примеров доступны две учебные записи.

   | Роль | Логин | Пароль |
   |---|---|---|
   | Пользователь | `reader` | `reader12345!` |
   | Администратор | `admin` | `admin12345!` |

3. Скопируйте значение `access_token` без кавычек, нажмите **Authorize**, вставьте токен и подтвердите вход. Проверьте роль через `GET /api/v1/auth/me`.
4. Как пользователь отправьте `POST /api/v1/recipes/{oid}/reviews` с ID рецепта и телом `{"rating": 9, "text": "Вкусно"}`. До одобрения отзыв скрыт.
5. Войдите как администратор и замените токен в **Authorize**. В `GET /api/v1/moderation/reviews` найдите ID отзыва. Передайте его в `POST /api/v1/reviews/{oid}/moderate` с телом `{"status": "approved"}`. Проверьте отзыв в `GET /api/v1/recipes/{oid}/reviews`.

## Безопасность и сессии

Пароли хранятся в виде хешей Argon2. Токен доступа действует 30 минут. Сеанс обновления хранится в таблице `auth_sessions` и действует до 7 дней. При обновлении через `POST /api/v1/auth/refresh` прежний refresh-токен заменяется новым. Для выхода передайте текущий refresh-токен в `POST /api/v1/auth/logout`. Выданный access-токен действует до истечения срока.

Для запросов к PostgreSQL приложение открывает асинхронную сессию через `get_session()`. При ошибке транзакция откатывается. После запроса сессия закрывается.

## Тестирование

Создайте отдельную пустую базу `recipes_async_test`. В новом окне PowerShell из папки проекта выполните команды ниже, подставив свои данные PostgreSQL. Запускать сервер отдельно для тестов не требуется.

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
$env:DATABASE_URL = "postgresql+asyncpg://postgres:YOUR_PASSWORD@127.0.0.1:5432/recipes_async_test"
try { python -m scripts.verify } finally { Remove-Item Env:DATABASE_URL }
```

Результаты прогона откройте в `artifacts/tests.html`, покрытие кода — в `artifacts/coverage/index.html`.

[Карточки всех 139 тестов в Word](docs/Тестовая_документация.docx) · [Курсовая работа](docs/Курсовая_Барболин.docx) · [Диаграмма классов](docs/diagrams/all_classes.svg)

## Разработчик

Барболин Максим Олегович, ИП-41.
