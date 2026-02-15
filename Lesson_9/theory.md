# Урок 9: Продвинутый фреймворк на Playwright

## Архитектура фреймворка

*Чёткая структура (config, pages, utils, tests) упрощает поддержку и расширение автотестов; так проще находить фикстуры, page-классы и тесты.*

### Структура проекта
```
framework/
├── config/
│   ├── __init__.py
│   └── settings.py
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
│   └── helpers.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_login.py
└── requirements.txt
```

## Базовые классы

*Базовые классы (BaseTest, BasePage) задают общую логику: скриншоты при падении, степы Allure, навигация; тесты и страницы наследуют их и меньше дублируют код.*

### BaseTest
```python
# tests/base_test.py
import pytest  # fixture
from playwright.sync_api import Page  # объект страницы для скриншотов и доступа к браузеру

class BaseTest:
    @pytest.fixture(autouse=True)
    def setup(self, page: Page):   # autouse — выполняется для каждого теста в классе
        self.page = page            # тест получает self.page
        yield
        # Cleanup после теста
    
    def take_screenshot_on_failure(self, test_name: str):
        if hasattr(self, '_test_failed') and self._test_failed:
            self.page.screenshot(path=f"screenshots/{test_name}.png")
```

### BasePage
```python
# pages/base_page.py
from playwright.sync_api import Page, expect  # Page, expect
import allure  # step — декоратор для шагов в Allure-отчёте

class BasePage:
    def __init__(self, page: Page):
        self.page = page
    
    @allure.step("Переход на страницу {url}")   # шаг отображается в отчёте Allure
    def goto(self, url: str):
        self.page.goto(url)
        self.wait_for_load()
    
    def wait_for_load(self):
        self.page.wait_for_load_state("networkidle")
    
    @allure.step("Клик по элементу {selector}")
    def click(self, selector: str):
        self.page.locator(selector).click()
    
    @allure.step("Заполнение поля {selector} значением {value}")
    def fill(self, selector: str, value: str):
        self.page.locator(selector).fill(value)
    
    def get_text(self, selector: str) -> str:
        return self.page.locator(selector).text_content()
    
    def is_visible(self, selector: str) -> bool:
        return self.page.locator(selector).is_visible()
```

## Утилиты и хелперы

*Хелперы (ожидание ответа API, работа с localStorage, cookies) выносят повторяющуюся логику из тестов и делают сценарии короче и понятнее.*

### Helpers
```python
# utils/helpers.py
from playwright.sync_api import Page  # для expect_response, evaluate (localStorage), context.cookies
from typing import List  # аннотация возвращаемого типа get_cookies() -> List[dict]

class Helpers:
    @staticmethod
    def wait_for_api_response(page: Page, url_pattern: str, timeout: int = 30000):
        """Ожидание ответа по URL (строка или regex)"""
        with page.expect_response(url_pattern, timeout=timeout) as response_info:
            pass
        return response_info.value   # объект Response
    
    @staticmethod
    def get_local_storage(page: Page, key: str) -> str:
        """Получение значения из localStorage в контексте страницы"""
        return page.evaluate(f"() => localStorage.getItem('{key}')")
    
    @staticmethod
    def set_local_storage(page: Page, key: str, value: str):
        """Установка значения в localStorage (например, токен)"""
        page.evaluate(f"() => localStorage.setItem('{key}', '{value}')")
    
    @staticmethod
    def clear_cookies(page: Page):
        """Очистка cookies"""
        page.context.clear_cookies()
    
    @staticmethod
    def get_cookies(page: Page) -> List[dict]:
        """Получение всех cookies"""
        return page.context.cookies()
```

## Конфигурация браузеров

*Настройка браузера (headless, viewport, user agent) в тестах нужна для единообразного запуска локально и в CI и для проверки под разными разрешениями.*

### headed/headless режим
```python
# conftest.py
@pytest.fixture(scope="session")
def browser(playwright: Playwright):
    headless = os.getenv("HEADLESS", "true").lower() == "true"
    browser = playwright.chromium.launch(headless=headless)
    yield browser
    browser.close()
```

### viewport
```python
@pytest.fixture
def context(browser: Browser):
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080}
    )
    yield context
    context.close()
```

### user agent
```python
@pytest.fixture
def context(browser: Browser):
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    )
    yield context
    context.close()
```

### Полная конфигурация
```python
# config/browser_config.py
BROWSER_CONFIG = {
    "headless": True,
    "viewport": {"width": 1920, "height": 1080},
    "user_agent": "Custom User Agent",
    "locale": "ru-RU",
    "timezone_id": "Europe/Moscow",
    "permissions": ["geolocation"],
    "geolocation": {"latitude": 55.7558, "longitude": 37.6173}
}

# conftest.py
@pytest.fixture
def context(browser: Browser):
    from config.browser_config import BROWSER_CONFIG
    context = browser.new_context(**BROWSER_CONFIG)
    yield context
    context.close()
```

