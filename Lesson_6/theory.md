# Урок 7: Селекторы и локаторы в Playwright

## Типы селекторов

*В веб-автотестах селекторы определяют, с каким элементом взаимодействовать (кнопка, поле, ссылка); от выбора типа зависит стабильность и читаемость тестов.*

**Селектор** - это способ идентификации элементов на веб-странице. Селектор указывает браузеру, какой именно элемент нужно найти и с каким взаимодействовать. В Playwright доступно несколько типов селекторов, каждый со своими преимуществами.

### CSS селекторы
```python
# Как работает: locator(селектор) возвращает объект Locator — «указатель» на элемент(ы). Действие (click, fill) применяется к найденному элементу. Playwright ждёт появления и готовности элемента перед действием.
# Зачем: однозначно указать, с каким элементом взаимодействовать (кнопка, поле, ссылка). CSS — самый частый способ в вебе.
# Применение: поиск кнопки отправки формы, полей логина/пароля, сообщений об ошибках; стабильнее использовать data-testid или роли, если доступны.

page.locator("button")              # по тегу
page.locator(".class-name")         # по классу
page.locator("#id-name")            # по id
page.locator("div.container > button")   # дочерняя кнопка в div.container
page.locator("input[type='text']")  # по атрибуту
```

### XPath селекторы
```python
page.locator("xpath=//button[@id='submit']")  # префикс xpath=
page.locator("//div[@class='container']//button")  # кнопка внутри div
```

### Text селекторы
```python
page.locator("text=Login")          # элемент, содержащий текст "Login"
page.locator("text=/Log.*/")        # регулярное выражение
page.get_by_text("Login")
page.get_by_text("Login", exact=True)  # точное совпадение текста
```

### Role-based селекторы
```python
page.get_by_role("button", name="Submit")   # кнопка с доступным именем
page.get_by_role("textbox", name="Username")
page.get_by_role("link", name="Home")
page.get_by_role("heading", name="Welcome")
```

### Test ID селекторы
```python
page.get_by_test_id("submit-button")       # элемент с data-testid="submit-button"
page.locator("[data-testid='submit-button']")
```

## Локаторы (Locator API)

*Локаторы в Playwright — основной способ работы с элементами в тестах: они сами ждут появления и кликабельности, что снижает flaky и упрощает код.*

**Локатор (Locator)** - это объект в Playwright, который представляет способ найти элемент на странице. В отличие от селектора (который просто строка), локатор - это "умный" объект, который автоматически ждет готовности элемента и может быть переиспользован. Локаторы - это современный и рекомендуемый способ работы с элементами в Playwright.

### Создание локаторов
```python
button = page.locator("button")     # основной метод — CSS/селектор
button = page.get_by_role("button")
link = page.get_by_text("Click here")
input = page.get_by_placeholder("Enter name")   # по placeholder
field = page.get_by_label("Username")            # по связанной <label>
test_id = page.get_by_test_id("submit-btn")
```

### Преимущества локаторов
- Автоматическое ожидание
- Переиспользуемость
- Ленивая оценка
- Поддержка цепочек

## Создание локаторов

*Создание локаторов через locator(), get_by_role(), get_by_test_id() и т.д. — базовый навык для любого E2E-теста; от этого зависит, насколько тесты устойчивы к правкам вёрстки.*

### page.locator()
```python
submit_button = page.locator("button#submit")  # кнопка с id submit
visible_button = page.locator("button").filter(has_text="Submit")  # кнопка с текстом Submit
```

### page.get_by_role()
```python
# Кнопка
button = page.get_by_role("button", name="Submit")

# Текстовое поле
input = page.get_by_role("textbox", name="Username")

# Чекбокс
checkbox = page.get_by_role("checkbox", name="Agree")

# Ссылка
link = page.get_by_role("link", name="Home")
```

