# Урок 4: HTTP, REST API и основы работы с requests

## HTTP методы

*В автотестах API мы постоянно используем HTTP методы: GET для проверки получения данных, POST/PUT для создания и обновления, DELETE для удаления; от выбора метода зависит корректность сценария.*

**HTTP (HyperText Transfer Protocol)** - это протокол передачи данных в интернете. HTTP определяет, как клиент (браузер или приложение) запрашивает данные у сервера и как сервер отвечает на эти запросы. HTTP методы указывают, какое действие нужно выполнить с ресурсом.

### Основные HTTP методы
- **GET** - получение данных (idempotent, безопасный)
- **POST** - создание нового ресурса
- **PUT** - полное обновление ресурса (idempotent)
- **PATCH** - частичное обновление ресурса
- **DELETE** - удаление ресурса (idempotent)

### Характеристики методов
- **Idempotent** - повторный запрос дает тот же результат
- **Safe** - не изменяет состояние сервера

## HTTP статус коды

*В автотестах по статус-коду проверяют успех (200, 201) или ожидаемую ошибку (404, 422, 401); это базовая валидация каждого API-запроса.*

### 2xx - Успешные запросы
- **200 OK** - запрос успешен
- **201 Created** - ресурс создан
- **204 No Content** - успешно, но без тела ответа

### 4xx - Ошибки клиента
- **400 Bad Request** - неверный запрос
- **401 Unauthorized** - требуется аутентификация
- **403 Forbidden** - доступ запрещен
- **404 Not Found** - ресурс не найден
- **422 Unprocessable Entity** - ошибка валидации

### 5xx - Ошибки сервера
- **500 Internal Server Error** - внутренняя ошибка сервера
- **502 Bad Gateway** - ошибка шлюза
- **503 Service Unavailable** - сервис недоступен

## Headers и Body

*В тестах API заголовки задают Content-Type, Authorization (токен), а тело запроса — данные для создания/обновления; без этого запросы не пройдут или вернут ошибку.*

### Headers (заголовки)
```python
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer token123",
    "User-Agent": "MyApp/1.0"
}
```

### Body (тело запроса)
- **JSON** - наиболее распространенный формат
- **Form Data** - для форм
- **XML** - реже используется
- **Binary** - для файлов

## REST принципы

*Понимание REST нужно, чтобы правильно строить URL и выбирать методы в тестах API и чтобы ожидать предсказуемое поведение сервиса (статусы, форма ответов).*

**REST (Representational State Transfer)** - это архитектурный стиль для проектирования веб-сервисов. REST API - это способ взаимодействия с сервером через HTTP запросы, где каждый ресурс имеет уникальный URL, а операции выполняются стандартными HTTP методами (GET, POST, PUT, DELETE).

### Основные принципы REST
1. **Stateless** - сервер не хранит состояние клиента
2. **Resource-based** - работа с ресурсами через URL
3. **HTTP методы** - использование стандартных HTTP методов
4. **Representation** - данные в формате JSON/XML
5. **Uniform Interface** - единообразный интерфейс

### Примеры RESTful URL
```
GET    /users             - получить список пользователей (на JSONPlaceholder — 10 шт.)
GET    /users/1           - получить пользователя с id=1
POST   /users             - создать пользователя (фейк: данные не сохраняются)
PUT    /users/1           - обновить пользователя с id=1
DELETE /users/1           - удалить пользователя с id=1
```

## Документация API

*Документация API (Swagger/OpenAPI) — источник истины для автотестов: оттуда берут эндпоинты, форматы запросов/ответов и коды ошибок.*

### Swagger/OpenAPI
- Swagger UI - интерактивная документация
- OpenAPI спецификация - стандарт описания API
- Автоматическая генерация документации

### Пример использования
```python
# Базовый URL API
BASE_URL = "https://jsonplaceholder.typicode.com"

# Endpoints из документации
USERS_ENDPOINT = "/users"
USER_ENDPOINT = "/users/{user_id}"
```

## Установка библиотеки requests

*requests — основная библиотека для API-автотестов на Python: ею отправляют запросы, проверяют ответы и заголовки; без неё тестирование API вручную в коде было бы неудобно.*

**requests** - это популярная Python библиотека для выполнения HTTP запросов. Она предоставляет простой и интуитивный API для работы с HTTP, упрощая отправку запросов, работу с заголовками, обработку ответов и ошибок.

