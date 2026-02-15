# Урок 5: Продвинутые техники API тестирования и фреймворк

## Аутентификация

*В API-тестах аутентификация нужна для доступа к защищённым эндпоинтам; без токена/ключей/сессии такие тесты будут получать 401 и падать.*

**Аутентификация** - это процесс проверки личности пользователя или приложения. В контексте API тестирования аутентификация необходима для доступа к защищенным ресурсам. Существует несколько способов аутентификации: токены, OAuth, API ключи, сессии.

### Token-based аутентификация

**Token-based аутентификация** - это метод аутентификации, при котором после успешного входа сервер выдает токен (обычно JWT - JSON Web Token), который используется для последующих запросов. Токен передается в заголовке Authorization и имеет ограниченный срок действия.

```python
# Как работает: логин — POST с username/password, в ответе приходит token. Кладём его в session.headers["Authorization"] = "Bearer <token>"; все следующие запросы идут с этим заголовком.
# Зачем: большинство API требуют авторизацию; без токена запросы к защищённым эндпоинтам вернут 401.
# Применение: в автотестах один раз логинимся (в фикстуре или setUp), дальше все тесты используют один авторизованный клиент.
# Важно: на JSONPlaceholder эндпоинтов /auth/login и /protected нет; пример для API, где реализована авторизация (например, Orange HRM API или ваш бэкенд).
class AuthenticatedAPIClient:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.token = None              # токен заполняется после login
    
    def login(self, username, password):
        response = self.session.post(
            f"{self.base_url}/auth/login",  # эндпоинт логина (на JSONPlaceholder такого нет)
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        self.token = response.json()["token"]  # достаём токен из тела ответа
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}"  # все дальнейшие запросы с этим заголовком
        })
    
    def get_protected_resource(self):
        response = self.session.get(f"{self.base_url}/protected")  # защищённый ресурс (на JSONPlaceholder такого нет)
        response.raise_for_status()
        return response.json()
```

### OAuth 2.0
```python
import requests  # post, get; Session, Response

class OAuth2Client:
    def __init__(self, client_id, client_secret, token_url):
        self.client_id = client_id
        self.client_secret = client_secret
        self.token_url = token_url      # URL эндпоинта выдачи токена
        self.access_token = None
    
    def get_access_token(self):
        response = requests.post(
            self.token_url,
            data={                        # OAuth часто принимает form data, не JSON
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret
            }
        )
        response.raise_for_status()
        self.access_token = response.json()["access_token"]
        return self.access_token
    
    def make_authenticated_request(self, url):
        headers = {"Authorization": f"Bearer {self.access_token}"}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
```

### API Keys
```python
class APIKeyClient:
    def __init__(self, base_url, api_key):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "X-API-Key": api_key   # API-ключ в кастомном заголовке (часто X-API-Key)
        })
    
    def get_data(self):
        response = self.session.get(f"{self.base_url}/data")
        response.raise_for_status()
        return response.json()
```

### Сессии и cookies
```python
class SessionClient:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()  # Session сохраняет cookies между запросами
    
    def login(self, username, password):
        response = self.session.post(
            f"{self.base_url}/login",
            data={"username": username, "password": password}  # form data для логина
        )
        response.raise_for_status()
        # Set-Cookie из ответа автоматически сохраняются в self.session
    
    def get_profile(self):
        response = self.session.get(f"{self.base_url}/profile")  # cookies уходят автоматически
        response.raise_for_status()
        return response.json()
```

## Фикстуры для аутентификации

*Фикстуры с авторизацией дают тестам готовый авторизованный клиент (или токен), чтобы не дублировать логин в каждом тесте и изолировать сценарии.*

