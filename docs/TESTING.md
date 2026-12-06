# Проверка проекта

1. Создай отдельную базу `recipes_async_test` в PostgreSQL.
2. В PowerShell укажи URL тестовой базы и выполни команды:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
   .\.venv\Scripts\python.exe -m scripts.prepare_assets
   $env:DATABASE_URL = "postgresql+asyncpg://recipes:recipes@127.0.0.1:5432/recipes_async_test"
   .\.venv\Scripts\python.exe -m alembic upgrade head
   .\.venv\Scripts\python.exe -m alembic check
   .\.venv\Scripts\python.exe -m scripts.verify
   Remove-Item Env:DATABASE_URL
   ```

Подставь свои реквизиты PostgreSQL. Тестовые фикстуры создают записи внутри транзакции и откатывают изменения. Семь шагов ручной проверки есть в [DEMO.md](DEMO.md).

Тесты API проверяют валидацию и границы рейтинга, права гостя, пользователя и администратора, расчёты рецепта, модерацию, JWT, экспорт и ошибки PostgreSQL. Тест асинхронности проверяет, что цикл событий продолжает выполнять другую задачу во время ожидания SQL-запроса. Тесты сайта Django и расчётов также входят в общий прогон.

Протоколы pytest и покрытия появятся в `artifacts`. Файл `test_summary.json` содержит результаты прогона и контрольную сумму исходников.