## Параметризация браузеров

*Параметризация по браузерам позволяет гонять одни и те же тесты в Chromium, Firefox и WebKit и ловить кросс-браузерные баги.*

### Параметризация через pytest
```python
# conftest.py
import pytest

@pytest.fixture(params=["chromium", "firefox", "webkit"])
def browser_type(request):
    return request.param

@pytest.fixture
def browser(playwright: Playwright, browser_type):
    if browser_type == "chromium":
        browser = playwright.chromium.launch()
    elif browser_type == "firefox":
        browser = playwright.firefox.launch()
    else:
        browser = playwright.webkit.launch()
    yield browser
    browser.close()
```

### Использование в тестах
```python
def test_cross_browser(page: Page):
    page.goto("https://opensource-demo.orangehrmlive.com")
    assert page.title() == "Example"
```

## Параллельный запуск тестов

*Параллельный запуск (pytest-xdist) ускоряет прогон набора тестов; в автотестах это особенно важно при большом количестве E2E-сценариев.*

### pytest-xdist
```bash
pip install pytest-xdist

# Запуск с 4 процессами
pytest -n 4

# Автоматическое определение количества процессов
pytest -n auto
```

### Настройка для Playwright
```python
# conftest.py
@pytest.fixture(scope="session")
def browser(playwright: Playwright):
    # Каждый процесс получает свой браузер
    browser = playwright.chromium.launch()
    yield browser
    browser.close()
```

## Изоляция тестов

*Изоляция (отдельный context/page на тест, очистка cookies/localStorage) гарантирует, что тесты не влияют друг на друга и результат не зависит от порядка запуска.*

### context per test
```python
# conftest.py
@pytest.fixture
def context(browser: Browser):
    # Каждый тест получает новый context
    context = browser.new_context()
    yield context
    context.close()

@pytest.fixture
def page(context: BrowserContext):
    page = context.new_page()
    yield page
    page.close()
```

### Изоляция данных
```python
@pytest.fixture(autouse=True)
def cleanup_data(page: Page):
    yield
    # Очистка данных после теста
    page.evaluate("() => localStorage.clear()")
    page.context.clear_cookies()
```

## Работа с контекстами

*Контексты в Playwright изолируют cookies, storage и настройки; в тестах один контекст — один «браузерный» пользователь, несколько контекстов — несколько пользователей.*

### Создание контекста
```python
context = browser.new_context(
    viewport={"width": 1920, "height": 1080},
    user_agent="Custom UA"
)
```

### Несколько контекстов
```python
# Контекст для пользователя 1
context1 = browser.new_context()
page1 = context1.new_page()

# Контекст для пользователя 2
context2 = browser.new_context()
page2 = context2.new_page()

# Независимая работа
page1.goto("https://opensource-demo.orangehrmlive.com")
page2.goto("https://opensource-demo.orangehrmlive.com")
```

## Авторизация и сохранение состояния

*Сохранение storage state после логина позволяет не выполнять логин в каждом тесте: тесты стартуют уже авторизованными, прогон быстрее и стабильнее.*

### storage state
```python
# Сохранение состояния после логина
context = browser.new_context()
page = context.new_page()
page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
page.fill("input[name='username']", "Admin")
page.fill("input[name='password']", "admin123")
page.click("button[type='submit']")
page.wait_for_url("**/dashboard")

# Сохранение состояния
context.storage_state(path="auth.json")
context.close()
```

### Использование сохраненного состояния
```python
# conftest.py
@pytest.fixture
def authenticated_context(browser: Browser):
    context = browser.new_context(
        storage_state="auth.json"  # Использование сохраненного состояния
    )
    yield context
    context.close()

@pytest.fixture
def authenticated_page(authenticated_context: BrowserContext):
    page = authenticated_context.new_page()
    yield page
    page.close()

# В тестах
def test_authenticated_page(authenticated_page: Page):
    authenticated_page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index")
    # Уже авторизован
```

## Работа с разными окружениями

*Переключение окружений (dev/staging/prod) в тестах даёт возможность проверять один и тот же сценарий против разных стендов без смены кода.*

