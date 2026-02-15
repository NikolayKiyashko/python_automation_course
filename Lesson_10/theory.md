# Урок 10: Управление конфигурацией, данными, логированием и отчетностью

## Конфигурационные файлы

*Конфиг в YAML/JSON хранит URL, таймауты, настройки браузера в одном месте; в автотестах это позволяет менять окружение без правок кода.*

### YAML конфигурация
```yaml
# config.yaml
environments:
  dev:
    base_url: "https://opensource-demo.orangehrmlive.com"
    api_url: "https://jsonplaceholder.typicode.com"
  staging:
    base_url: "https://opensource-demo.orangehrmlive.com"
    api_url: "https://jsonplaceholder.typicode.com"
  prod:
    base_url: "https://opensource-demo.orangehrmlive.com"
    api_url: "https://jsonplaceholder.typicode.com"

browser:
  headless: true
  viewport:
    width: 1920
    height: 1080
  timeout: 30000
```

### Чтение YAML
```python
import yaml  # safe_load — парсинг YAML-файла в dict (без выполнения кода)

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)     # парсит YAML в dict (safe_load — без выполнения кода)

base_url = config["environments"]["dev"]["base_url"]  # вложенный доступ к значению
```

### JSON конфигурация
```json
{
  "environments": {
    "dev": {
      "base_url": "https://opensource-demo.orangehrmlive.com",
      "api_url": "https://jsonplaceholder.typicode.com"
    }
  },
  "browser": {
    "headless": true,
    "viewport": {
      "width": 1920,
      "height": 1080
    }
  }
}
```

### Чтение JSON
```python
import json  # load — чтение JSON из файла в dict/list

with open("config.json", "r") as f:
    config = json.load(f)          # загружает JSON из файла в dict
```

## Переменные окружения

*Переменные окружения (.env) хранят секреты и окружение (логин, пароль, URL) вне кода; в тестах так безопасно подставлять значения для dev/staging/prod.*

### .env файл
```env
# .env (для E2E Orange HRM — креды со страницы авторизации, см. docs/OrangeHRM_E2E.md)
ENV=dev
BASE_URL=https://opensource-demo.orangehrmlive.com
API_URL=https://jsonplaceholder.typicode.com
USERNAME=Admin
PASSWORD=admin123
HEADLESS=true
```

### Использование python-dotenv
```python
# Как работает: load_dotenv() читает файл .env и добавляет пары KEY=VALUE в os.environ; os.getenv("KEY") потом возвращает значение. .env обычно не коммитят (секреты).
# Зачем: хранить URL, логины, пароли и флаги (HEADLESS) вне кода; один и тот же код работает на разных машинах и окружениях (dev/stage/prod) за счёт разного .env.
# Применение: BASE_URL, API_KEY, тестовый логин/пароль; переключение headless/headed; в CI переменные задают через настройки пайплайна, не через .env.

from dotenv import load_dotenv  # загружает переменные из .env в os.environ
import os  # getenv — получить переменную окружения

load_dotenv()                      # читает .env и добавляет переменные в os.environ

BASE_URL = os.getenv("BASE_URL")   # получить значение; если нет — None
USERNAME = os.getenv("USERNAME")
PASSWORD = os.getenv("PASSWORD")
```

### Установка
```bash
pip install python-dotenv
```

## Разные окружения

*Разные конфиги для dev/staging/prod дают один и тот же набор тестов против разных стендов; переключение через ENV или параметр.*