### Фикстура с токеном
```python
# Как работает: фикстура один раз выполняет логин, достаёт token из ответа и возвращает его. Тест или вторая фикстура (authenticated_client) получает этот токен и подставляет в заголовки.
# Зачем: не логиниться в каждом тесте вручную; один раз получили токен — все тесты защищённых эндпоинтов используют его через фикстуру.
# Применение: тесты API с авторизацией; фикстура auth_token + фикстура authenticated_client; scope="session" если токен долгоживущий.
# На JSONPlaceholder авторизации нет — используйте этот пример для API с логином (например, Orange HRM API); для тестов на JSONPlaceholder достаточно фикстуры api_client без токена.

import pytest  # fixture
import requests  # post; response.json(), raise_for_status

# Пример для API с эндпоинтом логина (подставьте свой BASE_URL и путь к логину):
# @pytest.fixture
# def auth_token():
#     response = requests.post(
#         "https://your-api.com/auth/login",
#         json={"username": "test", "password": "test123"}
#     )
#     response.raise_for_status()
#     return response.json()["token"]
#
# @pytest.fixture
# def authenticated_client(auth_token):
#     client = APIClient("https://your-api.com")
#     client.session.headers.update({"Authorization": f"Bearer {auth_token}"})
#     return client
# Тогда тест вызывает authenticated_client.get("/protected") и т.д.
```

### Фикстура с сессией
```python
# На JSONPlaceholder нет эндпоинтов /login и /profile; пример для API, где логин выставляет cookies.
# @pytest.fixture
# def authenticated_session():
#     session = requests.Session()
#     response = session.post(
#         "https://your-api.com/login",
#         data={"username": "test", "password": "test123"}
#     )
#     response.raise_for_status()
#     return session  # cookies сохраняются в session
#
# def test_with_session(authenticated_session):
#     response = authenticated_session.get("https://your-api.com/profile")
#     assert response.status_code == 200
```

## Работа с файлами

*В API-тестах загрузка и скачивание файлов проверяют соответствующие эндпоинты; тестовые файлы хранят в репозитории или генерируют в фикстурах.*

### Загрузка файла (upload)
```python
# На JSONPlaceholder нет эндпоинта загрузки файлов; пример для API с multipart/form-data.
def upload_file(file_path, url):
    with open(file_path, 'rb') as f:   # 'rb' — чтение в бинарном режиме
        files = {'file': f}            # ключ 'file' — имя поля формы на сервере
        response = requests.post(url, files=files)  # requests ставит Content-Type multipart/form-data
        response.raise_for_status()
        return response.json()

# result = upload_file("document.pdf", "https://your-api.com/upload")
```

### Скачивание файла (download)
```python
# На JSONPlaceholder нет эндпоинта /files/:id; для проверки скачивания используйте API с отдачей файлов или GET к бинарному ресурсу.
def download_file(url, save_path):
    response = requests.get(url, stream=True)  # stream=True — не грузить весь ответ в память
    response.raise_for_status()
    
    with open(save_path, 'wb') as f:   # 'wb' — запись в файл байтами
        for chunk in response.iter_content(chunk_size=8192):  # читаем по 8 КБ
            f.write(chunk)
    
    return save_path

# download_file("https://your-api.com/files/123", "downloaded_file.pdf")
```

## Мокирование внешних сервисов

*Моки в тестах подменяют внешние API или сервисы, чтобы тесты не зависели от сети и окружения и быстрее выполнялись; часто используют для негативных сценариев.*

**Мокирование (Mocking)** - это техника тестирования, при которой внешние зависимости (API, базы данных, файловая система) заменяются на "заглушки" (моки), которые имитируют их поведение. Мокирование позволяет тестировать код изолированно, без реальных внешних вызовов, что делает тесты быстрее и стабильнее.

### Использование responses
```python
# Как работает: декоратор @responses.activate перехватывает запросы requests; responses.add задаёт, какой ответ вернуть на какой URL/метод. Реальный HTTP не вызывается.
# Зачем: тесты не зависят от доступности API, быстрее и стабильнее; можно проверить обработку 404, 500, таймаутов без реального сервера.
# Применение: тесты клиента API без бэкенда; проверка retry при 503; изоляция модуля, который дергает внешний сервис.

import pytest
import responses  # мокирование HTTP: activate, add, get/post и т.д.
import requests

@responses.activate                  # включаем мокирование для этого теста
def test_mocked_api():
    # Мокируем ответ API
    responses.add(                   # добавляем мок: при GET на url вернётся json и 200
        responses.GET,
        "https://jsonplaceholder.typicode.com/users/1",
        json={"id": 1, "name": "Test User"},
        status=200
    )
    
    response = requests.get("https://jsonplaceholder.typicode.com/users/1")  # запрос уйдёт в мок
    assert response.status_code == 200
    assert response.json()["name"] == "Test User"  # проверяем данные из мока
```