```bash
pip install requests
```

### Проверка установки
```python
import requests  # после установки: pip install requests
print(requests.__version__)  # вывод версии библиотеки (например 2.31.0)
```

## GET запросы

*GET в автотестах используют для проверки получения ресурсов: список сущностей, одна сущность по id; проверяют статус и тело ответа.*

### Базовый GET запрос
```python
# Как работает: requests.get(url) отправляет HTTP GET, возвращает объект Response с атрибутами status_code, headers, text, json().
# Зачем: получать данные с API (список сущностей, одна по id); в тестах проверяем код и тело ответа.
# Применение: GET /users для проверки списка, GET /users/1 для проверки одного пользователя; затем assert response.status_code == 200 и проверка response.json().

import requests  # библиотека для HTTP-запросов: get, post, put, delete, Session, Response

response = requests.get("https://jsonplaceholder.typicode.com/users")  # GET-запрос, возвращает объект Response
print(response.status_code)   # код ответа (200, 404 и т.д.)
print(response.json())        # тело ответа, распарсенное как dict/list
```

### GET с параметрами
```python
params = {"page": 1, "limit": 10}  # параметры добавятся в URL как ?page=1&limit=10
response = requests.get("https://jsonplaceholder.typicode.com/users", params=params)  # GET с query-параметрами
```

### GET с headers
```python
headers = {"Authorization": "Bearer token123"}  # заголовок с токеном для доступа к API
response = requests.get("https://jsonplaceholder.typicode.com/users", headers=headers)  # GET с заголовком Authorization
```

## POST запросы

*POST в тестах проверяет создание ресурсов (пользователь, заказ); передаём тело запроса и проверяем 201 и содержимое ответа.*

### POST с JSON
```python
# Как работает: json= принимает dict; requests сам сериализует его в JSON и ставит заголовок Content-Type: application/json. Сервер получает JSON в теле запроса.
# Зачем: создание ресурсов (пользователь, заказ) почти всегда через POST с JSON; в тестах проверяем 201 и содержимое ответа (id, вернувшиеся поля).
# Применение: создание тестового пользователя перед сценарием; тесты на создание сущности; подготовка данных через API.

data = {"name": "Иван", "username": "ivan", "email": "ivan@example.com"}  # тело запроса (поля как у User на JSONPlaceholder)
    response = requests.post(
    "https://jsonplaceholder.typicode.com/users",
    json=data   # json= автоматически кодирует dict в JSON и ставит Content-Type
)
```

### POST с form data
```python
data = {"name": "Иван", "username": "ivan", "email": "ivan@example.com"}
    response = requests.post(
    "https://jsonplaceholder.typicode.com/users",
    data=data   # data= отправляет как form (application/x-www-form-urlencoded)
)
```

## PUT и DELETE запросы

*PUT/DELETE в тестах проверяют обновление и удаление; часто сценарий: создать через POST, обновить через PUT, проверить через GET, удалить через DELETE.*

### PUT запрос
```python
data = {"name": "Иван Петров", "email": "ivan@example.com"}  # данные для обновления
response = requests.put(
    "https://jsonplaceholder.typicode.com/users/1",  # URL ресурса с id
    json=data                           # тело запроса (обновлённые поля)
)
```

### DELETE запрос
```python
response = requests.delete("https://jsonplaceholder.typicode.com/users/1")  # удаление ресурса с id=1
```

## Работа с headers

*В автотестах заголовки задают тип тела (application/json), токен авторизации и при необходимости кастомные заголовки API.*

### Установка headers
```python
headers = {
    "Content-Type": "application/json",   # тип тела запроса/ответа
    "Authorization": "Bearer token123",   # токен для авторизованных запросов
    "X-Custom-Header": "value"             # произвольный заголовок API
}
response = requests.get(url, headers=headers)  # заголовки передаются в каждый запрос
```

### Получение headers ответа
```python
response = requests.get(url)              # выполняем запрос
print(response.headers)                   # объект с заголовками ответа
print(response.headers.get("Content-Type"))  # значение конкретного заголовка
```

## Работа с JSON

*Большинство API принимают и возвращают JSON; в тестах нужно уметь отправлять dict как JSON и парсить response.json() для проверок.*

### Отправка JSON
```python
data = {"key": "value"}                   # словарь будет сериализован в JSON
response = requests.post(url, json=data)  # json= ставит Content-Type и кодирует body
```

