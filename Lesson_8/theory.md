# Урок 8: Page Object Model и продвинутые техники Playwright

## Концепция Page Object Model (POM)

*POM в автотестах отделяет описание страницы (элементы, действия) от сценариев тестов; при изменении UI правки вносятся в page-классы, а не в десятки тестов.*

Page Object Model - паттерн проектирования, где каждая страница веб-приложения представлена классом, содержащим элементы и методы для взаимодействия с ними.

### Преимущества POM
- Переиспользование кода
- Легкая поддержка
- Изоляция изменений UI
- Читаемые тесты

## Создание Page классов

*Page-классы инкапсулируют локаторы и действия (fill, click, goto); в тестах вызывают методы страницы, а не низкоуровневые вызовы Playwright.*

### Базовый Page класс
```python
# Как работает: класс хранит page (объект Playwright) и инкапсулирует общие действия: goto, get_title, wait_for_load. Наследники добавляют локаторы и методы под конкретную страницу.
# Зачем: не дублировать goto и ожидания в каждом тесте; при смене URL или способа ожидания правим в одном месте. Тесты вызывают page.goto() через метод страницы.
# Применение: BasePage в проекте — общая навигация и утилиты; LoginPage, DashboardPage наследуют и добавляют свои поля (username_input, submit_button) и методы (login, is_loaded).

# pages/base_page.py
from playwright.sync_api import Page, expect  # Page — страница; expect — утверждения

class BasePage:
    def __init__(self, page: Page):
        self.page = page              # сохраняем ссылку на page для всех наследников
    
    def goto(self, url: str):
        self.page.goto(url)
    
    def get_title(self) -> str:
        return self.page.title()
    
    def wait_for_load(self):
        self.page.wait_for_load_state("networkidle")  # ждём завершения сетевой активности
```

### Конкретный Page класс
```python
# pages/login_page.py
from pages.base_page import BasePage  # базовый класс с goto, get_title, wait_for_load

class LoginPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.username_input = page.locator("input[name='username']")   # локаторы как атрибуты
        self.password_input = page.locator("input[name='password']")
        self.submit_button = page.locator("button[type='submit']")
    
    def fill_username(self, username: str):
        self.username_input.fill(username)
    
    def fill_password(self, password: str):
        self.password_input.fill(password)
    
    def click_submit(self):
        self.submit_button.click()
    
    def login(self, username: str, password: str):  # один метод — полный сценарий входа
        self.fill_username(username)
        self.fill_password(password)
        self.click_submit()
```

## Использование fixtures

*Фикстура page передаётся в Page-объекты; при необходимости делают фикстуры под конкретные страницы (login_page, dashboard_page) для ещё более коротких тестов.*

### page fixture в тестах
```python
import pytest  # fixture
from pages.login_page import LoginPage  # класс страницы логина (локаторы и методы login, fill_username и т.д.)

def test_login(page: Page):          # page — фикстура pytest-playwright
    login_page = LoginPage(page)     # создаём объект страницы
    login_page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    login_page.login("Admin", "admin123")  # креды Orange HRM — см. docs/OrangeHRM_E2E.md
    assert page.url == "https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index"
```

### Фикстура для Page объектов
```python
# conftest.py
@pytest.fixture
def login_page(page: Page) -> LoginPage:  # фикстура возвращает готовый LoginPage
    return LoginPage(page)

def test_with_fixture(login_page: LoginPage):  # login_page подставляется автоматически
    login_page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    login_page.login("Admin", "admin123")
```

## Базовый Page класс с общими методами

*Базовый класс с общими методами (goto, wait_for_load, click, fill) убирает дублирование во всех page-классах и задаёт единый стиль работы со страницами в тестах.*

```python
# pages/base_page.py
from playwright.sync_api import Page, expect  # Page, expect
from typing import Optional  # аннотации типов для аргументов и возврата

class BasePage:
    def __init__(self, page: Page):
        self.page = page
    
    # Навигация
    def goto(self, url: str):
        self.page.goto(url)
    
    def reload(self):
        self.page.reload()
    
    def go_back(self):
        self.page.go_back()
    
    def go_forward(self):
        self.page.go_forward()
    
    # Ожидания
    def wait_for_url(self, url: str, timeout: int = 30000):
        self.page.wait_for_url(url, timeout=timeout)
    
    def wait_for_title(self, title: str):
        expect(self.page).to_have_title(title)
    
    # Скриншоты
    def take_screenshot(self, path: str):
        self.page.screenshot(path=path)
    
    # JavaScript
    def execute_script(self, script: str):
        return self.page.evaluate(script)
    
    # Общие элементы
    def get_text(self, selector: str) -> str:
        return self.page.locator(selector).text_content()
    
    def is_visible(self, selector: str) -> bool:
        return self.page.locator(selector).is_visible()
```