### page.get_by_text()
```python
# Точное совпадение
text = page.get_by_text("Login", exact=True)

# Частичное совпадение
text = page.get_by_text("Log")

# Regex
text = page.get_by_text(re.compile(r"Log.*"))
```

### page.get_by_test_id()
```python
# Использование data-testid
button = page.get_by_test_id("submit-button")

# В HTML: <button data-testid="submit-button">Submit</button>
```

### page.get_by_placeholder()
```python
input = page.get_by_placeholder("Enter your name")
```

### page.get_by_label()
```python
input = page.get_by_label("Username")
```

## Композиция локаторов

*Композиция (цепочки, фильтры) нужна, когда один селектор недостаточен: например, «кнопка внутри формы» или «третья строка таблицы»; так точечно находим элемент в сложной вёрстке.*

### Chaining (цепочки)
```python
container = page.locator(".container")
button = container.locator("button")   # ищем кнопку только внутри container
page.locator("form").locator("input[name='email']").fill("test@example.com")  # цепочка до действия
```

### Filtering (фильтрация)
```python
button = page.locator("button").filter(has_text="Submit")  # оставляем только с текстом Submit
visible_button = page.locator("button").filter(has=page.locator(":visible"))  # только видимые

# Фильтр по атрибуту
enabled_button = page.locator("button").filter(has_not=page.locator("[disabled]"))  # кнопки без disabled

# Несколько фильтров
button = page.locator("button").filter(
    has_text="Submit"               # с текстом Submit
).filter(
    has_not=page.locator("[disabled]")  # и без атрибута disabled
)
```

### First, last, nth
```python
# Первый элемент
first_button = page.locator("button").first  # первая кнопка из найденных

# Последний элемент
last_button = page.locator("button").last   # последняя кнопка

# N-й элемент
third_button = page.locator("button").nth(2)  # третья кнопка (индексация с 0)
```

## Ожидание локаторов

*Явные ожидания (wait_for, expect) в тестах используют, когда нужно дождаться появления/исчезновения элемента или изменения URL перед проверкой.*

### wait_for
```python
# Ожидание видимости
page.locator("button").wait_for(state="visible")  # ждём видимости кнопки

# Ожидание скрытия
page.locator(".loading").wait_for(state="hidden")  # ждём скрытия элемента

# Ожидание удаления из DOM
page.locator(".temp-element").wait_for(state="detached")  # ждём удаления из DOM
```

### expect с локаторами
```python
from playwright.sync_api import expect  # утверждения для локаторов (to_be_visible, to_have_text и т.д.)

# Ожидание видимости
expect(page.locator("button")).to_be_visible()   # кнопка видима

# Ожидание текста
expect(page.locator("h1")).to_have_text("Welcome")  # в h1 текст "Welcome"

# Ожидание атрибута
expect(page.locator("input")).to_have_attribute("type", "text")  # type="text"

# Ожидание значения
expect(page.locator("input")).to_have_value("test")  # значение поля "test"

# Ожидание количества
expect(page.locator("li")).to_have_count(5)  # ровно 5 элементов li
```

## Стратегии работы с селекторами

*Централизованное хранение селекторов (классы, константы, data-testid) упрощает поддержку: при смене вёрстки правки вносятся в одном месте, тесты остаются читаемыми.*

### Хранение селекторов в отдельном классе/модуле

#### Класс селекторов
```python
# selectors/login_page.py
class LoginPageSelectors:                            # константы селекторов страницы логина
    USERNAME_INPUT = "input[name='username']"        # поле логина
    PASSWORD_INPUT = "input[name='password']"       # поле пароля
    SUBMIT_BUTTON = "button[type='submit']"         # кнопка отправки
    ERROR_MESSAGE = ".error-message"                 # блок с сообщением об ошибке
```