### Использование pytest-mock
```python
import pytest
from unittest.mock import Mock, patch  # Mock — заглушка объекта; patch — подмена атрибута/функции

def test_with_mock(mocker):          # mocker — фикстура pytest-mock
    # Мокируем requests.get
    mock_response = Mock()           # заглушка объекта ответа
    mock_response.json.return_value = {"id": 1, "name": "Test"}  # что вернёт .json()
    mock_response.status_code = 200  # атрибут status_code
    
    mocker.patch('requests.get', return_value=mock_response)  # подменяем requests.get
    
    response = requests.get("https://jsonplaceholder.typicode.com/users/1")  # вызов вернёт mock_response
    assert response.json()["name"] == "Test"
```

## Тестирование негативных сценариев

*Негативные тесты проверяют обработку ошибок API: неверные данные, 404, 401, 422; они выявляют отсутствие валидации и неинформативные ответы.*

### Неверные данные
```python
# На JSONPlaceholder POST /users с неполным телом часто возвращает 201 (данные не сохраняются). В реальных API при отсутствии обязательных полей обычно 400/422.
def test_invalid_data():             # пример для API с валидацией
    invalid_data = {"email": "invalid-email"}  # нет обязательного поля (например name)
    response = requests.post(
        "https://jsonplaceholder.typicode.com/users",
        json=invalid_data
    )
    # На JSONPlaceholder может вернуться 201; в реальном API ожидайте 422 и проверку тела ошибки:
    # assert response.status_code == 422
    # assert "validation" in response.json().get("message", "").lower()
```

### Несуществующий ресурс
```python
def test_not_found():                # тест 404 — на JSONPlaceholder работает
    response = requests.get("https://jsonplaceholder.typicode.com/users/999")  # у JSONPlaceholder только 10 users (id 1–10)
    assert response.status_code == 404  # ожидаем Not Found
```

### Неавторизованный доступ
```python
# На JSONPlaceholder нет защищённых эндпоинтов (все запросы без токена). Для проверки 401 используйте API с авторизацией или мок.
# def test_unauthorized():
#     response = requests.get("https://your-api.com/protected")
#     assert response.status_code == 401
```

### Превышение лимита запросов
```python
# На JSONPlaceholder лимиты запросов не возвращают 429. Пример для API с rate limit:
# for i in range(100):
#     response = requests.get("https://your-api.com/endpoint")
#     if response.status_code == 429:
#         assert "rate limit" in response.json().get("message", "").lower()
#         break
```

## Валидация схем

*Валидация по схеме (JSON Schema, Pydantic) гарантирует, что ответ API соответствует контракту; при изменении API тесты падают и показывают несовместимость.*

### JSON Schema
```python
# Как работает: schema описывает типы и обязательные поля (type, properties, required).     validate(data, schema) проверяет, что data соответствует схеме; иначе — ValidationError.
# Зачем: ловить поломки контракта API (поле переименовали, тип изменили, обязательное поле пропало) без ручных assert по каждому полю.
# Применение: валидация ответа GET /users/1; проверка, что все элементы списка GET /users имеют нужную структуру либо регрессию после смены API и тут ловим баг.

from jsonschema import validate, ValidationError  # validate(instance, schema); ValidationError при несоответствии

schema = {                           # описание ожидаемой структуры JSON (поля совпадают с ответом GET /users/1 на JSONPlaceholder)
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"},
        "username": {"type": "string"},
        "email": {"type": "string", "format": "email"}
    },
    "required": ["id", "name", "email"]
}

def test_schema_validation():        # тест соответствия ответа схеме
    response = requests.get("https://jsonplaceholder.typicode.com/users/1")
    data = response.json()          # тело ответа
    
    try:
        validate(instance=data, schema=schema)  # проверка: data должен соответствовать schema
    except ValidationError as e:     # при несоответствии — ValidationError
        pytest.fail(f"Schema validation failed: {e}")  # падаем с сообщением
```

