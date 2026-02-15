# Урок 11: Создание фреймворка - архитектура и API тесты

## Планирование архитектуры фреймворка

*Планирование архитектуры до написания тестов помогает избежать переделок: где хранить конфиг, клиентов, страницы и утилиты — решают заранее, исходя из масштаба проекта.*

### Принципы проектирования
- **Разделение ответственности** - каждый модуль отвечает за свою область
- **Переиспользование** - общие компоненты используются многократно
- **Расширяемость** - легко добавлять новые тесты и функциональность
- **Поддерживаемость** - код легко читать и изменять

### Компоненты фреймворка
1. **Конфигурация** - настройки окружений, браузеров, API
2. **Клиенты** - API клиенты, браузерные клиенты
3. **Страницы** - Page Object Model для веб-страниц
4. **Утилиты** - вспомогательные функции
5. **Тесты** - тестовые сценарии
6. **Данные** - тестовые данные
7. **Отчетность** - генерация отчетов

## Структура проекта

*Структура каталогов (config, clients, pages, tests, utils) задаёт места для конфигурации, API-клиентов, page objects и тестов; так проще ориентироваться и подключать новые модули.*

### Полная структура
```
automation_framework/
├── config/
│   ├── __init__.py
│   ├── settings.py
│   └── browser_config.py
├── clients/
│   ├── __init__.py
│   ├── base_client.py
│   └── api_client.py
├── pages/
│   ├── __init__.py
│   ├── base_page.py
│   ├── login_page.py
│   └── dashboard_page.py
├── components/
│   ├── __init__.py
│   └── header.py
├── selectors/
│   ├── __init__.py
│   └── selectors.py
├── utils/
│   ├── __init__.py
│   ├── helpers.py
│   └── validators.py
├── data/
│   ├── users.json
│   └── test_data.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── test_users_api.py
│   └── web/
│       ├── __init__.py
│       └── test_login.py
├── reports/
├── screenshots/
├── .env
├── pytest.ini
├── requirements.txt
└── README.md
```

## Настройка базовых классов

*Базовые классы (BaseAPIClient, UsersAPIClient) дают единую точку для запросов и логирования; в автотестах через них проходят все API-вызовы.*

### BaseAPIClient
```python
# Как работает: один _request(method, endpoint, **kwargs) строит URL, подставляет timeout, логирует запрос и ответ, вызывает session.request. get/post/put/delete — тонкие обёртки над _request.
# Зачем: не дублировать логику запроса и логирования во всех методах; единая точка для retry, таймаутов и заголовков. Наследники только вызывают self.get("/users").
# Применение: в фреймворке один BaseAPIClient; UsersAPIClient, OrdersAPIClient наследуют и добавляют get_users(), create_order() и т.д.; в тестах работают только с конкретным клиентом.

# clients/base_client.py
import requests  # Session, request, Response
from typing import Optional, Dict  # аннотации для headers, возврата
import logging  # getLogger, info — логирование запросов

logger = logging.getLogger(__name__)

class BaseAPIClient:
    def __init__(self, base_url: str, timeout: int = 10, headers: Optional[Dict] = None):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        if headers:
            self.session.headers.update(headers)  # общие заголовки для всех запросов
    
    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("timeout", self.timeout)  # подставляем таймаут по умолчанию
        
        logger.info(f"{method} {url}")
        response = self.session.request(method, url, **kwargs)
        logger.info(f"Response status: {response.status_code}")
        
        return response
    
    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("GET", endpoint, **kwargs)
    
    def post(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("POST", endpoint, **kwargs)
    
    def put(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("PUT", endpoint, **kwargs)
    
    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("DELETE", endpoint, **kwargs)
    
    def patch(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("PATCH", endpoint, **kwargs)
```

