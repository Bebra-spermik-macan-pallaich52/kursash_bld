# Тест-кейсы API «Книга вкуса»

Номера соответствуют [подробным карточкам Word](Тестовая_документация.docx). Путь к файлу указан над каждой таблицей. В последнем столбце приведён идентификатор pytest внутри файла.

Для запуска одного теста в PowerShell укажите тестовую базу по [инструкции](../README.md#тестирование) и выполните, например, `python -m pytest "tests/api/test_api.py::test_rating_boundaries[10-201]" -q`.

Короткие пути начинаются с `/api/v1`, кроме `/health`. В фигурных скобках указан идентификатор записи. Прочерк в столбце фикстур означает, что тест не запрашивает фикстуры напрямую.

## Авторизация и рецепты

[`tests/api/test_api.py`](../tests/api/test_api.py)

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_001 | Вход и проверка прав | 1. Запросить GET /health и /auth/me с токеном, без него и с испорченным токеном.<br>2. Войти через POST /auth/login. Вызвать /auth/refresh с каждым типом токена.<br>3. Повторить вход с неверным паролем. Отправить две ошибочные регистрации.<br>4. Попробовать создать категорию через POST /categories. | База доступна, версия v1, роль user. Без авторизации и с неверными токенами — 401. Обновление по refresh — 200. Регистрация — 409 и 422. Создание категории — 403. | `client`<br>`member` | [`test_auth`](../tests/api/test_api.py#L14) |
| TC_API_002 | Ошибочные данные авторизации | 1. Сравнить пароль с некорректным хешем.<br>2. Вызвать decode_token для трёх JWT.<br>3. Сопоставить результаты с False и None. | verify_password вернёт False, все три вызова decode_token вернут None. | — | [`test_token_edges`](../tests/api/test_api.py#L71) |
| TC_API_003 | Время, расход муки и стоимость | 1. Сверить стоимость, время и унаследованное количество второго шага.<br>2. Вызвать GET /ingredients/{id}/convert для 2 и 0 ложек. Прочитать ингредиенты, единицы и категории.<br>3. Прочитать /ingredients/{id}/prices, добавить цену через POST и перечитать историю.<br>4. Получить рецепт повторно через GET /recipes/{id}. | Стоимость 10, время 30 минут. Две ложки и унаследованная часть дают по 50 г. Ноль отклонён с 422. После добавления цены в истории две записи, стоимость 20. | `client`<br>`admin`<br>`recipe`<br>`catalog` | [`test_calculations`](../tests/api/test_api.py#L88) |
| TC_API_004 | Полное и частичное обновление | 1. Отправить PUT /recipes/{id} с новым заголовком.<br>2. Изменить порции через PATCH того же ресурса.<br>3. Повторить PATCH с нулём и с неизвестным полем. | В ответах новое название и 3 порции. Две ошибки HTTP 422. | `client`<br>`admin`<br>`recipe`<br>`payload` | [`test_edit_recipe`](../tests/api/test_api.py#L135) |
| TC_API_005 | Цикл в этапах | Указать для шага 1 predecessors = [2]. Шаг 2 уже зависит от шага 1. Отправить POST /recipes. | API отклонит создание рецепта с кодом 422. | `client`<br>`admin`<br>`payload` | [`test_recipe_validation[cycle]`](../tests/api/test_api.py#L166) |
| TC_API_006 | Несуществующий этап | Задать шагу 1 predecessors = [999]. Отправить POST /recipes. | API отклонит создание рецепта с кодом 422. | `client`<br>`admin`<br>`payload` | [`test_recipe_validation[unknown_parent]`](../tests/api/test_api.py#L166) |
| TC_API_007 | Повтор категории | Дважды передать один ID в category_ids. Отправить POST /recipes. | API отклонит создание рецепта с кодом 422. | `client`<br>`admin`<br>`payload` | [`test_recipe_validation[duplicate_category]`](../tests/api/test_api.py#L166) |
| TC_API_008 | Повтор продукта в составе | Продублировать запись о 100 г муки в ingredients. Отправить POST /recipes. | API отклонит создание рецепта с кодом 422. | `client`<br>`admin`<br>`payload` | [`test_recipe_validation[duplicate_part]`](../tests/api/test_api.py#L166) |
| TC_API_009 | Превышение расхода | Указать на первом шаге 999 ложек муки вместо двух. Отправить POST /recipes. | API отклонит создание рецепта с кодом 422. | `client`<br>`admin`<br>`payload` | [`test_recipe_validation[too_much]`](../tests/api/test_api.py#L166) |
| TC_API_010 | Продукт вне состава | В первом шаге заменить ingredient_id на 999. Отправить POST /recipes. | API отклонит создание рецепта с кодом 422. | `client`<br>`admin`<br>`payload` | [`test_recipe_validation[unknown_part]`](../tests/api/test_api.py#L166) |
| TC_API_011 | Внешняя ссылка на фото | В photos передать https://example.com/x.jpg. Отправить POST /recipes. | API отклонит создание рецепта с кодом 422. | `client`<br>`admin`<br>`payload` | [`test_recipe_validation[photo]`](../tests/api/test_api.py#L166) |
| TC_API_012 | Повтор продукта на этапе | Продублировать запись о муке в steps[0].ingredients. Отправить POST /recipes. | API отклонит создание рецепта с кодом 422. | `client`<br>`admin`<br>`payload` | [`test_recipe_validation[duplicate_step_part]`](../tests/api/test_api.py#L166) |

## Оценки пользователей

[`tests/api/test_api.py`](../tests/api/test_api.py)

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_013 | Оценка −1 — ниже минимума | POST /recipes/{id}/reviews с телом `{"rating": -1, "text": "Хорошо"}`. | HTTP 422. Значение нарушает правило оценки. | `client`<br>`member`<br>`recipe` | [`test_rating_boundaries[-1-422]`](../tests/api/test_api.py#L202) |
| TC_API_014 | Оценка 0 — нижняя граница | POST /recipes/{id}/reviews с телом `{"rating": 0, "text": "Хорошо"}`. | HTTP 201 Created. Отзыв принят. | `client`<br>`member`<br>`recipe` | [`test_rating_boundaries[0-201]`](../tests/api/test_api.py#L202) |
| TC_API_015 | Оценка 1 — рядом с минимумом | POST /recipes/{id}/reviews с телом `{"rating": 1, "text": "Хорошо"}`. | HTTP 201 Created. Отзыв принят. | `client`<br>`member`<br>`recipe` | [`test_rating_boundaries[1-201]`](../tests/api/test_api.py#L202) |
| TC_API_016 | Оценка 9 — рядом с максимумом | POST /recipes/{id}/reviews с телом `{"rating": 9, "text": "Хорошо"}`. | HTTP 201 Created. Отзыв принят. | `client`<br>`member`<br>`recipe` | [`test_rating_boundaries[9-201]`](../tests/api/test_api.py#L202) |
| TC_API_017 | Оценка 10 — верхняя граница | POST /recipes/{id}/reviews с телом `{"rating": 10, "text": "Хорошо"}`. | HTTP 201 Created. Отзыв принят. | `client`<br>`member`<br>`recipe` | [`test_rating_boundaries[10-201]`](../tests/api/test_api.py#L202) |
| TC_API_018 | Оценка 11 — выше максимума | POST /recipes/{id}/reviews с телом `{"rating": 11, "text": "Хорошо"}`. | HTTP 422. Значение нарушает правило оценки. | `client`<br>`member`<br>`recipe` | [`test_rating_boundaries[11-422]`](../tests/api/test_api.py#L202) |
| TC_API_019 | Оценка 1,5 — дробное число | POST /recipes/{id}/reviews с телом `{"rating": 1.5, "text": "Хорошо"}`. | HTTP 422. Значение нарушает правило оценки. | `client`<br>`member`<br>`recipe` | [`test_rating_boundaries[1.5-422]`](../tests/api/test_api.py#L202) |
| TC_API_020 | Оценка «5» — строковый тип | POST /recipes/{id}/reviews с телом `{"rating": "5", "text": "Хорошо"}`. | HTTP 422. Значение нарушает правило оценки. | `client`<br>`member`<br>`recipe` | [`test_rating_boundaries[5-422]`](../tests/api/test_api.py#L202) |

## Модерация, выгрузка и справочники

[`tests/api/test_api.py`](../tests/api/test_api.py)

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_021 | Модерация отзывов и истории | 1. Создать отзыв и прочитать публичный список /recipes/{id}/reviews.<br>2. Открыть GET /moderation/reviews с обеими ролями.<br>3. Послать approved, затем rejected в POST /reviews/{id}/moderate. После каждого решения перечитать отзывы.<br>4. Создать историю без входа и с токеном. Проверить фото через GET /recipes/{id}/stories. | Очередь доступна администратору. Статус pending. Число видимых отзывов 0 → 1 → 0. История без токена — 401, с токеном — 201. | `client`<br>`admin`<br>`member`<br>`recipe` | [`test_moderation_and_stories`](../tests/api/test_api.py#L212) |
| TC_API_022 | Выгрузка рецепта и загрузка фото | 1. Получить /recipes/{id}/export.docx, export.xlsx и export.csv.<br>2. Открыть первый абзац Word и ячейку B1 Excel.<br>3. Отправить три файла через POST /media. Сохранить историю с загруженным фото, удалить файл и повторить запрос. | В DOCX и XLSX указан заголовок рецепта. CSV — 404. История до удаления — 201, после — 422. Корректная загрузка — 201, неверное содержимое — 422, превышение размера — 413. | `client`<br>`member`<br>`recipe`<br>`tmp_path`<br>`monkeypatch` | [`test_exports_and_media`](../tests/api/test_api.py#L256) |
| TC_API_023 | Изменения в справочниках | 1. Переименовать категорию через PATCH и удалить через DELETE /categories/{id}.<br>2. Изменить продукт через PUT /ingredients/{id}, затем попытаться сменить основную единицу.<br>3. Добавить пересчёт в основную единицу и повторить существующий пересчёт.<br>4. Добавить цену без часового пояса. Проверить ссылку на отсутствующее фото. Удалить продукт. | Удаление категории и продукта — 204. Смена единицы и пересчёт в неё — 422. Повтор коэффициента — 409, дата без зоны и отсутствующее фото — 422. | `client`<br>`admin`<br>`catalog` | [`test_reference_changes`](../tests/api/test_api.py#L294) |
| TC_API_024 | Отсутствующая цена и пересчёт | 1. Создать через POST /ingredients продукт без цены.<br>2. Добавить его в состав и отправить POST /recipes.<br>3. Запросить перевод из граммов в ложки для нового продукта.<br>4. Попытаться удалить муку через DELETE /ingredients/{id}. | cost_complete = false, missing_prices содержит «Без цены». Перевод — 422, удаление муки — 409. | `client`<br>`admin`<br>`payload`<br>`catalog` | [`test_missing_price_and_conversion`](../tests/api/test_api.py#L349) |

## Ошибки при работе со справочниками

[`tests/api/test_database_failures.py`](../tests/api/test_database_failures.py)

В проверках 025–045 подменяется сессия БД. Для каждого запроса проверяются код ответа, наличие `error.request_id`, отсутствие внутренних данных в ответе и вызов `rollback()`.

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_025 | Список единиц — сбой соединения | Вызвать `GET /api/v1/units` с имитацией `OperationalError`. | HTTP 503, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[GET-/units-None-503]`](../tests/api/test_database_failures.py#L56) |
| TC_API_026 | Создание единицы — конфликт данных | Вызвать `POST /api/v1/units` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/units-data1-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_027 | Создание категории — конфликт данных | Вызвать `POST /api/v1/categories` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/categories-data2-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_028 | Правка категории — сбой соединения | Вызвать `PATCH /api/v1/categories/1` с имитацией `OperationalError`. | HTTP 503, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[PATCH-/categories/1-data3-503]`](../tests/api/test_database_failures.py#L56) |
| TC_API_029 | Удаление категории — конфликт данных | Вызвать `DELETE /api/v1/categories/1` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[DELETE-/categories/1-None-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_030 | Создание продукта — конфликт данных | Вызвать `POST /api/v1/ingredients` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/ingredients-data5-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_031 | Правка продукта — сбой соединения | Вызвать `PUT /api/v1/ingredients/1` с имитацией `OperationalError`. | HTTP 503, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[PUT-/ingredients/1-data6-503]`](../tests/api/test_database_failures.py#L56) |
| TC_API_032 | Удаление продукта — конфликт данных | Вызвать `DELETE /api/v1/ingredients/1` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[DELETE-/ingredients/1-None-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_033 | Новый коэффициент — конфликт данных | Вызвать `POST /api/v1/ingredients/1/conversions` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/ingredients/1/conversions-data8-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_034 | Добавление цены — сбой соединения | Вызвать `POST /api/v1/ingredients/1/prices` с имитацией `OperationalError`. | HTTP 503, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/ingredients/1/prices-data9-503]`](../tests/api/test_database_failures.py#L56) |

## Ошибки при работе с рецептами

[`tests/api/test_database_failures.py`](../tests/api/test_database_failures.py)

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_035 | Список рецептов — сбой соединения | Вызвать `GET /api/v1/recipes` с имитацией `OperationalError`. | HTTP 503, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[GET-/recipes-None-503]`](../tests/api/test_database_failures.py#L56) |
| TC_API_036 | Создание рецепта — конфликт данных | Вызвать `POST /api/v1/recipes` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/recipes-data11-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_037 | Замена рецепта — сбой соединения | Вызвать `PUT /api/v1/recipes/1` с имитацией `OperationalError`. | HTTP 503, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[PUT-/recipes/1-data12-503]`](../tests/api/test_database_failures.py#L56) |
| TC_API_038 | Правка рецепта — конфликт данных | Вызвать `PATCH /api/v1/recipes/1` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[PATCH-/recipes/1-data13-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_039 | Удаление рецепта — сбой соединения | Вызвать `DELETE /api/v1/recipes/1` с имитацией `OperationalError`. | HTTP 503, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[DELETE-/recipes/1-None-503]`](../tests/api/test_database_failures.py#L56) |

## Ошибки при работе с отзывами и историями

[`tests/api/test_database_failures.py`](../tests/api/test_database_failures.py)

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_040 | Создание отзыва — конфликт данных | Вызвать `POST /api/v1/recipes/1/reviews` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/recipes/1/reviews-data15-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_041 | Модерация отзыва — сбой соединения | Вызвать `POST /api/v1/reviews/1/moderate` с имитацией `OperationalError`. | HTTP 503, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/reviews/1/moderate-data16-503]`](../tests/api/test_database_failures.py#L56) |
| TC_API_042 | Создание истории — внутренняя ошибка | Вызвать `POST /api/v1/recipes/1/stories` с имитацией `RuntimeError`. | HTTP 500, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/recipes/1/stories-data17-500]`](../tests/api/test_database_failures.py#L56) |

## Ошибки при выгрузке и авторизации

[`tests/api/test_database_failures.py`](../tests/api/test_database_failures.py)

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_043 | Выгрузка Word — сбой соединения | Вызвать `GET /api/v1/recipes/1/export.docx` с имитацией `OperationalError`. | HTTP 503, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[GET-/recipes/1/export.docx-None-503]`](../tests/api/test_database_failures.py#L56) |
| TC_API_044 | Регистрация — конфликт данных | Вызвать `POST /api/v1/auth/register` с имитацией `IntegrityError`. | HTTP 409, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/auth/register-data19-409]`](../tests/api/test_database_failures.py#L56) |
| TC_API_045 | Обновление токена — внутренняя ошибка | Вызвать `POST /api/v1/auth/refresh` с имитацией `RuntimeError`. | HTTP 500, идентификатор ошибки, откат, служебные данные скрыты. | — | [`test_failure_rolls_back_and_hides_details[POST-/auth/refresh-data20-500]`](../tests/api/test_database_failures.py#L56) |

## Контракт API и регистрация

[`tests/api/test_requirements.py`](../tests/api/test_requirements.py)

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_046 | Контракт v1 и права удаления | 1. Проверить GET /recipes по OpenAPI.<br>2. Запросить страницу 0, рецепт −1 и /api/v2/recipes. Сравнить error.request_id с X-Request-ID.<br>3. Выполнить DELETE /recipes/{id} без токена и с каждой ролью. Повторить GET.<br>4. Проверить асинхронность и отсутствие v2. Проверить ID категорий и единиц (−1, 0, 2147483648). | ID вне диапазона — 422. Одна страница и одна запись. Ошибки 404 или 422 с совпадающими ID. Удаление — 401, 403, 204. Повторное чтение — 404. | `client`<br>`admin`<br>`member`<br>`recipe` | [`test_single_v1_contract_and_crud`](../tests/api/test_requirements.py#L17) |
| TC_API_047 | Регистрация — только цифры | 1. Задать поле password = «12345678». Затем POST /auth/register. | HTTP 422. Тело соответствует ErrorResponse и не содержит контрольную строку Password123!. | `client` | [`test_registration_rules[change0]`](../tests/api/test_requirements.py#L60) |
| TC_API_048 | Регистрация — нет цифры | 1. Задать поле password = «abcdefgh!». Затем POST /auth/register. | HTTP 422. Тело соответствует ErrorResponse и не содержит контрольную строку Password123!. | `client` | [`test_registration_rules[change1]`](../tests/api/test_requirements.py#L60) |
| TC_API_049 | Регистрация — нет спецсимвола | 1. Задать поле password = «Abcdef123». Затем POST /auth/register. | HTTP 422. Тело соответствует ErrorResponse и не содержит контрольную строку Password123!. | `client` | [`test_registration_rules[change2]`](../tests/api/test_requirements.py#L60) |
| TC_API_050 | Регистрация — неверная почта | 1. Задать поле email = «wrong». Затем POST /auth/register. | HTTP 422. Тело соответствует ErrorResponse и не содержит контрольную строку Password123!. | `client` | [`test_registration_rules[change3]`](../tests/api/test_requirements.py#L60) |
| TC_API_051 | Регистрация — цифры в фамилии | 1. Задать поле last_name = «123». Затем POST /auth/register. | HTTP 422. Тело соответствует ErrorResponse и не содержит контрольную строку Password123!. | `client` | [`test_registration_rules[change4]`](../tests/api/test_requirements.py#L60) |
| TC_API_052 | Регистрация — пустое имя | 1. Задать поле first_name = « » (один пробел). Затем POST /auth/register. | HTTP 422. Тело соответствует ErrorResponse и не содержит контрольную строку Password123!. | `client` | [`test_registration_rules[change5]`](../tests/api/test_requirements.py#L60) |
| TC_API_053 | Регистрация — назначение себе роли | 1. Задать поле role = «admin». Затем POST /auth/register. | HTTP 422. Тело соответствует ErrorResponse и не содержит контрольную строку Password123!. | `client` | [`test_registration_rules[change6]`](../tests/api/test_requirements.py#L60) |

## Сессии, отчёты и целостность данных

[`tests/api/test_requirements.py`](../tests/api/test_requirements.py)

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_054 | ФИО, обновление сессии и выход | 1. Запросить GET /auth/me. Проверить get_full_name() с отчеством.<br>2. Войти через POST /auth/login.<br>3. Дважды передать один refresh-токен в POST /auth/refresh.<br>4. Передать новый refresh-токен в POST /auth/logout, затем повторить обновление с ним. | Профиль без password_hash. ФИО без лишних пробелов. Первое обновление — 200, повтор — 401. Выход — 204, попытка обновления после выхода — 401. | `client`<br>`member` | [`test_full_name_refresh_rotation_logout`](../tests/api/test_requirements.py#L77) |
| TC_API_055 | Асинхронная работа с PostgreSQL | 1. Проверить имя драйвера сессии.<br>2. Через asyncio.gather запустить pg_sleep и параллельный таймер.<br>3. Подсчитать отметки и сравнить время пятой с длительностью запроса. | Драйвер asyncpg. Получено 10 отметок, пятая сделана раньше 0,2 секунды от старта. | `db` | [`test_database_does_not_block_event_loop`](../tests/api/test_requirements.py#L112) |
| TC_API_056 | Отчёт проекта и Swagger | 1. Запросить GET /reports/project.docx без входа и как администратор.<br>2. Проверить наличие файла и первый абзац полученного Word.<br>3. Открыть GET /api/v1/docs и найти адрес OpenAPI. | Без входа — 401. Администратор получает DOCX с текстом API v1. Swagger возвращает 200 и содержит адрес схемы. | `client`<br>`admin`<br>`tmp_path`<br>`monkeypatch` | [`test_report_and_swagger`](../tests/api/test_requirements.py#L128) |
| TC_API_057 | Пробелы по краям пароля | 1. Добавить по пробелу слева и справа от пароля.<br>2. Отправить POST /auth/login.<br>3. Проверить HTTP-код. | HTTP 401. Пароль с пробелами не подходит. | `client`<br>`member` | [`test_password_spaces_are_not_silently_removed`](../tests/api/test_requirements.py#L145) |
| TC_API_058 | Сохранность рецепта после ошибки | 1. Сохранить ответ GET /recipes/{id}.<br>2. Создать цикл зависимостей и выполнить PUT по тому же адресу.<br>3. Отправить PATCH с неверными ID и путями к фото рецепта и этапа.<br>4. Повторить GET и сравнить JSON. | PUT и PATCH вернут 422. Начальный и итоговый JSON совпадут. | `client`<br>`admin`<br>`recipe`<br>`payload` | [`test_invalid_update_keeps_original_recipe`](../tests/api/test_requirements.py#L154) |

## Расчёты

[`tests/test_domain.py`](../tests/test_domain.py)

| ID | Название | Шаги | Ожидаемый результат | Фикстуры | Автотест |
|---|---|---|---|---|---|
| TC_API_059 | Параллельные этапы | 1. Сформировать две ветви после первого этапа.<br>2. Объединить ветви на этапе 4 и вызвать schedule.<br>3. Сравнить время и множество предшественников. | 3 + max(5, 7) + 2 = 12 минут. Предшественники четвёртого этапа — {1, 2, 3}. | — | [`test_parallel_schedule_and_shared_ancestor`](../tests/test_domain.py#L6) |
| TC_API_060 | Ссылка этапа на себя | 1. Задать список этапов с указанными связями.<br>2. Передать список в schedule.<br>3. Проверить тип исключения через pytest.raises. | Функция прервёт расчёт с ValueError. | — | [`test_invalid_graph[steps0]`](../tests/test_domain.py#L29) |
| TC_API_061 | Замкнутый граф | 1. Задать список этапов с указанными связями.<br>2. Передать список в schedule.<br>3. Проверить тип исключения через pytest.raises. | Функция прервёт расчёт с ValueError. | — | [`test_invalid_graph[steps1]`](../tests/test_domain.py#L29) |
| TC_API_062 | Отсутствующий предшественник | 1. Задать список этапов с указанными связями.<br>2. Передать список в schedule.<br>3. Проверить тип исключения через pytest.raises. | Функция прервёт расчёт с ValueError. | — | [`test_invalid_graph[steps2]`](../tests/test_domain.py#L29) |
| TC_API_063 | Перевод между единицами | 1. Передать в convert_amount первую тройку аргументов.<br>2. Повторить со второй тройкой.<br>3. Сравнить оба результата с Decimal. | 2 × 25 / 1 = 50. 180 × 1 / 180 = 1. | — | [`test_conversion`](../tests/test_domain.py#L34) |
| TC_API_064 | Нулевое количество | 1. Подготовить количество и два коэффициента.<br>2. Вызвать convert_amount(0, 1, 1).<br>3. Проверить тип исключения. | Пересчёт отклонён с ValueError. | — | [`test_invalid_conversion[0-1-1]`](../tests/test_domain.py#L40) |
| TC_API_065 | Отрицательное количество | 1. Подготовить количество и два коэффициента.<br>2. Вызвать convert_amount(−1, 1, 1).<br>3. Проверить тип исключения. | Пересчёт отклонён с ValueError. | — | [`test_invalid_conversion[-1-1-1]`](../tests/test_domain.py#L40) |
| TC_API_066 | Нулевой исходный коэффициент | 1. Подготовить количество и два коэффициента.<br>2. Вызвать convert_amount(1, 0, 1).<br>3. Проверить тип исключения. | Пересчёт отклонён с ValueError. | — | [`test_invalid_conversion[1-0-1]`](../tests/test_domain.py#L40) |
| TC_API_067 | Нулевой целевой коэффициент | 1. Подготовить количество и два коэффициента.<br>2. Вызвать convert_amount(1, 1, 0).<br>3. Проверить тип исключения. | Пересчёт отклонён с ValueError. | — | [`test_invalid_conversion[1-1-0]`](../tests/test_domain.py#L40) |