### Получение JSON
```python
response = requests.get(url)   # выполняем запрос
data = response.json()        # парсит response.text как JSON, возвращает dict или list
```

### Обработка ошибок парсинга
```python
try:
    data = response.json()  # если тело не JSON — будет ValueError
except ValueError:
    print("Ответ не является валидным JSON")
```

## Обработка ответов

*В тестах по response проверяют status_code, headers и body (response.json()); это основа любых проверок после API-запроса.*

### Базовые свойства response
```python
# Как работает: после запроса получаем объект Response: status_code — число, headers — заголовки, .text — тело как строка, .json() парсит JSON в dict/list, .elapsed — время выполнения.
# Зачем: в тестах мы всегда проверяем статус и часто — тело ответа; по headers можно проверить Content-Type, по elapsed — что ответ пришёл вовремя.
# Применение: assert response.status_code == 200; data = response.json(); assert data["id"] == 1; проверка response.headers.get("Content-Type").

response = requests.get(url)
print(response.status_code)      # HTTP-код (200, 404, 500 и т.д.)
print(response.headers)          # заголовки ответа (dict-like объект)
print(response.text)             # тело ответа как строка (для текста/HTML)
print(response.json())           # тело как dict/list (для JSON); парсит .text
print(response.content)          # тело как bytes (для бинарных данных)
print(response.url)              # итоговый URL (после редиректов)
print(response.elapsed)           # время выполнения запроса (timedelta)
```

### Проверка статуса
```python
response = requests.get(url)
if response.status_code == 200:    # успешный ответ
    print("Успешно")
elif response.status_code == 404:  # ресурс не найден
    print("Не найдено")
else:
    print(f"Ошибка: {response.status_code}")
```

### Использование raise_for_status()
```python
# Как работает: если status_code в диапазоне 4xx или 5xx — вызывается исключение requests.HTTPError; иначе метод ничего не делает.
# Зачем: не проверять вручную if response.status_code != 200; один вызов — и при ошибке тест упадёт с понятным исключением, можно перехватить и проверить код.
# Применение: после каждого «ожидаем успех» запроса (get, post); в API-клиенте в _request перед return response; в тестах при проверке ошибок — ловим HTTPError и assert e.response.status_code == 404.

response = requests.get(url)
response.raise_for_status()  # при 4xx/5xx бросает HTTPError; при 2xx ничего не делает
```

## Таймауты и retry логика

*Таймауты и retry в тестах защищают от зависаний и временных сбоев сети; особенно важно в CI и при нестабильном окружении.*

### Таймауты
```python
# Таймаут для всего запроса (секунды)
response = requests.get(url, timeout=5)  # через 5 сек запрос прервётся

# Разные таймауты: (connect, read) — время на подключение и на чтение ответа
response = requests.get(url, timeout=(3, 10))  # 3 сек на connect, 10 на read
```

### Retry логика
```python
from requests.adapters import HTTPAdapter  # адаптер для настройки retry и пула соединений
from requests.packages.urllib3.util.retry import Retry  # стратегия повторов (total, backoff, status_forcelist)

retry_strategy = Retry(
    total=3,                              # максимум 3 повторные попытки
    backoff_factor=1,                     # пауза между попытками (1, 2, 4 сек)
    status_forcelist=[429, 500, 502, 503, 504]  # при этих кодах делать retry
)

adapter = HTTPAdapter(max_retries=retry_strategy)  # адаптер с нашей стратегией
session = requests.Session()
session.mount("http://", adapter)   # подключаем адаптер для http
session.mount("https://", adapter)  # и для https

response = session.get(url)  # запрос через сессию с автоматическим retry
```

## Создание базового теста

*Базовый API-тест: запрос + проверка статуса и (при необходимости) тела; на этом строятся все сценарии автотестов API.*

### Простой тест
```python
import pytest  # assert, фикстуры
import requests  # get, post; response.status_code, response.json()

def test_get_users():
    response = requests.get("https://jsonplaceholder.typicode.com/users")
    assert response.status_code == 200
    assert isinstance(response.json(), list)  # response.json() парсит тело ответа в объект Python; isinstance проверяет, что это список (массив пользователей); assert падает, если тип другой
```