#### Использование
```python
from selectors.login_page import LoginPageSelectors  # класс с константами селекторов страницы логина

def test_login(page: Page):
    page.fill(LoginPageSelectors.USERNAME_INPUT, "test")   # ввод логина
    page.fill(LoginPageSelectors.PASSWORD_INPUT, "pass")   # ввод пароля
    page.click(LoginPageSelectors.SUBMIT_BUTTON)           # клик по кнопке входа
```

### Использование data-testid атрибутов

#### В HTML
```html
<button data-testid="submit-button">Submit</button>
<input data-testid="username-input" type="text">
```

#### В тестах
```python
page.get_by_test_id("submit-button").click()
page.get_by_test_id("username-input").fill("test")
```

### Создание переиспользуемых локаторов

#### Фабрика локаторов
```python
# locators/factory.py
class LocatorFactory:
    @staticmethod
    def button_by_text(text: str):
        return f"button:has-text('{text}')"
    
    @staticmethod
    def input_by_name(name: str):
        return f"input[name='{name}']"
    
    @staticmethod
    def element_by_test_id(test_id: str):
        return f"[data-testid='{test_id}']"
```

### Паттерн Locator Factory

#### Реализация
```python
# locators/base_locators.py
class BaseLocators:
    def __init__(self, page: Page):
        self.page = page
    
    def button(self, text: str = None, test_id: str = None):
        if test_id:
            return self.page.get_by_test_id(test_id)
        if text:
            return self.page.get_by_role("button", name=text)
        return self.page.locator("button")
    
    def input(self, name: str = None, placeholder: str = None):
        if name:
            return self.page.locator(f"input[name='{name}']")
        if placeholder:
            return self.page.get_by_placeholder(placeholder)
        return self.page.locator("input")
```

## Организация селекторов в проекте

*Организация селекторов по страницам/модулям (классы, словари, POM) масштабирует проект автотестов и упрощает онбординг новых сценариев.*

### Классы для селекторов (Selectors class)

#### Структура
```python
# selectors/login_selectors.py
class LoginSelectors:
    """Селекторы для страницы логина"""
    
    # Inputs
    USERNAME = "input[name='username']"
    PASSWORD = "input[name='password']"
    
    # Buttons
    SUBMIT = "button[type='submit']"
    FORGOT_PASSWORD = "a:has-text('Forgot password')"
    
    # Messages
    ERROR = ".error-message"
    SUCCESS = ".success-message"
    
    # Методы для создания локаторов
    @staticmethod
    def username_input(page: Page):
        return page.locator(LoginSelectors.USERNAME)
    
    @staticmethod
    def submit_button(page: Page):
        return page.locator(LoginSelectors.SUBMIT)
```

### Константы для селекторов

#### Файл с константами
```python
# constants/selectors.py
class Selectors:
    # Common
    LOADING = ".loading"
    ERROR = ".error"
    
    # Login page
    LOGIN_USERNAME = "input[name='username']"
    LOGIN_PASSWORD = "input[name='password']"
    LOGIN_SUBMIT = "button[type='submit']"
    
    # Dashboard
    DASHBOARD_TITLE = "h1.dashboard-title"
    DASHBOARD_LOGOUT = "button.logout"
```

### Словари селекторов

#### Использование словарей
```python
# selectors/selectors_dict.py
LOGIN_SELECTORS = {
    "username": "input[name='username']",
    "password": "input[name='password']",
    "submit": "button[type='submit']",
    "error": ".error-message"
}

DASHBOARD_SELECTORS = {
    "title": "h1.dashboard-title",
    "logout": "button.logout",
    "menu": ".main-menu"
}

# Использование
page.fill(LOGIN_SELECTORS["username"], "test")
```

### Интеграция селекторов в Page Object Model

#### Page класс с селекторами
```python
# pages/login_page.py
from selectors.login_selectors import LoginSelectors  # селекторы для LoginPage (поля, кнопки, ошибки)

class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.selectors = LoginSelectors
    
    def fill_username(self, username: str):
        self.page.fill(self.selectors.USERNAME, username)
    
    def fill_password(self, password: str):
        self.page.fill(self.selectors.PASSWORD, password)
    
    def click_submit(self):
        self.page.click(self.selectors.SUBMIT)
    
    def get_error_message(self):
        return self.page.locator(self.selectors.ERROR).text_content()
```

