# Задания к Уроку 4: HTTP, REST API и основы работы с requests

Выполните задания после прохождения теории и блока **«Применение в нашем фреймворке»** в **theory.md**. API для тестов: **JSONPlaceholder** (см. **docs/JSONPlaceholder_API.md**). При затруднениях используйте ИИ-помощника.

---

## Задание 1. Создание структуры фреймворка

1. В папке **`framework`** создайте виртуальное окружение, активируйте его. Установите:  
   `pip install requests pytest`  
   Создайте **`requirements.txt`** с строками `requests>=2.28.0` и `pytest>=7.0.0`.
2. Создайте папки: **`config`**, **`clients`**, **`tests`**, **`tests/api`**. В каждой создайте пустой **`__init__.py`** (чтобы Python воспринимал их как пакеты).
3. В **`config/settings.py`** задайте константы:  
   `BASE_URL = "https://jsonplaceholder.typicode.com"`,  
   `TIMEOUT = 10`,  
   `DEFAULT_HEADERS = {"Content-Type": "application/json"}`.

<!-- **Решение:**  
Команды в папке `framework`: `python -m venv venv` → активация → `pip install requests pytest`. Создать папки и `__init__.py`. В **config/settings.py**:
```python
BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 10
DEFAULT_HEADERS = {"Content-Type": "application/json"}
``` -->

---

## Задание 2. Базовый API-клиент

1. В **`clients/base_client.py`** реализуйте класс **`BaseAPIClient`**:  
   - `__init__(self, base_url, headers=None)` — сохраняет `base_url` и `headers` (по умолчанию из config).  
   - Метод **`_request(self, method, endpoint, **kwargs)`**: подставляет `base_url` и endpoint, передаёт headers, timeout, вызывает `requests.request` и возвращает объект `Response`.  
   - Методы **`get`**, **`post`**, **`put`**, **`delete`** — вызывают `_request` с соответствующим методом.
2. Убедитесь, что endpoint передаётся без ведущего слэша или что вы корректно склеиваете base_url и endpoint (без двойного слэша).
<!-- 
**Решение:**
```python
# clients/base_client.py
import requests
from config.settings import TIMEOUT

class BaseAPIClient:
    def __init__(self, base_url, headers=None):
        self.base_url = base_url.rstrip("/")
        self.headers = headers or {}

    def _request(self, method, endpoint, **kwargs):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        kwargs.setdefault("headers", {}).update(self.headers)
        kwargs.setdefault("timeout", TIMEOUT)
        return requests.request(method, url, **kwargs)

    def get(self, endpoint, **kwargs):
        return self._request("GET", endpoint, **kwargs)
    def post(self, endpoint, **kwargs):
        return self._request("POST", endpoint, **kwargs)
    def put(self, endpoint, **kwargs):
        return self._request("PUT", endpoint, **kwargs)
    def delete(self, endpoint, **kwargs):
        return self._request("DELETE", endpoint, **kwargs)
``` -->

---

## Задание 3. Клиент пользователей и первый тест

1. В **`clients/users_client.py`** создайте класс **`UsersAPIClient(BaseAPIClient)`**. В конструкторе вызывайте `super().__init__(BASE_URL, DEFAULT_HEADERS)` (импорт из config). Реализуйте методы:  
   - **`get_users()`** — GET к `/users`, возвращает `response.json()`.  
   - **`get_user(self, user_id)`** — GET к `/users/{user_id}`, при необходимости `raise_for_status()`, возвращает `response.json()`.  
   - **`create_user(self, data)`** — POST к `/posts` с `json=data` (по документации JSONPlaceholder для постов), возвращает `response.json()`.
2. В **`tests/conftest.py`** добавьте фикстуру **`api_client`**: создаёт и возвращает экземпляр `UsersAPIClient()`.
3. В **`tests/api/test_users_api.py`** напишите тест: вызовите `api_client.get_users()`, проверьте, что результат — список, и что у первого элемента есть поля `id` и `email` (или те, что есть в API). Используйте фикстуру `api_client` как аргумент теста.
4. Добавьте в корень **`framework`** файл **`pytest.ini`** с указанием `testpaths = tests` и масками для тестов. Запустите:  
   `pytest -v`  
   из папки `framework`. Все тесты должны проходить.

<!-- **Решение:**
```python
# clients/users_client.py
from clients.base_client import BaseAPIClient
from config.settings import BASE_URL, DEFAULT_HEADERS

class UsersAPIClient(BaseAPIClient):
    def __init__(self):
        super().__init__(BASE_URL, DEFAULT_HEADERS)

    def get_users(self):
        r = self.get("users")
        r.raise_for_status()
        return r.json()

    def get_user(self, user_id):
        r = self.get(f"users/{user_id}")
        r.raise_for_status()
        return r.json()

    def create_user(self, data):
        r = self.post("posts", json=data)
        r.raise_for_status()
        return r.json()
```
```python
# tests/conftest.py
import pytest
from clients.users_client import UsersAPIClient

@pytest.fixture
def api_client():
    return UsersAPIClient()
```
```python
# tests/api/test_users_api.py
def test_get_users(api_client):
    users = api_client.get_users()
    assert isinstance(users, list)
    assert len(users) > 0
    assert "id" in users[0] and "email" in users[0]
```
**pytest.ini:** `[pytest]` → `testpaths = tests`, `python_files = test_*.py`, `python_functions = test_*`. -->

---

## Задание 4. Дополнительные проверки

1. Напишите тест для **`get_user(1)`**: проверьте, что в ответе есть ключи `id`, `name`, `email` (или другие из документации).
2. Напишите тест для **`create_user`** (POST): передайте словарь с полями по документации JSONPlaceholder, проверьте, что в ответе есть `id` и переданные поля. Учитывайте, что JSONPlaceholder не сохраняет данные — проверяем структуру ответа.

<!-- **Решение:**
```python
def test_get_user_by_id(api_client):
    user = api_client.get_user(1)
    assert "id" in user and "name" in user and "email" in user

def test_create_user(api_client):
    data = {"title": "Test", "body": "Body text", "userId": 1}
    result = api_client.create_user(data)
    assert "id" in result
    assert result.get("title") == data["title"]
``` -->

---

## Критерии выполнения

- Структура папок и файлов соответствует описанию; импорты работают при запуске из `framework`.
- BaseAPIClient и UsersAPIClient реализованы, запросы уходят с правильным URL и заголовками.
- Тесты используют фикстуру `api_client`, проверяют статус или структуру ответа (при необходимости с `raise_for_status()`).
- `pytest -v` из папки `framework` находит и выполняет тесты успешно.
- В коде нет хардкода URL вне config (используется BASE_URL из настроек).
