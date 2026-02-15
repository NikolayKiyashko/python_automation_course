# Задания к Уроку 5: Продвинутые техники API тестирования и фреймворк

Выполните задания в папке **`framework`** после прохождения теории и блока **«Применение в нашем фреймворке»** в **theory.md**. API: **JSONPlaceholder** (см. **docs/JSONPlaceholder_API.md**). При затруднениях используйте ИИ-помощника.

---

## Задание 1. Тестовые данные и валидация

1. В **`tests/conftest.py`** добавьте фикстуру **`user_payload`** (или **`valid_user_data`**), которая возвращает словарь с полями для создания поста/пользователя по документации JSONPlaceholder (например, `title`, `body`, `userId` для постов). Используйте эту фикстуру в тесте создания (POST) вместо захардкоженного словаря в теле теста.
2. Создайте папку **`utils`** и файл **`utils/validators.py`**. Добавьте функцию **`validate_post_response(data: dict)`**: проверяет, что `data` — словарь и в нём есть ключи `id`, `title` (или те, что возвращает API). В тесте создания после получения ответа вызовите эту функцию вместо (или вместе с) ручных assert.

<!-- **Решение:**
```python
# conftest.py
@pytest.fixture
def user_payload():
    return {"title": "Test post", "body": "Content", "userId": 1}

# utils/validators.py
def validate_post_response(data: dict):
    assert isinstance(data, dict)
    assert "id" in data
    assert "title" in data
``` -->

---

## Задание 2. Конфигурация окружений

1. В **`config/settings.py`** реализуйте выбор конфигурации по переменной окружения **`ENV`** (значения: dev, staging, prod). Для каждого окружения задайте `base_url` (можно пока один и тот же JSONPlaceholder) и при необходимости другие параметры. По умолчанию `ENV=dev`. Убедитесь, что клиент использует `base_url` из выбранного окружения.
2. (Опционально) Установите **python-dotenv**, создайте файл **`.env`** в корне `framework` с строкой `ENV=dev`. В начале загрузки конфига вызовите `load_dotenv()` и читайте ENV через `os.getenv("ENV", "dev")`. Файл **`.env`** добавьте в **`.gitignore`**.

<!-- **Решение:**
```python
# config/settings.py
import os
from dotenv import load_dotenv
load_dotenv()

ENVIRONMENTS = {
    "dev": {"base_url": "https://jsonplaceholder.typicode.com"},
    "staging": {"base_url": "https://jsonplaceholder.typicode.com"},
    "prod": {"base_url": "https://jsonplaceholder.typicode.com"},
}
ENV = os.getenv("ENV", "dev")
CONFIG = ENVIRONMENTS[ENV]
BASE_URL = CONFIG["base_url"]
```
В клиенте использовать `from config.settings import BASE_URL`. -->

---

## Задание 3. Allure-отчётность

1. Установите **allure-pytest**:  
   `pip install allure-pytest`  
   Добавьте в **`requirements.txt`** строку `allure-pytest>=2.9.0`.
2. В одном или нескольких тестах в **`tests/api/test_users_api.py`** (или в отдельном файле):  
   - Оберните шаги в **`@allure.step("...")`** или в `with allure.step("..."):`.  
   - Добавьте **`@allure.title("...")`** к тесту для читаемого названия в отчёте.  
   - При необходимости прикрепите JSON ответа: **`allure.attach(..., name="Response", attachment_type=allure.attachment_type.JSON)`**.
3. Запустите тесты с сохранением результатов Allure:  
   `pytest --alluredir=allure-results`  
   Установите Allure CLI (если ещё не установлен) и откройте отчёт:  
   `allure serve allure-results`  
   Убедитесь, что в отчёте видны названия тестов и шаги.

<!-- **Решение:**
```python
import allure

@allure.title("Получение списка пользователей")
def test_get_users(api_client):
    with allure.step("Запрос GET /users"):
        users = api_client.get_users()
    with allure.step("Проверка структуры"):
        assert isinstance(users, list)
    allure.attach(str(users[:1]), name="Response", attachment_type=allure.attachment_type.JSON)
```
Запуск: `pytest --alluredir=allure-results`, просмотр: `allure serve allure-results`. -->

---

## Задание 4. Негативный сценарий

1. Напишите тест **негативного** сценария: запрос к несуществующему ресурсу (например, `get_user(99999)` или запрос к неверному URL). Ожидайте ошибку (4xx) или исключение. Используйте **`pytest.raises`** или проверку **`response.status_code`** после запроса без `raise_for_status()`. Тест должен проходить (т.е. подтверждать, что ошибка обработана корректно).

<!-- **Решение:**
```python
def test_get_nonexistent_user(api_client):
    with pytest.raises(Exception):  # или requests.HTTPError
        api_client.get_user(99999)
# или без raise_for_status в клиенте:
def test_get_nonexistent_returns_404(api_client):
    r = api_client.get("users/99999")
    assert r.status_code == 404
``` -->

---

## Критерии выполнения

- Фикстура тестовых данных используется в тестах; валидатор проверяет структуру ответа.
- Конфиг зависит от ENV; при смене ENV (в терминале или .env) используется нужный base_url.
- Allure подключается, шаги и названия тестов отображаются в отчёте.
- Негативный тест написан и проходит.
- Код оформлен, без дублирования констант (URL и т.д. в config).