## Композиция Page объектов

*Композиция (Header, Sidebar как отдельные классы внутри Page) упрощает поддержку общих блоков и переиспользование в нескольких страницах.*

### Компоненты
```python
# components/header.py
from playwright.sync_api import Page  # для типизации и вызова locator, click и т.д.

class Header:
    def __init__(self, page: Page):
        self.page = page
        self.logo = page.locator(".logo")
        self.menu = page.locator(".main-menu")
    
    def click_logo(self):
        self.logo.click()
    
    def click_menu_item(self, item: str):
        self.menu.locator(f"text={item}").click()
```

### Использование в Page
```python
# pages/home_page.py
from pages.base_page import BasePage  # базовый класс страницы
from components.header import Header  # компонент шапки (локаторы и методы)

class HomePage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.header = Header(page)
        self.content = page.locator(".main-content")
```

## Навигация и управление страницами

*В тестах навигация (goto, reload, go_back) и ожидание загрузки нужны для перехода между страницами и стабильной проверки состояния после перехода.*

### Базовые методы навигации
```python
# Переход на URL
page.goto("https://opensource-demo.orangehrmlive.com")

# Переход с ожиданием
page.goto("https://opensource-demo.orangehrmlive.com", wait_until="networkidle")

# Обновление страницы
page.reload()

# Назад/Вперед
page.go_back()
page.go_forward()
```

### Ожидание навигации
```python
# Ожидание URL
page.wait_for_url("https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index")

# Ожидание загрузки
page.wait_for_load_state("load")  # DOM загружен
page.wait_for_load_state("domcontentloaded")  # DOM готов
page.wait_for_load_state("networkidle")  # Нет сетевых запросов
```

## Работа с формами

*Заполнение форм (fill, select_option, check) — основа сценариев логина, регистрации и любых форм в E2E-тестах.*

### fill - заполнение полей
```python
# Пример под Orange HRM (селекторы — docs/OrangeHRM_E2E.md)
page.fill("input[name='username']", "Admin")
page.fill("input[name='password']", "admin123")
```

### select_option - выбор опции
```python
# По значению
page.select_option("select#country", "Russia")

# По тексту
page.select_option("select#country", label="Russia")

# По индексу
page.select_option("select#country", index=0)

# Множественный выбор
page.select_option("select#tags", ["tag1", "tag2"])
```

### check/uncheck - чекбоксы
```python
# Установить чекбокс
page.check("input[type='checkbox']")

# Снять чекбокс
page.uncheck("input[type='checkbox']")

# Проверка состояния
is_checked = page.locator("input[type='checkbox']").is_checked()
```

### Радиокнопки
```python
# Выбрать радиокнопку
page.check("input[type='radio'][value='option1']")

# Проверка выбора
is_selected = page.locator("input[type='radio'][value='option1']").is_checked()
```

## Работа с модальными окнами

*Обработка alert/confirm/prompt и кастомных модалок в тестах нужна, когда сценарий предполагает диалоги (подтверждение удаления, предупреждения).*

### Dialogs (alert, confirm, prompt)
```python
# Обработка alert
page.on("dialog", lambda dialog: dialog.accept())
page.click("button#trigger-alert")

# Обработка confirm
def handle_dialog(dialog):
    assert dialog.message == "Are you sure?"
    dialog.accept()

page.on("dialog", handle_dialog)
page.click("button#trigger-confirm")

# Обработка prompt
def handle_prompt(dialog):
    dialog.accept("User input")

page.on("dialog", handle_prompt)
page.click("button#trigger-prompt")
```

### Модальные окна (custom)
```python
# Ожидание появления модального окна
modal = page.locator(".modal")
modal.wait_for(state="visible")

# Закрытие модального окна
page.locator(".modal .close-button").click()
# или
page.locator(".modal").press("Escape")
```

## Переключение между вкладками и окнами

*Переключение вкладок и окон в тестах требуется для сценариев с открытием ссылки в новой вкладке или popup (OAuth, платёжные окна и т.п.).*