### Конфигурация через классы
```python
# config/settings.py
import os  # getenv
from dataclasses import dataclass  # декоратор для класса с автоматическим __init__ и полями

@dataclass
class EnvironmentConfig:           # dataclass — класс с автоматическим __init__
    base_url: str
    api_url: str
    username: str
    password: str

class DevConfig(EnvironmentConfig):  # наследник с конкретными значениями для dev
    base_url = "https://opensource-demo.orangehrmlive.com"
    api_url = "https://jsonplaceholder.typicode.com"
    username = "dev_user"
    password = "dev_pass"

class StagingConfig(EnvironmentConfig):
    base_url = "https://opensource-demo.orangehrmlive.com"
    api_url = "https://jsonplaceholder.typicode.com"
    username = "staging_user"
    password = "staging_pass"

class ProdConfig(EnvironmentConfig):
    base_url = "https://opensource-demo.orangehrmlive.com"
    api_url = "https://jsonplaceholder.typicode.com"
    username = os.getenv("PROD_USERNAME")
    password = os.getenv("PROD_PASSWORD")

# Выбор конфигурации
ENV = os.getenv("ENV", "dev")
configs = {
    "dev": DevConfig,
    "staging": StagingConfig,
    "prod": ProdConfig
}
CONFIG = configs[ENV]()
```

### Динамическая конфигурация
```python
# config/dynamic_config.py
import os
from typing import Dict, Any  # аннотации типов для конфига (dict, произвольный тип)

class DynamicConfig:
    def __init__(self):
        self.env = os.getenv("ENV", "dev")
        self._load_config()
    
    def _load_config(self):
        if self.env == "dev":
            self.base_url = "https://opensource-demo.orangehrmlive.com"
        elif self.env == "staging":
            self.base_url = "https://opensource-demo.orangehrmlive.com"
        else:
            self.base_url = "https://opensource-demo.orangehrmlive.com"
    
    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)

config = DynamicConfig()
```

## Стратегии работы с данными

*Стратегия данных (файлы, фабрики, БД) определяет, откуда тесты берут входные данные; от выбора зависит стабильность и скорость подготовки данных.*

### Тестовые данные в файлах
```python
# data/users.json
[
  {"username": "user1", "email": "user1@example.com"},
  {"username": "user2", "email": "user2@example.com"}
]

# Загрузка данных
import json  # load — загрузка списка/dict из JSON-файла
with open("data/users.json", "r") as f:
    users = json.load(f)
```

### Тестовые данные в коде
```python
# data/test_data.py (для Orange HRM E2E — креды см. docs/OrangeHRM_E2E.md)
class TestData:
    VALID_USER = {
        "username": "Admin",
        "password": "admin123"
    }
    
    INVALID_USER = {
        "username": "wronguser",
        "password": "wrongpass"
    }
```

## Data-Driven Testing

*Data-driven тесты прогоняют один сценарий по разным наборам данных (из файла/параметров); так покрывают много кейсов без копирования теста.*

### Параметризация с данными
```python
import pytest  # mark.parametrize
import json  # load — данные из файла для параметризации

# Загрузка данных
with open("data/users.json", "r") as f:
    users_data = json.load(f)

@pytest.mark.parametrize("user", users_data)
def test_create_user(page: Page, user):
    # Тест с каждым пользователем
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/register")
    page.fill("input[name='username']", user["username"])
    page.fill("input[name='email']", user["email"])
    page.click("button[type='submit']")
```

### CSV данные
```python
import csv  # DictReader — чтение CSV как список словарей (по заголовкам)

def load_csv_data(file_path):
    with open(file_path, "r") as f:
        reader = csv.DictReader(f)
        return list(reader)

users = load_csv_data("data/users.csv")

@pytest.mark.parametrize("user", users)
def test_users(user):
    # тест...
```

## Генерация тестовых данных

*Faker и аналоги генерируют правдоподобные данные (имена, email, телефоны); в тестах это удобно для массового создания сущностей и граничных значений.*

### Faker
```python
from faker import Faker  # генерация фейковых данных (имя, email, адрес и т.д.)

fake = Faker()

# Генерация данных
name = fake.name()
email = fake.email()
phone = fake.phone_number()
address = fake.address()

# Локализация
fake_ru = Faker("ru_RU")
name_ru = fake_ru.name()
```