## Работа с динамическими селекторами

*Динамические селекторы (ID из ответа API, текст из данных) нужны в тестах, когда элемент зависит от данных (например, только что созданная запись в списке).*

### Селекторы с переменными
```python
# Динамический ID
user_id = 123
page.locator(f"#user-{user_id}")

# Динамический текст
status = "active"
page.locator(f"button:has-text('{status}')")

# Динамический атрибут
field_name = "email"
page.locator(f"input[name='{field_name}']")
```

### Использование regex
```python
# Частичное совпадение
page.locator("text=/Log.*/")

# Числовые значения
page.locator("text=/User \\d+/")
```

### Комбинированные селекторы
```python
# Поиск по нескольким условиям
page.locator("div").filter(
    has=page.locator("button"),
    has_text="Submit"
)
```

## Best practices для селекторов

*Следование best practices (data-testid, роли, централизация) уменьшает хрупкость тестов при рефакторинге UI и упрощает отладку.*

### Стабильность
```python
# ❌ Плохо - зависит от структуры
page.locator("div > div > div > button")

# ✅ Хорошо - использует data-testid
page.get_by_test_id("submit-button")

# ✅ Хорошо - использует роль
page.get_by_role("button", name="Submit")
```

### Читаемость
```python
# ❌ Плохо - неясный селектор
page.locator("div.container div:first-child button")

# ✅ Хорошо - понятный селектор
page.get_by_test_id("submit-button")

# ✅ Хорошо - с комментарием
# Кнопка отправки формы
SUBMIT_BUTTON = "button[type='submit']"
```

### Поддерживаемость
```python
# ❌ Плохо - хардкод селекторов
def test_login(page):
    page.fill("input[name='username']", "test")
    page.fill("input[name='password']", "pass")

# ✅ Хорошо - централизованные селекторы
class LoginSelectors:
    USERNAME = "input[name='username']"
    PASSWORD = "input[name='password']"

def test_login(page):
    page.fill(LoginSelectors.USERNAME, "test")
    page.fill(LoginSelectors.PASSWORD, "pass")
```

### Приоритет селекторов
1. **data-testid** - самый стабильный
2. **Role-based** - семантически правильный
3. **Text** - для текстовых элементов
4. **CSS/XPath** - когда другие не подходят

## Практические примеры

*Примеры показывают, как вынести селекторы в классы и связать их с Page Object — так обычно строят реальный фреймворк веб-тестов.*

### Пример: Организация селекторов
```python
# selectors/pages.py
class HomePageSelectors:
    NAVIGATION = "nav.main-nav"
    LOGIN_LINK = "a[href='/login']"
    SEARCH_INPUT = "input[type='search']"

class LoginPageSelectors:
    USERNAME = "input[name='username']"
    PASSWORD = "input[name='password']"
    SUBMIT = "button[type='submit']"
    ERROR = ".error-message"

# pages/base_page.py
class BasePage:
    def __init__(self, page: Page):
        self.page = page
    
    def get_locator(self, selector: str):
        return self.page.locator(selector)

# pages/login_page.py
from selectors.pages import LoginPageSelectors  # централизованные селекторы страницы логина
from pages.base_page import BasePage

class LoginPage(BasePage):
    def fill_username(self, username: str):
        self.page.fill(LoginPageSelectors.USERNAME, username)
    
    def fill_password(self, password: str):
        self.page.fill(LoginPageSelectors.PASSWORD, password)
    
    def submit(self):
        self.page.click(LoginPageSelectors.SUBMIT)
    
    def get_error(self):
        return self.page.locator(LoginPageSelectors.ERROR).text_content()
```

---

## Применение в нашем фреймворке