### Работа с вкладками
```python
# Открытие новой вкладки
with page.context.expect_page() as new_page_info:
    page.click("a[target='_blank']")
new_page = new_page_info.value

# Переключение между вкладками
pages = page.context.pages
first_page = pages[0]
second_page = pages[1]

# Работа с новой вкладкой
second_page.goto("https://opensource-demo.orangehrmlive.com")
second_page.close()
```

### Работа с окнами
```python
# Ожидание нового окна
with page.context.expect_page() as popup_info:
    page.click("button#open-popup")
popup = popup_info.value

# Работа с popup
popup.goto("https://opensource-demo.orangehrmlive.com")
popup.close()
```

## Работа с iframe

*Работа с iframe в тестах нужна, когда часть UI (виджет, форма, карта) встроена во фрейм; без frame_locator нельзя кликать и вводить текст внутри iframe.*

### Переключение на iframe
```python
# По селектору
iframe = page.frame_locator("iframe#my-iframe")
iframe.locator("button").click()

# По name или URL
iframe = page.frame(name="my-frame")
iframe.click("button")

# По URL
iframe = page.frame(url="https://opensource-demo.orangehrmlive.com/web/index.php")
iframe.fill("input", "text")
```

### Работа внутри iframe
```python
# Получение iframe
iframe = page.frame_locator("iframe")

# Действия внутри iframe
iframe.locator("input").fill("test")
iframe.locator("button").click()
```

## JavaScript выполнение

*evaluate в тестах используют для получения данных со страницы (localStorage, размеры, скролл), для сложных проверок или обхода ограничений UI.*

### evaluate - выполнение JavaScript
```python
# Простое выполнение
result = page.evaluate("() => document.title")

# С аргументами
result = page.evaluate("(x) => x * 2", 5)

# Сложный скрипт
result = page.evaluate("""
    () => {
        return {
            title: document.title,
            url: window.location.href,
            height: document.body.scrollHeight
        }
    }
""")
```

### evaluate_handle - получение JSHandle
```python
handle = page.evaluate_handle("() => document.body")
element = handle.as_element()
```

## Ожидание событий

*Ожидание загрузки, URL и селекторов синхронизирует тест со страницей; без этого тесты часто падают из-за «ещё не загрузилось».*

### wait_for_load_state
```python
# Ожидание полной загрузки
page.wait_for_load_state("load")

# Ожидание готовности DOM
page.wait_for_load_state("domcontentloaded")

# Ожидание отсутствия сетевых запросов
page.wait_for_load_state("networkidle")
```

### wait_for_url
```python
# Ожидание конкретного URL
page.wait_for_url("https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index")

# Ожидание с regex
page.wait_for_url(re.compile(r".*dashboard.*"))

# Ожидание с функцией
page.wait_for_url(lambda url: "dashboard" in url)
```

### wait_for_selector
```python
# Ожидание появления элемента
page.wait_for_selector("button", state="visible")

# Ожидание скрытия
page.wait_for_selector(".loading", state="hidden")

# Ожидание удаления
page.wait_for_selector(".temp", state="detached")
```

## Работа с сетью

*Перехват и мокирование запросов в тестах позволяют не зависеть от бэкенда, проверять ошибки и таймауты и ускорять сценарии.*

### intercept - перехват запросов
```python
# Перехват и мокирование
page.route("**/api/users", lambda route: route.fulfill(
    status=200,
    body=json.dumps([{"id": 1, "name": "Test"}]),
    headers={"Content-Type": "application/json"}
))

page.goto("https://opensource-demo.orangehrmlive.com")
```

### route - маршрутизация
```python
# Блокировка запросов
page.route("**/*.{png,jpg,jpeg}", lambda route: route.abort())

# Модификация запросов
def handle_route(route):
    if route.request.resource_type == "image":
        route.abort()
    else:
        route.continue_()

page.route("**/*", handle_route)
```

### request/response
```python
# Ожидание запроса
with page.expect_request("**/api/users") as request_info:
    page.click("button#load-users")
request = request_info.value
print(request.url)

# Ожидание ответа
with page.expect_response("**/api/users") as response_info:
    page.click("button#load-users")
response = response_info.value
print(response.status)
print(response.json())
```

## Работа с файлами

*Загрузка и скачивание файлов в тестах проверяют соответствующий функционал (прикрепление файла, экспорт); тестовые файлы хранят в проекте или создают в фикстурах.*