### Использование в тестах
```python
from faker import Faker  # fake.name(), fake.email() и т.д.

fake = Faker()

@pytest.fixture
def fake_user():
    return {
        "name": fake.name(),
        "email": fake.email(),
        "phone": fake.phone_number()
    }

def test_create_user(page: Page, fake_user):
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/register")
    page.fill("input[name='name']", fake_user["name"])
    page.fill("input[name='email']", fake_user["email"])
    page.click("button[type='submit']")
```

### Установка
```bash
pip install faker
```

## Работа с БД для тестовых данных

*Доступ к БД в тестах нужен для подготовки и проверки данных (создание пользователя, проверка записи после действия) когда API недостаточно.*

### SQLite
```python
import sqlite3  # подключение к SQLite, cursor.execute, fetchall — для тестовых данных из БД

# Создание подключения
conn = sqlite3.connect("test.db")
cursor = conn.cursor()

# Создание таблицы
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT,
        email TEXT
    )
""")

# Вставка данных
cursor.execute("INSERT INTO users (username, email) VALUES (?, ?)", 
               ("testuser", "test@example.com"))
conn.commit()

# Получение данных
cursor.execute("SELECT * FROM users WHERE username = ?", ("testuser",))
user = cursor.fetchone()

conn.close()
```

### Фикстура для БД
```python
@pytest.fixture
def db_connection():
    conn = sqlite3.connect(":memory:")  # In-memory БД
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE users (id INTEGER, username TEXT)")
    yield conn
    conn.close()

def test_with_db(db_connection):
    cursor = db_connection.cursor()
    cursor.execute("INSERT INTO users VALUES (1, 'testuser')")
    db_connection.commit()
    # тест...
```

## Очистка данных после тестов

*Очистка после теста (cookies, localStorage, данные в БД) сохраняет изоляцию и не засоряет окружение; часто делают в teardown фикстуры.*

### Фикстура для очистки
```python
@pytest.fixture(autouse=True)
def cleanup_after_test(page: Page):
    yield
    # Очистка после каждого теста
    page.evaluate("() => localStorage.clear()")
    page.context.clear_cookies()
```

### Очистка БД
```python
@pytest.fixture
def clean_db():
    # Подготовка
    setup_test_data()
    yield
    # Очистка
    cleanup_test_data()
```

## Логирование в Python

*Логи в тестах помогают разбирать падения (какой запрос, какой ответ, на каком шаге); их настраивают через logging и при необходимости прикрепляют к Allure.*

### Базовое логирование
```python
import logging  # basicConfig, getLogger, info, error — логирование в тестах

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)
logger.info("Тест начат")
logger.error("Ошибка в тесте")
```

### Структурированное логирование
```python
import logging  # getLogger, Formatter, StreamHandler
import json  # dumps — сериализация dict в строку для лога

class StructuredLogger:
    def __init__(self, name):
        self.logger = logging.getLogger(name)
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    def log_action(self, action: str, details: dict):
        log_data = {
            "action": action,
            "details": details
        }
        self.logger.info(json.dumps(log_data))

logger = StructuredLogger("test")
logger.log_action("click", {"element": "button", "selector": "#submit"})
```

### Логирование в тестах
```python
import logging  # getLogger — логгер с именем модуля

logger = logging.getLogger(__name__)

def test_example(page: Page):
    logger.info("Начало теста")
    page.goto("https://opensource-demo.orangehrmlive.com")
    logger.info("Переход на страницу выполнен")
    page.click("button")
    logger.info("Клик выполнен")
```

## HTML отчеты

*HTML-отчёты (pytest-html) дают быстрый просмотр результатов прогона; для детального разбора падений и степов чаще используют Allure.*

### pytest-html
```bash
pip install pytest-html

# Генерация отчета
pytest --html=report.html --self-contained-html
```

### Настройка
```python
# conftest.py
def pytest_configure(config):
    config.option.htmlpath = "reports/report.html"
```

## Allure 3.0

*Allure в автотестах даёт удобные отчёты: степы, скриншоты, вложения, тренды; по ним удобно разбирать падения и показывать результат команде.*