### UsersAPIClient
```python
# clients/api_client.py
from clients.base_client import BaseAPIClient  # базовый HTTP-клиент с _request, get, post
from typing import Dict, Any, Optional  # аннотации типов
import requests  # для типов/вызовов при необходимости


class UsersAPIClient(BaseAPIClient):
    def __init__(self, base_url: str, token: Optional[str] = None):
        headers = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        super().__init__(base_url, headers=headers)
    
    def get_users(self, params: Optional[Dict] = None) -> Dict[str, Any]:
        response = self.get("/api/users", params=params)
        response.raise_for_status()
        return response.json()
    
    def get_user(self, user_id: int) -> Dict[str, Any]:
        response = self.get(f"/api/users/{user_id}")
        response.raise_for_status()
        return response.json()
    
    def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        response = self.post("/api/users", json=user_data)
        response.raise_for_status()
        return response.json()
    
    def update_user(self, user_id: int, user_data: Dict[str, Any]) -> Dict[str, Any]:
        response = self.put(f"/api/users/{user_id}", json=user_data)
        response.raise_for_status()
        return response.json()
    
    def delete_user(self, user_id: int) -> None:
        response = self.delete(f"/api/users/{user_id}")
        response.raise_for_status()
```

## Конфигурация для разных окружений

*Конфиг по окружениям (dev/staging/prod) позволяет одним набором тестов проверять разные стенды; переключение через ENV или переменные.*

### settings.py
```python
# config/settings.py
import os  # getenv
from dataclasses import dataclass  # декоратор для класса с полями
from typing import Dict

@dataclass
class EnvironmentConfig:
    base_url: str
    api_url: str
    username: str
    password: str

class DevConfig(EnvironmentConfig):
    base_url = "https://opensource-demo.orangehrmlive.com"
    api_url = "https://jsonplaceholder.typicode.com"
    username = os.getenv("DEV_USERNAME", "dev_user")
    password = os.getenv("DEV_PASSWORD", "dev_pass")

class StagingConfig(EnvironmentConfig):
    base_url = "https://opensource-demo.orangehrmlive.com"
    api_url = "https://jsonplaceholder.typicode.com"
    username = os.getenv("STAGING_USERNAME", "staging_user")
    password = os.getenv("STAGING_PASSWORD", "staging_pass")

class ProdConfig(EnvironmentConfig):
    base_url = "https://opensource-demo.orangehrmlive.com"
    api_url = "https://jsonplaceholder.typicode.com"
    username = os.getenv("PROD_USERNAME")
    password = os.getenv("PROD_PASSWORD")

ENV = os.getenv("ENV", "dev")
configs: Dict[str, EnvironmentConfig] = {
    "dev": DevConfig(),
    "staging": StagingConfig(),
    "prod": ProdConfig()
}

CONFIG = configs[ENV]
```

## Реализация API тестов

*Реализация API-тестов опирается на фикстуры (api_client, authenticated_api_client) и клиенты из предыдущих разделов; тесты вызывают методы клиента и проверяют ответы.*

### conftest.py для API
```python
# tests/conftest.py
import pytest  # fixture
from clients.api_client import UsersAPIClient  # клиент API пользователей
from config.settings import CONFIG  # настройки окружения (api_url и т.д.)

@pytest.fixture
def api_client():
    return UsersAPIClient(CONFIG.api_url)

@pytest.fixture
def authenticated_api_client(api_client):
    # Логин и получение токена
    login_response = api_client.post("/auth/login", json={
        "username": CONFIG.username,
        "password": CONFIG.password
    })
    token = login_response.json()["token"]
    
    # Создание клиента с токеном
    return UsersAPIClient(CONFIG.api_url, token=token)
```