Продолжаем в папке **`framework`**: добавляем централизованное хранение селекторов и подготавливаем базу для Page Object (Урок 8). Предполагается, что у вас уже есть папка `tests/web/` и хотя бы один E2E-тест (из урока по Playwright).

**1.** Откройте папку **`framework`**.

**2.** Создайте папку **`selectors`**. В ней создайте файл **`selectors/__init__.py`** (пустой).

**3.** Создайте файл **`selectors/pages.py`** (или разбейте на файлы по страницам, например `selectors/login.py`). В нём опишите класс(ы) с константами селекторов. Пример для страницы логина:
```python
class LoginPageSelectors:
    USERNAME = "input[name='username']"   # замените на реальные селекторы
    PASSWORD = "input[name='password']"
    SUBMIT = "button[type='submit']"
```
По возможности используйте приоритет: data-testid, role-based, text, затем CSS.

**4.** Откройте в браузере фронт тестового приложения — **Orange HRM** (opensource-demo.orangehrmlive.com). Перейдите на страницу логина. Нажмите F12 (DevTools) → вкладка **Elements**. Найдите в DOM поля ввода и кнопку отправки. Готовые селекторы для страницы логина и дашборда Orange HRM приведены в **docs/OrangeHRM_E2E.md** — подставьте их в класс в **`selectors/pages.py`** (или сверьте свои с этим справочником).

**5.** В существующем E2E-тесте в **`tests/web/`** замените «сырые» строки селекторов на константы из класса. Пример: вместо `page.fill("input[name='username']", "user")` напишите `page.fill(LoginPageSelectors.USERNAME, "user")`, предварительно добавив импорт: `from selectors.pages import LoginPageSelectors`. Запустите тест и убедитесь, что он по-прежнему проходит.

**6.** Если тестируете несколько страниц (главная, дашборд), добавьте в **`selectors/pages.py`** классы **`HomePageSelectors`**, **`DashboardPageSelectors`** и т.д. с константами для кнопок, ссылок и полей этих страниц. Пока можно не использовать их в тестах — они пригодятся на следующем уроке при создании Page Object.

После этого урока селекторы собраны в одном месте; тесты в `tests/web/` используют их через классы. На следующем уроке мы добавим классы страниц (BasePage, LoginPage и др.), которые будут вызывать `page.locator(LoginPageSelectors.USERNAME)` и т.д.

---

## Распространённые ошибки и на что обратить внимание

- **Хрупкие селекторы:** селекторы, завязанные на длинные цепочки классов (например, `div > div > span.class1.class2`) или на порядок элементов, легко ломаются после правок вёрстки. Предпочтительны: `data-testid`, роль + имя, атрибут `name` для полей форм, короткие стабильные классы.
- **Дублирование селекторов в коде:** если один и тот же селектор прописан в нескольких тестах, при смене вёрстки придётся править много мест. Храните селекторы в одном модуле/классе (например, `selectors/pages.py`) и импортируйте константы.
- **Разные страницы — разные классы:** селекторы страницы логина и дашборда не смешивайте в одном классе. Разделяйте по классам/файлам (LoginPageSelectors, DashboardPageSelectors), чтобы проще искать и обновлять.
- **Регистр и кавычки в селекторах:** в CSS атрибуты чувствительны к регистру там, где это задано стандартом. В `input[name='username']` кавычки вокруг значения атрибута могут быть одинарными или двойными, но должны быть парными.
- **Проверка в DevTools:** перед тем как зафиксировать селектор, проверьте в консоли браузера `document.querySelector("ваш_селектор")` — должен находиться ровно нужный элемент. Если находится несколько — уточните селектор или используйте `.first`/фильтры в Playwright.
- **Ссылка на справочник:** актуальные селекторы для Orange HRM (логин, дашборд) собраны в **docs/OrangeHRM_E2E.md** — сверяйтесь с ними, чтобы не подбирать вручную то, что уже описано.