### Pydantic валидация
```python
from pydantic import BaseModel, EmailStr, ValidationError  # модель данных с валидацией типов и форматов

class User(BaseModel):               # поля как в ответе JSONPlaceholder GET /users/1
    id: int
    name: str
    username: str
    email: EmailStr

def test_pydantic_validation():
    response = requests.get("https://jsonplaceholder.typicode.com/users/1")
    data = response.json()
    
    try:
        user = User(**data) # Оператор ** берет ключи словаря и передает их в функцию как именованные аргументы (keyword arguments).
        assert user.id > 0
        assert len(user.name) > 0 # тут нет проверки имейла так как пайдантик уже делает проверки типов через класс User в который передали BaseModel
    except ValidationError as e:
        pytest.fail(f"Validation failed: {e}")
```

## Утилиты для валидации

*Общие утилиты проверки (статус, структура, типы) убирают дублирование в тестах и дают единообразные сообщения об ошибках при падении.*

### Класс валидатора
```python
class ResponseValidator:
    @staticmethod  # это способ организовать код, превратив функции в «инструменты», которые лежат внутри класса, но не привязаны к его состоянию. Как видите тут нет self
    def validate_status_code(response, expected_code):
        assert response.status_code == expected_code, \
            f"Expected {expected_code}, got {response.status_code}"
    
    @staticmethod
    def validate_json_structure(data, required_fields):
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
    
    @staticmethod
    def validate_user_response(response):
        ResponseValidator.validate_status_code(response, 200)
        data = response.json()
        ResponseValidator.validate_json_structure(
            data, 
            ["id", "name", "email"]
        )
        assert isinstance(data["id"], int)
        assert isinstance(data["name"], str)
        assert "@" in data["email"]
```

## Тестовые данные

*Тестовые данные (фикстуры, фабрики, Faker) обеспечивают стабильные и разнообразные входные данные для тестов без хардкода и дублирования.*

### Фикстуры с данными
```python
@pytest.fixture
def user_data():
    return {
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123"
    }

@pytest.fixture
def user_list():
    return [
        {"id": 1, "name": "User 1"},
        {"id": 2, "name": "User 2"},
        {"id": 3, "name": "User 3"}
    ]
```

### Фабрики данных (Faker)
```python
from faker import Faker  # генерация фейковых данных: имена, email, адреса и т.д.

fake = Faker()                       # экземпляр генератора фейковых данных

@pytest.fixture
def fake_user():                     # фикстура возвращает нового «пользователя» каждый раз
    return {
        "name": fake.name(),         # случайное имя
        "email": fake.email(),       # случайный email
        "phone": fake.phone_number() # случайный телефон
    }

def test_create_user(fake_user):     # fake_user подставляется из фикстуры
    response = requests.post(
        "https://jsonplaceholder.typicode.com/users",
        json=fake_user               # отправляем сгенерированные данные
    )
    assert response.status_code == 201  # ожидаем 201 Created
```

## Архитектура фреймворка для API тестирования

*Чёткая структура (config, clients, utils, tests) упрощает поддержку и расширение автотестов API и онбординг новых участников.*

### Структура проекта

**Файлы `__init__.py`:** делают папку Python-пакетом (package), чтобы из неё можно было импортировать модули: `from config.settings import ...`, `from clients.api_client import ...`. Без `__init__.py` папка не считается пакетом, и импорты из неё не сработают. Файл может быть пустым или содержать импорты для удобства (например, `from .api_client import APIClient`).