### Тест с использованием pytest
```python
import pytest  # assert
import requests  # get, Response

BASE_URL = "https://jsonplaceholder.typicode.com"  # базовый URL API

def test_get_user():
    user_id = 1
    response = requests.get(f"{BASE_URL}/users/{user_id}")  # f-строка подставляет user_id в URL
    
    assert response.status_code == 200   # ожидаем успешный ответ
    data = response.json()              # парсим тело ответа
    assert data["id"] == user_id         # проверяем, что id совпадает с запрошенным
    assert "name" in data                # проверяем наличие поля name
    assert "email" in data               # проверяем наличие поля email
```

## Валидация статус кодов

*Проверка статус-кодов — обязательная часть API-тестов: успех и ожидаемые ошибки (404, 422 и т.д.) проверяют явно.*

```python
def test_status_codes():                  # проверка разных HTTP-кодов
    # Успешный запрос
    response = requests.get(f"{BASE_URL}/users/1")  # запрос существующего пользователя
    assert response.status_code == 200    # ожидаем 200 OK
    
    # Не найден
    response = requests.get(f"{BASE_URL}/users/999")  # несуществующий id
    assert response.status_code == 404    # ожидаем 404 Not Found
    
    # Ошибка валидации
    response = requests.post(f"{BASE_URL}/users", json={})  # пустое тело
    # На JSONPlaceholder часто возвращается 201; в реальных API при пустом теле обычно 400 или 422 — проверяйте статус под ваш API
```

## Валидация структуры ответа

*В тестах проверяют наличие обязательных полей и типы данных в ответе, чтобы ловить поломки контракта API.*

```python
def test_response_structure():            # проверка структуры ответа API
    response = requests.get(f"{BASE_URL}/users/1")
    assert response.status_code == 200
    
    data = response.json()                # парсим тело ответа
    # Проверка наличия обязательных полей
    assert "id" in data                   # ключ "id" должен быть в ответе
    assert "name" in data                 # ключ "name" обязателен
    assert "email" in data                # ключ "email" обязателен
    
    # Проверка типов
    assert isinstance(data["id"], int)     # id — целое число
    assert isinstance(data["name"], str)  # name — строка
    assert isinstance(data["email"], str) # email — строка
```

## Валидация данных

*Проверка значений полей (диапазоны, форматы, бизнес-правила) дополняет проверку структуры и ловит логические ошибки API.*

```python
def test_user_data():                   # проверка значений полей пользователя
    response = requests.get(f"{BASE_URL}/users/1")
    data = response.json()              # тело ответа как словарь
    
    # Проверка значений
    assert data["id"] > 0               # id должен быть положительным
    assert len(data["name"]) > 0        # имя не пустое
    assert "@" in data["email"]         # в email есть символ @
    
    # Проверка формата email
    import re                           # модуль для регулярных выражений
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'  # regex для email
    assert re.match(email_pattern, data["email"])  # строка должна соответствовать шаблону
```

## Обработка ошибок

*В тестах обрабатывают HTTP- и сетевые ошибки, чтобы тест падал с понятным сообщением или ожидаемо проходил (например, при проверке 404).*

### Базовая обработка
```python
def test_with_error_handling():         # тест с перехватом HTTP-ошибки
    try:
        response = requests.get(f"{BASE_URL}/users/999")  # запрос несуществующего id
        response.raise_for_status()     # при 404 выбросит HTTPError
    except requests.exceptions.HTTPError as e:  # перехватываем HTTPError
        assert e.response.status_code == 404    # проверяем, что именно 404
```

### Обработка сетевых ошибок
```python
def test_network_errors():              # тест с перехватом сетевых ошибок
    try:
        response = requests.get("https://invalid-url.com", timeout=1)  # запрос с коротким таймаутом
    except requests.exceptions.Timeout:           # истёк таймаут
        print("Таймаут запроса")
    except requests.exceptions.ConnectionError:   # не удалось подключиться (DNS, сеть)
        print("Ошибка подключения")
    except requests.exceptions.RequestException as e:  # базовая ошибка requests
        print(f"Общая ошибка: {e}")
```

## Базовые классы для запросов

*Базовый класс с _request/get/post/put/delete уменьшает дублирование и единообразит работу с API; на его основе строят конкретные клиенты (пользователи, заказы и т.д.), которые просто вызывают get/post и не повторяют логику запросов.*