### Upload - загрузка файлов
```python
# Загрузка одного файла
page.set_input_files("input[type='file']", "path/to/file.pdf")

# Загрузка нескольких файлов
page.set_input_files("input[type='file']", [
    "file1.pdf",
    "file2.jpg"
])

# Очистка файлов
page.set_input_files("input[type='file']", [])
```

### Download - скачивание файлов
```python
# Ожидание скачивания
with page.expect_download() as download_info:
    page.click("a#download-link")
download = download_info.value

# Сохранение файла
download.save_as("downloaded_file.pdf")

# Получение пути
path = download.path()
```

## Работа с cookies и localStorage

*Cookies и localStorage в тестах нужны для проверки авторизации, сохранения состояния и сценариев с «запомнить меня» или настройками в браузере.*

### Cookies
```python
# Получение cookies
cookies = page.context.cookies()
print(cookies)

# Установка cookies
page.context.add_cookies([
    {
        "name": "session",
        "value": "abc123",
        "url": "https://opensource-demo.orangehrmlive.com"
    }
])

# Очистка cookies
page.context.clear_cookies()
```

### localStorage
```python
# Получение значения
value = page.evaluate("() => localStorage.getItem('key')")

# Установка значения
page.evaluate("() => localStorage.setItem('key', 'value')")

# Очистка
page.evaluate("() => localStorage.clear()")
```

## Скриншоты и видео

*Скриншоты и видео при падении теста прикрепляют к Allure (или аналогу), чтобы по ним разбирать падение без повторного прогона.*

### Скриншоты
```python
# Скриншот страницы
page.screenshot(path="screenshot.png")

# Скриншот элемента
page.locator(".header").screenshot(path="header.png")

# Full page screenshot
page.screenshot(path="full.png", full_page=True)
```

### Прикрепление к Allure
```python
import allure  # attach, attachment_type
from playwright.sync_api import Page

def test_with_screenshot(page: Page):
    page.goto("https://opensource-demo.orangehrmlive.com")
    
    # Скриншот при падении
    try:
        assert page.locator(".element").is_visible()
    except AssertionError:
        screenshot = page.screenshot()
        allure.attach(
            screenshot,
            name="Screenshot on failure",
            attachment_type=allure.attachment_type.PNG
        )
        raise
```

### Видео
```python
# Настройка записи видео в conftest.py
@pytest.fixture
def context(browser: Browser):
    context = browser.new_context(
        record_video_dir="videos/",
        record_video_size={"width": 1280, "height": 720}
    )
    yield context
    context.close()

# Прикрепление видео к Allure
def test_with_video(page: Page, request):
    page.goto("https://opensource-demo.orangehrmlive.com")
    # тест...
    
    # Получение пути к видео
    video_path = page.video.path()
    if video_path:
        allure.attach.file(
            video_path,
            name="Test video",
            attachment_type=allure.attachment_type.WEBM
        )
```

## Практические примеры

*Примеры показывают полный цикл: Page-класс с локаторами и методами, тест через page-объекты — так выглядят поддерживаемые E2E-тесты.*

### Полный пример Page класса
```python
# pages/dashboard_page.py
from pages.base_page import BasePage  # базовый класс с goto, wait_for_load и т.д.
from playwright.sync_api import Page, expect  # Page, expect для локаторов и проверок

class DashboardPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.title = page.locator("h1.dashboard-title")
        self.user_menu = page.locator(".user-menu")
        self.logout_button = page.locator("button.logout")
    
    def is_loaded(self) -> bool:
        return self.title.is_visible()
    
    def get_title_text(self) -> str:
        return self.title.text_content()
    
    def open_user_menu(self):
        self.user_menu.click()
    
    def logout(self):
        self.open_user_menu()
        self.logout_button.click()
        expect(self.page).to_have_url(re.compile(r".*login.*"))
```

### Пример теста с POM
```python
def test_dashboard_flow(page: Page):
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)
    
    # Логин (креды Orange HRM — docs/OrangeHRM_E2E.md)
    login_page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    login_page.login("Admin", "admin123")
    
    # Проверка dashboard
    assert dashboard_page.is_loaded()
    assert "Dashboard" in dashboard_page.get_title_text()
    
    # Логаут
    dashboard_page.logout()
    assert "login" in page.url
```

---

## Применение в нашем фреймворке

Продолжаем в папке **`framework`**: вводим Page Object Model — классы страниц, тесты работают только с их методами. Предполагается, что уже есть `tests/web/`, селекторы в `selectors/` и хотя бы один E2E-тест.