```
api_tests/
├── config/
│   ├── __init__.py
│   └── settings.py
├── clients/
│   ├── __init__.py
│   └── api_client.py
├── models/
│   ├── __init__.py
│   └── user.py
├── utils/
│   ├── __init__.py
│   └── validators.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_users.py
└── requirements.txt
```

### Базовые классы
```python
# clients/base_client.py
class BaseAPIClient:
    def __init__(self, base_url, timeout=10):
        self.base_url = base_url           # базовый URL API
        self.timeout = timeout             # таймаут по умолчанию
        self.session = requests.Session()  # сессия для запросов
    
    def _request(self, method, endpoint, **kwargs):
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("timeout", self.timeout)  # подставляем таймаут
        response = self.session.request(method, url, **kwargs)
        return response
    
    def get(self, endpoint, **kwargs):
        return self._request("GET", endpoint, **kwargs)
    
    def post(self, endpoint, **kwargs):
        return self._request("POST", endpoint, **kwargs)
```

### Утилиты
```python
# utils/helpers.py
def assert_status_code(response, expected_code):  # проверка кода ответа
    assert response.status_code == expected_code

def assert_json_contains(response, key):          # проверка наличия ключа в JSON
    assert key in response.json()

def assert_response_time(response, max_time):    # проверка времени ответа
    assert response.elapsed.total_seconds() < max_time
```

## Конфигурация окружений

*Разные окружения (dev/staging/prod) в тестах позволяют гонять одни и те же сценарии против разных URL и настроек без смены кода.*

### Конфигурационный файл
```python
# config/settings.py
import os  # getenv — чтение переменных окружения (ENV, API_BASE_URL и т.д.)

class Config:                                    # базовая конфигурация
    BASE_URL = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")  # URL из ENV или по умолчанию
    TIMEOUT = int(os.getenv("API_TIMEOUT", "10"))  # таймаут в секундах
    API_KEY = os.getenv("API_KEY", "")            # ключ API (если нужен)

class DevConfig(Config):                          # конфиг для dev-окружения
    BASE_URL = "https://jsonplaceholder.typicode.com"

class ProdConfig(Config):
    BASE_URL = "https://jsonplaceholder.typicode.com"

config = {                  # Создается временный объект-словарь, где ключи — это строки ("dev", "prod"), а значения — соответствующие классы или объекты конфигурации.
    "dev": DevConfig,
    "prod": ProdConfig
}[os.getenv("ENV", "dev")]  # Если переменная не найдена, она возвращает значение по умолчанию — "dev"
```

### Использование
```python
from config.settings import config  # объект конфига (DevConfig/ProdConfig по ENV)

client = BaseAPIClient(config.BASE_URL, config.TIMEOUT)
```

## Логирование и отчетность

*Отчёты (pytest-html, Allure) дают наглядный результат прогона, шаги и вложения; в автотестах это основа анализа падений и отчётности перед командой.*

### pytest-html
```bash
pip install pytest-html
pytest --html=report.html --self-contained-html
```

### Allure 3.0

#### Установка MacOS
```bash
pip install allure-pytest
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com)"  # установка хоумбрю
brew install allure
```
#### Установка Windows



#### Настройка
```python
# conftest.py
import allure  # attach, attachment_type — прикрепление данных к отчёту
import pytest  # fixture, hookimpl

@pytest.fixture(scope="function", autouse=True)
def attach_request_info(request):
    yield
    # Прикрепление информации после теста
    if hasattr(request, 'response'):
        allure.attach(
            request.response.text,
            name="Response",
            attachment_type=allure.attachment_type.JSON
        )
```

#### Аннотации
```python
import allure  # title, description, severity, step — аннотации для Allure-отчёта

@allure.title("Создание пользователя")
@allure.description("Тест проверяет создание нового пользователя через API")
@allure.severity(allure.severity_level.CRITICAL)
def test_create_user():
    with allure.step("Подготовка данных"):
        user_data = {"name": "Test", "username": "testuser", "email": "test@example.com"}  # поля как у User на JSONPlaceholder
    
    with allure.step("Отправка запроса"):
        response = requests.post(f"{BASE_URL}/users", json=user_data)  # BASE_URL = "https://jsonplaceholder.typicode.com"
    
    with allure.step("Проверка ответа"):
        assert response.status_code == 201
        assert response.json().get("name") == "Test"
```