### Тесты API
```python
# tests/api/test_users_api.py
import pytest  # fixture
import allure  # title, step
from clients.api_client import UsersAPIClient  # клиент для тестов (get_users, get_user)

@allure.title("Получение списка пользователей")
class TestUsersAPI:
    @allure.step("Получение всех пользователей")
    def test_get_all_users(self, api_client: UsersAPIClient):
        users = api_client.get_users()
        assert isinstance(users, list)
        assert len(users) > 0
    
    @allure.step("Получение пользователя по ID")
    def test_get_user_by_id(self, api_client: UsersAPIClient):
        user = api_client.get_user(1)
        assert user["id"] == 1
        assert "name" in user
        assert "email" in user
    
    @allure.step("Создание нового пользователя")
    def test_create_user(self, authenticated_api_client: UsersAPIClient):
        user_data = {
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123"
        }
        created_user = authenticated_api_client.create_user(user_data)
        assert created_user["name"] == user_data["name"]
        assert created_user["email"] == user_data["email"]
        assert "id" in created_user
    
    @allure.step("Обновление пользователя")
    def test_update_user(self, authenticated_api_client: UsersAPIClient):
        user_data = {"name": "Updated Name"}
        updated_user = authenticated_api_client.update_user(1, user_data)
        assert updated_user["name"] == user_data["name"]
    
    @allure.step("Удаление пользователя")
    def test_delete_user(self, authenticated_api_client: UsersAPIClient):
        authenticated_api_client.delete_user(1)
        # Проверка что пользователь удален
        with pytest.raises(Exception):
            authenticated_api_client.get_user(1)
```

## Интеграция всех изученных техник

*Интеграция валидаторов, фабрик данных и Allure в тесты даёт полноценный фреймворк: единые проверки, данные и отчётность.*

### Валидация ответов
```python
# utils/validators.py
from typing import Dict, Any, List  # аннотации типов
import jsonschema  # validate — проверка JSON по схеме; Draft7Validator и т.д.

def validate_user_schema(user: Dict[str, Any]):
    schema = {
        "type": "object",
        "properties": {
            "id": {"type": "integer"},
            "name": {"type": "string"},
            "email": {"type": "string", "format": "email"}
        },
        "required": ["id", "name", "email"]
    }
    jsonschema.validate(instance=user, schema=schema)

def validate_users_list(users: List[Dict[str, Any]]):
    assert isinstance(users, list)
    for user in users:
        validate_user_schema(user)
```

### Использование в тестах
```python
from utils.validators import validate_user_schema, validate_users_list  # проверка ответа API по схеме

def test_get_users_with_validation(api_client: UsersAPIClient):
    users = api_client.get_users()
    validate_users_list(users)
```

### Тестовые данные
```python
# data/test_data.py
from faker import Faker  # генерация тестовых данных

fake = Faker()

class TestDataFactory:
    @staticmethod
    def create_user_data():
        return {
            "name": fake.name(),
            "email": fake.email(),
            "password": fake.password()
        }
    
    @staticmethod
    def create_invalid_user_data():
        return {
            "name": "",
            "email": "invalid-email",
            "password": "123"
        }
```

### Использование Faker
```python
from data.test_data import TestDataFactory  # фабрика тестовых данных (пользователи и т.д.)

def test_create_user_with_fake_data(authenticated_api_client):
    user_data = TestDataFactory.create_user_data()
    created_user = authenticated_api_client.create_user(user_data)
    assert created_user["email"] == user_data["email"]
```

## Code review и рефакторинг

*Ревью и рефакторинг автотестов поддерживают качество кода: убирают дублирование, улучшают читаемость и соответствие стандартам (PEP 8, type hints).*