**1.** Откройте папку **`framework`**. Создайте папку **`pages`** и в ней файл **`pages/__init__.py`** (пустой).

**2.** Создайте файл **`pages/base_page.py`**. Опишите класс **`BasePage`**: в конструкторе принимайте аргумент **`page`** (объект Playwright) и сохраняйте в `self.page`. Добавьте метод **`goto(self, url)`**, внутри вызывающий `self.page.goto(url)`. При необходимости добавьте метод ожидания загрузки (например, `wait_for_load_state("domcontentloaded")`).

**3.** Создайте файл **`pages/login_page.py`**. Опишите класс **`LoginPage(BasePage)`**: в конструкторе вызывайте `super().__init__(page)`. Импортируйте селекторы из **`selectors.pages`** (например, `LoginPageSelectors`). Добавьте методы: **`fill_username(self, text)`**, **`fill_password(self, text)`**, **`submit(self)`** — внутри вызывайте `self.page.fill(LoginPageSelectors.USERNAME, text)` и т.д. При необходимости добавьте один метод **`login(self, username, password)`**, который вызывает `fill_username`, `fill_password` и `submit`.

**4.** Создайте файл **`pages/dashboard_page.py`** (или другую страницу по вашему сценарию). Класс **`DashboardPage(BasePage)`**: методы для проверки загрузки (например, `is_loaded()` — проверка видимости заголовка), при необходимости метод **`logout()`**. Используйте селекторы из **`selectors/pages.py`**.

**5.** Откройте существующий тест в **`tests/web/`** (например, `test_login.py`). Перепишите его так, чтобы в теле теста не было вызовов `page.fill`, `page.click` и селекторов. Вместо этого: создайте **`LoginPage(page)`** и **`DashboardPage(page)`**; вызовите `login_page.goto(url_логина)`, затем `login_page.login("user", "pass")`; проверки делайте через методы страниц или через `expect(dashboard_page...)` / `assert "dashboard" in page.url`.

**6.** Запустите веб-тесты:  
`pytest tests/web/ -v`  
Убедитесь, что сценарий проходит. При падении проверьте селекторы в **`selectors/pages.py`** и соответствие методов страницы реальным элементам (можно открыть фронт в браузере и DevTools).

**7.** (Опционально) Добавьте в **`tests/conftest.py`** фикстуру «уже залогиненная страница»: создаёт контекст/страницу, открывает страницу логина, выполняет логин через `LoginPage(page).login(...)`, возвращает `page` или нужную страницу. Используйте её в тестах, которые проверяют сценарии после входа.

После этого урока тесты в `tests/web/` читаются как сценарии (логин → проверка дашборда → логаут), а селекторы и действия с элементами сосредоточены в классах страниц. На следующих уроках можно доработать конфигурацию браузеров, изоляцию тестов и отчётность.

---

## Распространённые ошибки и на что обратить внимание

- **BasePage не инициализирован:** в наследнике (LoginPage, DashboardPage) обязательно вызывайте `super().__init__(page)` в начале `__init__`, иначе `self.page` не будет задан и вызовы методов базового класса приведут к ошибке.
- **Локаторы в конструкторе:** локаторы создаются при создании объекта страницы. Если страница перезагружается или открывается новая, тот же объект Page остаётся; локаторы привязаны к нему. Не создавайте page-объект один раз на весь модуль с общим контекстом — для изоляции тестов лучше свой `page` на тест.
- **Методы страницы возвращают None:** методы вроде `fill_username`, `click_submit` обычно ничего не возвращают. Проверки делайте отдельно: через `expect(page).to_have_url(...)` или методы типа `dashboard_page.is_loaded()`.
- **Неверный URL логина/дашборда:** для Orange HRM путь логина — `/web/index.php/auth/login`, дашборда — `/web/index.php/dashboard/index`. Полный URL см. в **docs/OrangeHRM_E2E.md**. Опечатка в пути ведёт к 404 или бесконечной загрузке.
- **Селекторы в Page-классе:** селекторы должны совпадать с теми, что в **selectors/pages.py** (или с реальной вёрсткой). Если переименовали константу в selectors, обновите использование в соответствующем Page-классе.
- **Фикстура «залогиненная страница»:** если делаете фикстуру с предварительным логином, не забывайте возвращать именно ту страницу/контекст, на которой выполнен логин; иначе тест получит чистую страницу без авторизации.