#### Степы
```python
import allure  # step — шаг в отчёте Allure (декоратор или with allure.step)

@allure.step("Выполнение GET запроса")
def make_get_request(url):
    return requests.get(url)

@allure.step("Проверка статус кода")
def check_status_code(response, expected):
    assert response.status_code == expected

def test_with_steps():
    response = make_get_request(f"{BASE_URL}/users")  # GET /users на JSONPlaceholder
    check_status_code(response, 200)
```

#### Прикрепление файлов
```python
import allure  # attach — прикрепить текст/JSON/файл к отчёту

def test_with_attachments():
    response = requests.get(f"{BASE_URL}/users")  # GET /users на JSONPlaceholder
    
    # Прикрепление JSON
    allure.attach(
        response.text,
        name="Response JSON",
        attachment_type=allure.attachment_type.JSON
    )
    
    # Прикрепление текста
    allure.attach(
        str(response.headers),
        name="Response Headers",
        attachment_type=allure.attachment_type.TEXT
    )
```

#### Генерация отчета
```bash
# Запуск тестов
pytest --alluredir=allure-results

# Просмотр отчета
allure serve allure-results
```

## Практические примеры

*Примеры показывают, как объединять авторизацию, степы Allure и проверки в одном API-тесте — так выглядят сценарии в реальном фреймворке.*

### Полный пример теста с Allure
```python
import allure  # title, step
import pytest
import requests  # get, post; json(), raise_for_status

BASE_URL = "https://jsonplaceholder.typicode.com"

@allure.title("Тест API пользователей")
class TestUsersAPI:
    @allure.step("Получение списка пользователей")
    def get_users(self):
        response = requests.get(f"{BASE_URL}/users")
        response.raise_for_status()
        return response.json()
    
    @allure.step("Создание пользователя")
    def create_user(self, user_data):
        response = requests.post(
            f"{BASE_URL}/users",
            json=user_data
        )
        response.raise_for_status()
        return response.json()
    
    def test_user_workflow(self):
        with allure.step("Получение начального списка"):
            initial_users = self.get_users()
            initial_count = len(initial_users)
        
        with allure.step("Создание нового пользователя"):
            new_user = self.create_user({
                "name": "Test User",
                "email": "test@example.com"
            })
            allure.attach(
                str(new_user),
                name="Created User",
                attachment_type=allure.attachment_type.JSON
            )
        
        with allure.step("Проверка ответа создания"):
            assert "id" in new_user
            assert new_user.get("name") == "Test User"
            # На JSONPlaceholder данные не сохраняются — список users не изменится. На реальном API здесь проверяют: len(updated_users) == initial_count + 1
```

---

## Применение в нашем фреймворке

Продолжаем развивать фреймворк в папке **`framework`**. Предполагается, что у вас уже есть структура из Урока 4 (config, clients, tests, conftest, первый API-тест). Ниже — пошаговые шаги, чтобы добавить аутентификацию (если нужна), валидацию, тестовые данные, конфиг окружений и Allure.

**1.** Откройте папку **`framework`** и активируйте виртуальное окружение в терминале (если ещё не активировано):  
`venv\Scripts\activate` (Windows) или `source venv/bin/activate` (Linux/macOS).

**2.** Если ваш тестовый API требует авторизацию (токен, логин):
- В **`clients/base_client.py`** или в отдельном классе-наследнике добавьте метод логина: отправка POST на эндпоинт входа, получение токена из ответа, запись в `self.session.headers["Authorization"] = "Bearer <token>"`.
- В **`tests/conftest.py`** добавьте фикстуру **`api_client_authenticated`**: создаёт клиент, вызывает метод логина с тестовыми учётными данными, возвращает этот клиент. В тестах защищённых эндпоинтов используйте эту фикстуру вместо `api_client`.