### Установка
```bash
pip install allure-pytest
# Установка Allure CLI отдельно
```

### Настройка
```python
# conftest.py
import allure  # attach — прикрепление скриншота при падении
import pytest  # hookimpl, hookwrapper — хуки pytest для отчёта

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        # Прикрепление скриншота при падении
        if "page" in item.funcargs:
            page = item.funcargs["page"]
            screenshot = page.screenshot()
            allure.attach(
                screenshot,
                name="Screenshot on failure",
                attachment_type=allure.attachment_type.PNG
            )
```

### Аннотации

#### @allure.title
```python
import allure  # title — заголовок теста в отчёте

@allure.title("Тест логина пользователя")
def test_login(page: Page):
    # тест...
```

#### @allure.description
```python
@allure.description("""
Этот тест проверяет функциональность логина:
1. Открытие страницы логина
2. Ввод учетных данных
3. Проверка успешного входа
""")
def test_login(page: Page):
    # тест...
```

#### @allure.severity
```python
import allure  # severity — критичность теста (CRITICAL, NORMAL и т.д.)

@allure.severity(allure.severity_level.CRITICAL)
def test_critical_feature(page: Page):
    # тест...

@allure.severity(allure.severity_level.NORMAL)
def test_normal_feature(page: Page):
    # тест...
```

### Степы

#### Декоратор @allure.step
```python
import allure  # step — шаг в отчёте (декоратор)

@allure.step("Открытие страницы {url}")
def open_page(page: Page, url: str):
    page.goto(url)

@allure.step("Ввод текста {text} в поле {selector}")
def fill_field(page: Page, selector: str, text: str):
    page.fill(selector, text)

def test_with_steps(page: Page):
    open_page(page, "https://opensource-demo.orangehrmlive.com")
    fill_field(page, "input[name='username']", "testuser")
```

#### Контекстный менеджер allure.step()
```python
import allure

def test_with_context_manager(page: Page):
    with allure.step("Открытие страницы"):
        page.goto("https://opensource-demo.orangehrmlive.com")
    
    with allure.step("Заполнение формы"):
        with allure.step("Ввод имени"):
            page.fill("input[name='name']", "Test")
        with allure.step("Ввод email"):
            page.fill("input[name='email']", "test@example.com")
    
    with allure.step("Отправка формы"):
        page.click("button[type='submit']")
```

### Вложенные степы
```python
import allure

def test_nested_steps(page: Page):
    with allure.step("Логин"):
        with allure.step("Открытие страницы логина"):
            page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
        with allure.step("Ввод учетных данных"):
            page.fill("input[name='username']", "Admin")
            page.fill("input[name='password']", "admin123")
        with allure.step("Отправка формы"):
            page.click("button[type='submit']")
```

### Использование степов в POM
```python
import allure  # step — декоратор шага для Allure
from pages.base_page import BasePage  # базовый класс страницы

class LoginPage(BasePage):
    @allure.step("Заполнение поля username значением {username}")
    def fill_username(self, username: str):
        self.page.fill("input[name='username']", username)
    
    @allure.step("Заполнение поля password")
    def fill_password(self, password: str):
        self.page.fill("input[name='password']", password)
    
    @allure.step("Клик по кнопке Submit")
    def click_submit(self):
        self.page.click("button[type='submit']")
    
    @allure.step("Выполнение логина с username={username}")
    def login(self, username: str, password: str):
        self.fill_username(username)
        self.fill_password(password)
        self.click_submit()
```

### Прикрепление файлов

#### Скриншоты
```python
import allure  # attach, attachment_type

def test_with_screenshot(page: Page):
    page.goto("https://opensource-demo.orangehrmlive.com")
    screenshot = page.screenshot()
    allure.attach(
        screenshot,
        name="Page Screenshot",
        attachment_type=allure.attachment_type.PNG
    )
```