Сначала вводим **базовый** класс: он умеет делать любой HTTP-запрос по методу и эндпоинту. Конкретные клиенты будут наследовать его и добавлять методы вроде `get_users()`, `create_user()`.

### Базовый класс
```python
# Как работает: один метод _request выполняет любой HTTP-запрос; get/post/put/delete просто вызывают _request с нужным методом. Сессия хранит cookies и общие headers.
# Зачем: не повторять склейку URL, вызов session.request и raise_for_status в каждом методе; все конкретные клиенты наследуют и вызывают self.get("/users") и т.д.
# Применение: BaseAPIClient в проекте — один раз; UsersAPIClient, OrdersAPIClient наследуют и добавляют только методы вида get_users(), create_order().

class BaseAPIClient:
    def __init__(self, base_url, headers=None):
        self.base_url = base_url                    # сохраняем базовый URL
        self.session = requests.Session()           # одна сессия на все запросы
        if headers:
            self.session.headers.update(headers)     # общие заголовки для всех запросов
    
    def _request(self, method, endpoint, **kwargs):  # общий метод: method = "GET", "POST" и т.д.
        url = f"{self.base_url}{endpoint}"           # склеиваем base_url и путь (/users, /users/1)
        response = self.session.request(method, url, **kwargs)  # выполняем запрос
        response.raise_for_status()                 # при 4xx/5xx — исключение
        return response                              # возвращаем Response (тест сам вызовет .json() при необходимости)
    
    def get(self, endpoint, **kwargs):
        return self._request("GET", endpoint, **kwargs)   # GET-запрос
    
    def post(self, endpoint, **kwargs):
        return self._request("POST", endpoint, **kwargs)  # POST-запрос
    
    def put(self, endpoint, **kwargs):
        return self._request("PUT", endpoint, **kwargs)    # PUT-запрос
    
    def delete(self, endpoint, **kwargs):
        return self._request("DELETE", endpoint, **kwargs)  # DELETE-запрос
```

## Централизованная конфигурация

*Общая конфигурация (BASE_URL, таймауты, заголовки) в одном месте позволяет переключать окружения и не дублировать настройки в тестах и клиентах.*

### Конфигурационный файл
```python
# config.py — все настройки в одном месте, легко менять для dev/stage/prod
BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 10
DEFAULT_HEADERS = {
    "Content-Type": "application/json"  # по умолчанию отправляем и ожидаем JSON
}
```

### Использование конфигурации в базовом клиенте
Базовый клиент создаётся с параметрами из конфига; конкретные клиенты (см. ниже) получают их при инициализации.

```python
from config import BASE_URL, TIMEOUT, DEFAULT_HEADERS  # константы из config.py

# Создание базового клиента с настройками из конфига
client = BaseAPIClient(BASE_URL, headers=DEFAULT_HEADERS)
response = client.get("/users")  # запрос через базовый метод
response.raise_for_status()
data = response.json()
```

## Page Object Model для API

*Конкретный API-клиент наследует базовый и добавляет методы под эндпоинты (get_users, create_user); в тестах вызывают эти методы вместо прямых get/post — так код тестов не зависит от URL и способа отправки.*

Теперь строим **конкретный** клиент для работы с пользователями: он наследует `BaseAPIClient` и просто дергает `self.get()`, `self.post()` с нужными путями.

### API Client класс (на базе BaseAPIClient)
```python
from config import BASE_URL, TIMEOUT, DEFAULT_HEADERS  # конфиг для инициализации клиента

class UsersAPIClient(BaseAPIClient):  # наследуем базовый класс
    def __init__(self, base_url=None, headers=None):
        base_url = base_url or BASE_URL
        headers = headers or DEFAULT_HEADERS
        super().__init__(base_url, headers)  # инициализация базового клиента
        self.session.timeout = TIMEOUT       # таймаут из конфига (если нужен)
    
    def get_users(self):
        response = self.get("/users")        # дергаем базовый метод get
        response.raise_for_status()
        return response.json()
    
    def get_user(self, user_id):
        response = self.get(f"/users/{user_id}")
        response.raise_for_status()
        return response.json()
    
    def create_user(self, user_data):
        response = self.post("/users", json=user_data)  # базовый post
        response.raise_for_status()
        return response.json()
```