### Конфигурация окружений
```python
# config/settings.py
import os  # getenv — выбор окружения (ENV)

ENVIRONMENTS = {
    "dev": {
        "base_url": "https://opensource-demo.orangehrmlive.com",
        "api_url": "https://jsonplaceholder.typicode.com"
    },
    "staging": {
        "base_url": "https://opensource-demo.orangehrmlive.com",
        "api_url": "https://jsonplaceholder.typicode.com"
    },
    "prod": {
        "base_url": "https://opensource-demo.orangehrmlive.com",
        "api_url": "https://jsonplaceholder.typicode.com"
    }
}

ENV = os.getenv("ENV", "dev")
CONFIG = ENVIRONMENTS[ENV]
```

### Использование
```python
from config.settings import CONFIG  # dict с base_url, api_url для текущего ENV

def test_with_env(page: Page):
    page.goto(f"{CONFIG['base_url']}/web/index.php/auth/login")  # Orange HRM — см. docs/OrangeHRM_E2E.md
    # ...
```

## Обработка ошибок и retry логика

*Retry в тестах снижает ложные падения из-за временных сбоев (сеть, задержка UI); для стабильно падающих тестов retry лишь маскирует проблему — лучше чинить причину.*

### Retry в pytest
```python
# conftest.py
import pytest  # fixture

@pytest.fixture(autouse=True)
def retry_on_failure(request):
    yield
    if request.node.rep_call.failed:
        # Логика retry
        pass
```

### Кастомный retry декоратор
```python
# utils/retry.py
import time  # sleep — пауза между попытками
from functools import wraps  # wraps — сохраняет метаданные декорируемой функции

def retry(max_attempts=3, delay=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        raise
                    time.sleep(delay)
        return wrapper
    return decorator

# Использование
@retry(max_attempts=3, delay=2)
def click_element(page: Page, selector: str):
    page.locator(selector).click()
```

## Flaky тесты и их обработка

*Flaky-тесты мешают доверять результатам прогона; их помечают маркерами, ограничивают rerun и по возможности исправляют (ожидания, изоляция данных).*

### Маркировка flaky тестов
```python
# pytest.ini
[pytest]
markers =
    flaky: тесты, которые могут падать

# В тестах
@pytest.mark.flaky(reruns=3, reruns_delay=2)
def test_flaky(page: Page):
    page.goto("https://opensource-demo.orangehrmlive.com")
    # тест...
```

### Обработка flaky через pytest-rerunfailures
```bash
pip install pytest-rerunfailures

# Запуск с retry
pytest --reruns 3 --reruns-delay 2
```

## Timeouts

*Таймауты в тестах задают, как долго ждать загрузку страницы и действия; без них тест может висеть при падении сервера или медленной сети.*

### Глобальные timeouts
```python
# conftest.py
@pytest.fixture
def context(browser: Browser):
    context = browser.new_context()
    context.set_default_timeout(30000)  # 30 секунд
    yield context
    context.close()
```

### Navigation timeout
```python
page.goto("https://opensource-demo.orangehrmlive.com", timeout=60000)  # 60 секунд
```

### Action timeout
```python
page.set_default_timeout(10000)  # 10 секунд для действий
page.click("button")  # Будет ждать до 10 секунд
```

### Timeout для конкретного действия
```python
page.click("button", timeout=5000)  # 5 секунд только для этого клика
```

### Настройка timeouts
```python
# config/timeouts.py
TIMEOUTS = {
    "navigation": 60000,
    "action": 30000,
    "expect": 10000
}

# Использование
from config.timeouts import TIMEOUTS  # таймауты для ожиданий (селекторы, загрузка)

page.goto(url, timeout=TIMEOUTS["navigation"])
page.click("button", timeout=TIMEOUTS["action"])
```

## Практические примеры

*Пример показывает сборку фреймворка: conftest с фикстурами Playwright, конфиг, тест — так выглядит стартовый набор для веб-автотестов.*

### Полный пример фреймворка
```python
# conftest.py
import pytest  # fixture
import os  # getenv для HEADLESS
from playwright.sync_api import Playwright, Browser, BrowserContext, Page  # типы фикстур
from config.settings import CONFIG  # base_url и др. по окружению

@pytest.fixture(scope="session")
def playwright() -> Playwright:
    with sync_playwright() as p:
        yield p

@pytest.fixture(scope="session")
def browser(playwright: Playwright) -> Browser:
    headless = os.getenv("HEADLESS", "true").lower() == "true"
    browser = playwright.chromium.launch(headless=headless)
    yield browser
    browser.close()

@pytest.fixture
def context(browser: Browser) -> BrowserContext:
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        storage_state="auth.json" if os.path.exists("auth.json") else None
    )
    context.set_default_timeout(30000)
    yield context
    context.close()

@pytest.fixture
def page(context: BrowserContext) -> Page:
    page = context.new_page()
    yield page
    page.close()

# tests/test_example.py
def test_example(page: Page):
    page.goto(f"{CONFIG['base_url']}/login")
    # тест...
```