**3.** Создайте папку **`utils`** и файл **`utils/__init__.py`** (пустой). Создайте файл **`utils/validators.py`**: добавьте одну или несколько функций для проверки ответа API (например, проверка наличия обязательных полей в словаре, проверка типов). В одном из тестов в **`tests/api/test_users_api.py`** замените ручные assert на вызов этой функции — так валидация будет переиспользуемой.

**4.** Добавьте тестовые данные в conftest. В **`tests/conftest.py`** добавьте фикстуру **`user_payload`** (или `valid_user_data`), которая возвращает словарь с полями для создания пользователя (name, email и т.д.). В тесте создания пользователя используйте эту фикстуру вместо «захардкоженного» словаря в теле теста.

**5.** Настройте конфигурацию окружений. В **`config/settings.py`** добавьте выбор BASE_URL в зависимости от переменной окружения (например, `os.getenv("ENV", "dev")` и словарь с URL для dev/staging). Либо создайте файл **`.env`** в корне `framework` и подключите его через `python-dotenv` (установите: `pip install python-dotenv`), читайте BASE_URL из переменных. Обновите **`requirements.txt`**, добавив `python-dotenv` при использовании.

**6.** Установите Allure:  
`pip install allure-pytest`  
Добавьте в **`requirements.txt`** строку:  
`allure-pytest>=2.9.0`

**7.** В одном или нескольких тестах в **`tests/api/test_users_api.py`** оберните шаги в **`@allure.step`** или в контекстный менеджер `with allure.step("...")`. Добавьте **`@allure.title("...")`** к тесту для читаемого названия в отчёте. При необходимости прикрепите JSON ответа: `allure.attach(str(response_json), name="Response", attachment_type=allure.attachment_type.JSON)`.

**8.** Запустите тесты с сохранением результатов для Allure:  
`pytest --alluredir=allure-results`  
Просмотр отчёта (после установки Allure CLI при необходимости):  
`allure serve allure-results`  
Убедитесь, что шаги и названия тестов отображаются в отчёте.

**9.** При необходимости добавьте тест негативного сценария (например, запрос несуществующего пользователя — ожидаем 404) в **`tests/api/test_users_api.py`**, используя `pytest.raises` или проверку `response.status_code` после запроса без `raise_for_status()`.

После этого урока в `framework` есть: опциональная аутентификация, утилиты валидации, фикстуры тестовых данных, конфиг окружений и отчёты Allure. На следующем уроке добавим веб-тесты (Playwright) в тот же проект.

---

## Распространённые ошибки и на что обратить внимание

- **Токен и заголовки:** после логина токен нужно подставлять в заголовок (например, `Authorization: Bearer <token>`). Если забыть обновить `session.headers` или передать токен в запрос, запросы к защищённым эндпоинтам будут возвращать 401.
- **Валидация схемы:** при несовпадении данных со схемой (тип, обязательные поля) jsonschema выбрасывает исключение. Проверяйте реальную структуру ответа API (документация или вывод `response.json()`), сверяйте с полями в схеме и с `required`.
- **Allure:** отчёт не появляется или пустой — убедитесь, что запускаете `pytest --alluredir=allure-results` и что папка `allure-results` создаётся. Для просмотра нужен Allure CLI (`allure serve allure-results`). Декораторы `@allure.step` и т.п. действуют только при сборе в alluredir.
- **Переменные окружения:** значения из `.env` подхватываются только после `load_dotenv()`. Вызывайте его в начале приложения или в conftest до использования `os.getenv`. Не коммитьте `.env` с реальными паролями — добавьте в `.gitignore`.
- **Моки и изоляция:** при мокировании API убедитесь, что мок применяется к тому URL, который реально вызывается (патчируйте правильный объект — `requests.get` или клиентский метод). Иначе тест может ходить в реальный сервис.
- **Негативные тесты:** для ожидаемого исключения используйте `pytest.raises(...)` в контексте вызова; без этого тест не зафиксирует, что исключение было выброшено.