### Использование в тестах
```python
@pytest.fixture
def api_client():  # фикстура создаёт клиент один раз на тест
    return UsersAPIClient()  # BASE_URL и заголовки подставятся из config

def test_get_users(api_client):  # api_client подставится из фикстуры
    users = api_client.get_users()   # вызываем метод клиента вместо requests напрямую
    assert isinstance(users, list)   # проверяем, что вернулся список
```

## Практические примеры

*Ниже — полный пример, который собирает вместе конфиг, базовый клиент, конкретный UsersAPIClient и тесты: так выглядят реальные API-тесты в проекте.*

### Пример: Полный тест API (конфиг + базовый класс + клиент)
Используем публичный тестовый API (jsonplaceholder). В проекте вместо него будет ваш config и ваш базовый клиент.

```python
# config.py
BASE_URL = "https://jsonplaceholder.typicode.com"  # тестовый публичный API
TIMEOUT = 10
DEFAULT_HEADERS = {"Content-Type": "application/json"}

# clients/base_client.py
import requests  # Session, request, Response

class BaseAPIClient:
    def __init__(self, base_url, headers=None):
        self.base_url = base_url.rstrip("/")       # убираем слэш в конце, чтобы не было двойного //
        self.session = requests.Session()
        if headers:
            self.session.headers.update(headers)

    def _request(self, method, endpoint, **kwargs):
        url = f"{self.base_url}{endpoint}"
        return self.session.request(method, url, **kwargs)

    def get(self, endpoint, **kwargs):
        return self._request("GET", endpoint, **kwargs)

    def post(self, endpoint, **kwargs):
        return self._request("POST", endpoint, **kwargs)

# clients/users_client.py
from config import BASE_URL, DEFAULT_HEADERS  # константы из config
from clients.base_client import BaseAPIClient  # базовый класс с get/post

class UsersAPIClient(BaseAPIClient):
    def __init__(self, base_url=BASE_URL, headers=DEFAULT_HEADERS):
        super().__init__(base_url, headers)       # инициализация базового клиента

    def get_users(self):
        r = self.get("/users")                    # вызов базового метода get
        r.raise_for_status()
        return r.json()

    def get_user(self, user_id):
        r = self.get(f"/users/{user_id}")
        r.raise_for_status()
        return r.json()

    def create_user(self, data):
        r = self.post("/users", json=data)        # вызов базового метода post
        r.raise_for_status()
        return r.json()

# tests/test_users_api.py
import pytest  # fixture
from clients.users_client import UsersAPIClient  # клиент для тестов

@pytest.fixture
def api_client():  # фикстура: клиент создаётся один раз на тест
    return UsersAPIClient()

class TestUsersAPI:
    def test_get_all_users(self, api_client):
        users = api_client.get_users()            # получаем список через клиент
        assert isinstance(users, list)
        assert len(users) > 0
        assert "id" in users[0] and "email" in users[0]

    def test_get_user_by_id(self, api_client):
        user = api_client.get_user(1)             # один пользователь по id
        assert user["id"] == 1
        assert "name" in user
        assert "email" in user

    def test_create_user(self, api_client):
        data = {"name": "Test User", "username": "testuser", "email": "test@example.com"}  # поля User на JSONPlaceholder
        created = api_client.create_user(data)   # создание через клиент
        assert created["name"] == data["name"]
        assert created["email"] == data["email"]
```

---

## Применение в нашем фреймворке

Ниже — пошаговая инструкция: создаём фреймворк с нуля в папке `framework`, от структуры папок до первого работающего API-теста. Выполняйте шаги по порядку; в следующих уроках мы будем возвращаться в эту же папку и дополнять её.