---

## Применение в нашем фреймворке

Продолжаем в папке **`framework`**: настраиваем продвинутое поведение Playwright (конфиг браузера, изоляция, авторизация через storage state, таймауты). Предполагается, что уже есть API- и веб-тесты, страницы (BasePage, LoginPage и т.д.) и селекторы.

**1.** Откройте папку **`framework`** и активируйте venv.

**2.** Проверьте структуру папок: `config/`, `clients/`, `pages/`, `selectors/`, `utils/`, `tests/`, `tests/api/`, `tests/web/`. При необходимости создайте папку **`components/`** и **`components/__init__.py`** — для переиспользуемых блоков (хедер, меню), если планируете их выносить.

**3.** В **`config/settings.py`** (или отдельном **`config/browser_config.py`**) добавьте настройки браузера: флаг headless (из переменной окружения, например **`HEADLESS`**), viewport (ширина/высота), при необходимости user agent. Значения можно читать из `os.getenv(...)` с разумными значениями по умолчанию.

**4.** Откройте **`tests/conftest.py`**. Если вы используете pytest-playwright, фикстуры `browser`, `context`, `page` уже предоставляются плагином. При необходимости переопределите или дополните их: создавайте **context** с параметрами из конфига (viewport, headless через launch). Убедитесь, что у каждого теста свой контекст (scope **function**), чтобы тесты не шарили cookies и storage.

**5.** Реализуйте сохранение и загрузку **storage state** для авторизованных тестов. Вариант: напишите отдельный скрипт или тест, который логинится через UI (LoginPage), после успешного логина сохраняет storage state: `context.storage_state(path="auth.json")`. В **conftest** для фикстуры context проверяйте: если файл **`auth.json`** существует, передавайте его в `browser.new_context(storage_state="auth.json")`. Тогда тесты, которым нужен уже залогиненный пользователь, будут стартовать с загруженным состоянием. Файл **`auth.json`** добавьте в **`.gitignore`**, чтобы не коммитить учётные данные.

**6.** Добавьте централизованные **таймауты** в config (например, словарь или константы: navigation, action). В фикстуре context вызовите `context.set_default_timeout(...)` с значением из конфига. При необходимости задайте таймауты в вызовах `page.goto(..., timeout=...)` или в BasePage.

**7.** Запустите все тесты в headless-режиме (если HEADLESS не задан, по умолчанию можно оставить True):  
`pytest -v`  
или только веб:  
`pytest tests/web/ -v`  
Убедитесь, что изоляция соблюдается (тесты не падают из-за общего состояния). При необходимости добавьте параметризацию по браузеру (`@pytest.mark.parametrize("browser_name", ["chromium", "firefox"])` и соответствующую фикстуру) и прогоните тесты на разных браузерах.

После этого урока фреймворк поддерживает настраиваемый браузер, изоляцию тестов, авторизацию через storage state и единые таймауты. На следующем уроке доработаем конфигурацию окружений, логирование и отчётность.

---

## Распространённые ошибки и на что обратить внимание

- **Storage state устарел:** после обновления сайта (новые куки, другой ключ сессии) сохранённый `auth.json` может перестать работать. Периодически перегенерируйте его (скрипт/тест с логином и сохранением state). Файл `auth.json` не коммитьте — добавьте в `.gitignore`.
- **Один контекст на тест:** не используйте один и тот же контекст (и одну страницу) для нескольких тестов без сброса состояния — тесты начнут влиять друг на друга (cookies, localStorage). У pytest-playwright по умолчанию scope у контекста — на тест; при ручной настройке сохраняйте это.
- **Таймауты слишком маленькие:** при медленной сети или тяжёлой странице действия могут не успевать. Задайте адекватный `set_default_timeout` в конфиге (например, 15–30 сек) и при необходимости увеличивайте для отдельных тяжёлых операций.
- **Параметризация по браузеру:** при запуске на нескольких браузерах (chromium, firefox) убедитесь, что фикстура `browser` получает параметр `browser_name` и создаёт браузер нужного типа. Иначе все тесты пойдут в один браузер.
- **Конфиг браузера не подхватывается:** значения из config (viewport, headless) должны передаваться в фикстуру context/browser. Проверьте, что в conftest вы действительно читаете конфиг и передаёте его в `browser.new_context(...)` или в настройки pytest-playwright.
- **Ошибки при закрытии контекста:** при падении теста контекст и страница должны корректно закрываться (yield в фикстуре, либо try/finally). Иначе можно получить «Target closed» или зависание при следующем тесте.