### Принципы рефакторинга
1. **DRY (Don't Repeat Yourself)** - избегание дублирования
2. **KISS (Keep It Simple, Stupid)** - простота решения
3. **SOLID принципы** - объектно-ориентированное проектирование
4. **Читаемость** - код должен быть понятен

### Примеры рефакторинга

#### До рефакторинга
```python
def test_create_user(api_client):
    user_data = {"name": "Test", "email": "test@example.com"}
    response = api_client.post("/api/users", json=user_data)
    assert response.status_code == 201
    assert response.json()["name"] == "Test"
```

#### После рефакторинга
```python
@pytest.fixture
def user_data():
    return TestDataFactory.create_user_data()

def test_create_user(authenticated_api_client, user_data):
    with allure.step("Создание пользователя"):
        created_user = authenticated_api_client.create_user(user_data)
    
    with allure.step("Проверка созданного пользователя"):
        validate_user_schema(created_user)
        assert created_user["email"] == user_data["email"]
```

### Чеклист для code review
- [ ] Код следует PEP 8
- [ ] Используются фикстуры для переиспользования
- [ ] Тесты независимы друг от друга
- [ ] Есть обработка ошибок
- [ ] Используется Allure для отчетности
- [ ] Тесты параметризованы где нужно
- [ ] Нет хардкода значений
- [ ] Есть валидация ответов

## Практические примеры

*Примеры показывают полный flow (создание → получение → обновление → удаление) и негативные сценарии — так выглядят готовые API-тесты во фреймворке.*

### Полный пример API теста
```python
# tests/api/test_complete_user_flow.py
import pytest  # fixture
import allure  # step, title
from clients.api_client import UsersAPIClient
from utils.validators import validate_user_schema  # проверка ответа по JSON Schema
from data.test_data import TestDataFactory  # фабрика тестовых данных (пользователи и т.д.)

@allure.title("Полный flow работы с пользователями")
class TestUserFlow:
    @allure.step("Создание пользователя")
    def test_create_user_flow(self, authenticated_api_client: UsersAPIClient):
        # Создание
        user_data = TestDataFactory.create_user_data()
        created_user = authenticated_api_client.create_user(user_data)
        validate_user_schema(created_user)
        user_id = created_user["id"]
        
        # Получение
        retrieved_user = authenticated_api_client.get_user(user_id)
        assert retrieved_user["email"] == user_data["email"]
        
        # Обновление
        updated_data = {"name": "Updated Name"}
        updated_user = authenticated_api_client.update_user(user_id, updated_data)
        assert updated_user["name"] == updated_data["name"]
        
        # Удаление
        authenticated_api_client.delete_user(user_id)
        
        # Проверка удаления
        with pytest.raises(Exception):
            authenticated_api_client.get_user(user_id)
```

### Пример с негативными тестами
```python
@allure.title("Негативные тесты API")
class TestNegativeScenarios:
    def test_create_user_without_auth(self, api_client: UsersAPIClient):
        user_data = TestDataFactory.create_user_data()
        response = api_client.post("/api/users", json=user_data)
        assert response.status_code == 401
    
    def test_create_user_with_invalid_data(self, authenticated_api_client: UsersAPIClient):
        invalid_data = TestDataFactory.create_invalid_user_data()
        response = authenticated_api_client.post("/api/users", json=invalid_data)
        assert response.status_code == 422
    
    def test_get_nonexistent_user(self, api_client: UsersAPIClient):
        with pytest.raises(Exception):
            api_client.get_user(99999)
```

---

## Распространённые ошибки и на что обратить внимание

- **Архитектура «на вырост»:** не усложняйте структуру без нужды. Папки config, clients, pages, tests, utils достаточны для старта; components, отдельные модули под каждую страницу добавляйте, когда появляется реальное дублирование или сложность.
- **Циклические импорты:** при импорте config из clients, а clients из tests или из config — возможен цикл. Конфиг должен быть «нижним» слоем (никто его не импортирует для инициализации). При появлении ImportError проверьте цепочку импортов.
- **Валидация и реальное API:** JSON Schema должна соответствовать фактическому ответу API (типы, обязательные поля). На JSONPlaceholder у пользователя есть id, name, username, email и др. — сверяйте с **docs/JSONPlaceholder_API.md**. Лишние required-поля в схеме приведут к падению валидации.
- **Фабрики данных и API:** данные из фабрики (Faker и т.п.) должны соответствовать тому, что принимает API (формат email, обязательные поля). Иначе тесты создания/обновления будут падать с 400/422.
- **Негативные тесты и коды ответов:** на реальном API коды ошибок могут отличаться (401, 403, 404, 422). Проверяйте документацию; в тестах проверяйте именно ожидаемый код и при необходимости тело ошибки.
- **Ревью и рефакторинг:** при объединении дублирующегося кода не ломайте существующие тесты. Рефакторите по шагам: вынесли общий метод → запустили тесты → зафиксировали. Так проще найти причину падения.