**Перед началом (рекомендуется):** откройте в браузере Swagger вашего тестового API (или, например, https://jsonplaceholder.typicode.com — у него нет Swagger, но есть GET https://jsonplaceholder.typicode.com/users). Посмотрите, что возвращает эндпоинт списка пользователей — какие поля в ответе. Это пригодится для assert в тесте.

---

**1.** Перейдите в корень вашего проекта и откройте папку **`framework`** (её мы создали на Уроках 2–3). Все следующие шаги выполняются внутри этой папки.

**2.** В терминале перейдите в `framework`:  
`cd framework`

**3.** Создайте виртуальное окружение:  
`python -m venv venv`

**4.** Активируйте виртуальное окружение:  
- Windows: `venv\Scripts\activate`  
- Linux/macOS: `source venv/bin/activate`  
В начале строки терминала должно появиться `(venv)`.

**5.** Установите библиотеки:  
`pip install requests pytest`

**6.** Создайте файл **`requirements.txt`** в папке `framework` со содержимым:
```
requests>=2.28.0
pytest>=7.0.0
```
Так зависимости зафиксированы — на другой машине достаточно выполнить `pip install -r requirements.txt`.

**7.** Создайте папку **`config`**. Внутри неё создайте пустой файл **`config/__init__.py`** (чтобы Python считал `config` пакетом).

**8.** Создайте файл **`config/settings.py`**. В нём задайте константы (подставьте свой BASE_URL тестового API или используйте пример):
```python
BASE_URL = "https://jsonplaceholder.typicode.com"  # замените на URL вашего тестового API
TIMEOUT = 10
DEFAULT_HEADERS = {"Content-Type": "application/json"}
```

**9.** Создайте папку **`clients`** и в ней файл **`clients/__init__.py`** (пустой).

**10.** Создайте файл **`clients/base_client.py`**. Реализуйте класс `BaseAPIClient` из раздела «Базовые классы для запросов» выше: конструктор с `base_url` и `headers`, метод `_request(method, endpoint, **kwargs)`, методы `get`, `post`, `put`, `delete`.

**11.** Создайте файл **`clients/users_client.py`**. Реализуйте класс `UsersAPIClient(BaseAPIClient)`: в конструкторе вызовите `super().__init__(base_url, headers)` с параметрами из `config.settings` (BASE_URL, DEFAULT_HEADERS). Добавьте методы `get_users()`, `get_user(user_id)`, `create_user(data)` — внутри вызывайте `self.get(...)` и `self.post(...)`, парсите ответ через `response.json()` и при необходимости `raise_for_status()`.

**12.** Создайте папку **`tests`**, в ней файлы **`tests/__init__.py`** (пустой) и **`tests/conftest.py`**. В `conftest.py` добавьте фикстуру `api_client`: она должна создавать и возвращать экземпляр `UsersAPIClient()` (с параметрами из config).

**13.** Создайте папку **`tests/api`** и в ней **`tests/api/__init__.py`** (пустой).

**14.** Создайте файл **`tests/api/test_users_api.py`**. Напишите минимум один тест, например: получить список пользователей через `api_client.get_users()`, проверить, что ответ — список и в первом элементе есть поля `id` и `email` (или те, что есть в вашем API). Используйте фикстуру `api_client` как аргумент теста.

**15.** В корне `framework` создайте файл **`pytest.ini`**:
```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_functions = test_*
```

**16.** В терминале из папки `framework` (с активированным venv) выполните:  
`pytest -v`  
Убедитесь, что тест(ы) проходят. Если API недоступен или URL неверный — исправьте `BASE_URL` в `config/settings.py` и запустите тесты снова.

---

После этого урока у вас есть рабочий фреймворк: папка `framework` с venv, config, клиентами и первыми API-тестами. На следующем уроке мы продолжим развивать этот же проект (аутентификация, валидация, тестовые данные, отчёты).

---

## Распространённые ошибки и на что обратить внимание

- **URL и слэши:** лишний слэш в конце `base_url` или двойной слэш в эндпоинте ломает запрос. Либо `BASE_URL` без завершающего `/`, либо при склейке следите за `f"{base_url.rstrip('/')}/{path.lstrip('/')}"`.
- **Проверка ответа:** без `response.raise_for_status()` или проверки `status_code` тест может «проходить» при 4xx/5xx. Либо вызывайте `raise_for_status()`, либо явно проверяйте `assert response.status_code == 200`.
- **Headers:** для JSON обычно нужен `Content-Type: application/json`. Без него сервер может не распарсить body; при POST/PUT передавайте `json=data` в requests (библиотека сама поставит заголовок и сериализует данные).
- **Таймаут:** запросы без `timeout` могут висеть при недоступности сервера. Всегда задавайте разумный timeout (например, 10–30 сек) в конфиге или в каждом запросе.
- **Импорт конфига и клиентов:** при `ImportError` проверьте, что запускаете pytest из корня `framework`, что есть `config/__init__.py` и `clients/__init__.py`, и что в `config/settings.py` нет циклических импортов.
- **Структура ответа API:** поля в ответе (id, email, name) зависят от конкретного API. Сверяйтесь с документацией или с реальным ответом; проверка несуществующего поля даёт KeyError или неверный тест.