#### Логи
```python
import allure  # attach
import logging  # Handler, getLogger

def test_with_logs(page: Page):
    log_capture = []
    
    class LogHandler(logging.Handler):
        def emit(self, record):
            log_capture.append(self.format(record))
    
    handler = LogHandler()
    logging.getLogger().addHandler(handler)
    
    # Выполнение теста с логированием
    page.goto("https://opensource-demo.orangehrmlive.com")
    
    # Прикрепление логов
    allure.attach(
        "\n".join(log_capture),
        name="Test Logs",
        attachment_type=allure.attachment_type.TEXT
    )
```

#### JSON
```python
import allure  # attach
import json  # dumps — для форматирования JSON во вложение

def test_with_json(page: Page):
    response = page.evaluate("() => fetch('/api/data').then(r => r.json())")
    
    allure.attach(
        json.dumps(response, indent=2),
        name="API Response",
        attachment_type=allure.attachment_type.JSON
    )
```

### Генерация отчета
```bash
# Запуск тестов
pytest --alluredir=allure-results

# Просмотр отчета
allure serve allure-results

# Генерация статического отчета
allure generate allure-results -o allure-report
```

### История выполнения тестов
```python
# pytest.ini
[pytest]
alluredir = allure-results
```

### Графики и статистика
Allure автоматически генерирует:
- График успешности тестов
- Временные графики
- Статистику по степам
- Тренды выполнения

### Интеграция с CI/CD
```yaml
# .github/workflows/tests.yml
name: Tests
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest --alluredir=allure-results
      - name: Publish Allure Report
        uses: simple-elf/allure-report-action@master
        with:
          allure_results: allure-results
```

## Практические примеры

*Примеры показывают, как связать конфиг, логирование и Allure в одном прогоне — так обычно выглядит продакшен-настройка отчётности в автотестах.*

### Полная конфигурация с Allure
```python
# conftest.py
import pytest  # fixture, hookimpl
import allure  # attach, attachment_type
from playwright.sync_api import Page  # для скриншота при падении

@pytest.fixture(autouse=True)
def attach_screenshot_on_failure(request, page: Page):
    yield
    if request.node.rep_call.failed:
        screenshot = page.screenshot()
        allure.attach(
            screenshot,
            name=f"{request.node.name}_failure",
            attachment_type=allure.attachment_type.PNG
        )

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
```

### Тест с полным логированием
```python
import allure  # title, description, severity
import logging  # getLogger
from pages.login_page import LoginPage  # page-объект страницы логина

logger = logging.getLogger(__name__)

@allure.title("Тест логина пользователя")
@allure.description("Проверка успешного логина с валидными учетными данными")
@allure.severity(allure.severity_level.CRITICAL)
def test_login(page: Page):
    logger.info("Начало теста логина")
    login_page = LoginPage(page)
    
    with allure.step("Открытие страницы логина"):
        logger.info("Открытие страницы логина")
        login_page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    
    with allure.step("Выполнение логина"):
        logger.info("Выполнение логина")
        login_page.login("Admin", "admin123")
    
    with allure.step("Проверка успешного входа"):
        logger.info("Проверка успешного входа")
        assert "dashboard" in page.url
        logger.info("Тест завершен успешно")
```

---

## Применение в нашем фреймворке

Продолжаем в папке **`framework`**: финализируем конфигурацию окружений, логирование и отчётность. Все следующие шаги выполняются в том же проекте.

**1.** Откройте папку **`framework`** и активируйте venv.

**2.** Соберите все настройки окружений в одном месте. В **`config/settings.py`** реализуйте выбор конфигурации по переменной окружения (например, **`ENV`** со значениями dev, staging, prod): словарь или класс с **base_url**, **api_url** (если отличается от base), таймаутами. Импортируйте эти значения в клиентах и в тестах из config. Либо используйте файл **`.env`** в корне `framework` и **`python-dotenv`** (`pip install python-dotenv`), добавляйте в начало загрузки конфига `load_dotenv()` и читайте переменные через `os.getenv(...)`. Файл **`.env`** добавьте в **`.gitignore`** (секреты не коммитить).

**3.** Настройте логирование. В **`tests/conftest.py`** или в отдельном модуле (например, **`config/logging_config.py`**) настройте **`logging`**: уровень (INFO или DEBUG), формат сообщений, при необходимости вывод в файл. В тестах и в ключевых местах (API-клиент, BasePage) создайте логгер: `logger = logging.getLogger(__name__)` и добавляйте вызовы `logger.info(...)` при входе в тест, при вызове API, при переходе по странице. Обновите **`requirements.txt`**, если подключали новые зависимости.

**4.** Убедитесь, что **Allure** подключён: в тестах используются **`@allure.step`**, **`@allure.title`**, при необходимости **`allure.attach`** для JSON и логов. Для E2E-тестов добавьте в **conftest** хук или фикстуру, которая при падении теста делает **скриншот** страницы и прикрепляет его к отчёту Allure (**`allure.attach`** с типом PNG). Запуск: `pytest --alluredir=allure-results`, просмотр: `allure serve allure-results`.

**5.** При необходимости добавьте **Data-Driven** тесты: подготовьте JSON или CSV с наборами данных (например, пары логин/пароль или параметры запроса). В тесте используйте **`@pytest.mark.parametrize`** или фикстуру, которая читает данные из файла и возвращает список кейсов. Убедитесь, что тестовые данные лежат в папке **`data/`** и не содержат реальных секретов.

**6.** Проверьте запуск с разным окружением. В терминале задайте переменную и запустите тесты, например:  
- Windows: `set ENV=staging && pytest -v`  
- Linux/macOS: `ENV=staging pytest -v`  
Убедитесь, что тесты обращаются к правильному base_url из конфига. Откройте отчёт Allure и проверьте, что шаги, названия тестов и скриншоты при падении отображаются корректно.

**7.** Обновите **README.md** в корне `framework` (или создайте его): как установить зависимости (`pip install -r requirements.txt`), как запустить API-тесты (`pytest tests/api/`), веб-тесты (`pytest tests/web/`), как задать окружение (ENV=...), как сгенерировать и открыть отчёт Allure. Кратко опишите структуру папок (config, clients, pages, tests).

После этого урока фреймворк готов к использованию: единый конфиг окружений, логирование, Allure с скриншотами при падении и при необходимости Data-Driven тесты. Дальше — финальное ревью и доработки по результатам курса (уроки 11–12).

---

## Распространённые ошибки и на что обратить внимание

- **Конфиг окружений:** при смене ENV (dev/staging) тесты должны брать правильный base_url и при необходимости логин/пароль. Проверьте, что `os.getenv("ENV")` или аналог вызывается при загрузке конфига и что переменная задаётся в терминале или в CI перед запуском pytest.
- **Логирование не видно:** уровень логирования (INFO/DEBUG) задаётся в настройке logging; если логи не появляются, проверьте уровень и наличие Handler (StreamHandler в консоль или FileHandler). Логгеры создавайте через `logging.getLogger(__name__)`.
- **Allure без скриншотов при падении:** скриншот нужно делать в хуке (pytest_runtest_makereport) или в фикстуре с yield и при `request.node.rep_call.failed`. Прикрепляйте через `allure.attach(..., attachment_type=allure.attachment_type.PNG)`. Убедитесь, что хук зарегистрирован в conftest и что тест действительно падает в нужном месте.
- **Data-Driven: путь к файлу с данными:** при чтении JSON/CSV из папки `data/` путь может быть относительно текущей рабочей директории. При запуске из корня `framework` путь `data/users.json` корректен; при запуске из другой папки используйте `Path(__file__).parent / "data" / "users.json"` или аналог.
- **Секреты в .env:** не добавляйте `.env` в репозиторий; храните в нём только пример (`.env.example`) без реальных паролей. В CI переменные задавайте через настройки пайплайна.
- **Разный base_url для API и UI:** если API и фронт на разных доменах, в конфиге должны быть отдельные переменные (api_url, base_url для браузера) и использоваться в нужных местах.
