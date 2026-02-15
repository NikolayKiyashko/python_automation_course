# Задания к Уроку 8: Page Object Model и продвинутые техники Playwright

Выполните задания в папке **`framework`** после прохождения теории и блока **«Применение в нашем фреймворке»** в **theory.md**. E2E: **Orange HRM** (см. **docs/OrangeHRM_E2E.md**). При затруднениях используйте ИИ-помощника.

---

## Задание 1. BasePage и LoginPage

1. Создайте папку **`pages`** и файл **`pages/__init__.py`** (пустой).
2. В **`pages/base_page.py`** реализуйте класс **`BasePage`**:  
   - `__init__(self, page)` — сохраняет `self.page` (объект Playwright).  
   - Метод **`goto(self, url)`** — вызывает `self.page.goto(url)`.  
   - При необходимости добавьте метод ожидания загрузки, например **`wait_for_load_state(self, state="domcontentloaded")`**.
3. В **`pages/login_page.py`** реализуйте класс **`LoginPage(BasePage)`**:  
   - В конструкторе вызывайте **`super().__init__(page)`**.  
   - Локаторы полей и кнопки берите из **`selectors/pages.py`** (LoginPageSelectors) или задайте через **`page.locator(...)`**.  
   - Методы: **`fill_username(self, text)`**, **`fill_password(self, text)`**, **`click_submit()`**.  
   - Метод **`login(self, username, password)`** — последовательно вызывает fill_username, fill_password, click_submit.

<!-- **Решение:**
```python
# pages/base_page.py
from playwright.sync_api import Page

class BasePage:
    def __init__(self, page: Page):
        self.page = page
    def goto(self, url: str):
        self.page.goto(url)
```
```python
# pages/login_page.py
from pages.base_page import BasePage
from selectors.pages import LoginPageSelectors

class LoginPage(BasePage):
    def fill_username(self, text: str):
        self.page.fill(LoginPageSelectors.USERNAME, text)
    def fill_password(self, text: str):
        self.page.fill(LoginPageSelectors.PASSWORD, text)
    def click_submit(self):
        self.page.click(LoginPageSelectors.SUBMIT)
    def login(self, username: str, password: str):
        self.fill_username(username)
        self.fill_password(password)
        self.click_submit()
``` -->

---

## Задание 2. DashboardPage

1. Создайте файл **`pages/dashboard_page.py`**. Класс **`DashboardPage(BasePage)`**:  
   - Метод **`is_loaded()`** — проверяет, что страница дашборда загружена (например, видимость элемента из **DashboardPageSelectors** или проверка URL).  
   - При необходимости добавьте метод **`logout()`** (если в проекте тестируете логаут).
2. Селекторы для дашборда возьмите из **docs/OrangeHRM_E2E.md** или из **selectors/pages.py** (DashboardPageSelectors).

<!-- **Решение:**
```python
# pages/dashboard_page.py
from pages.base_page import BasePage
from selectors.pages import DashboardPageSelectors

class DashboardPage(BasePage):
    def is_loaded(self):
        return self.page.locator(DashboardPageSelectors.SIDEPANEL).is_visible()
        # или: return "dashboard" in self.page.url
``` -->

---

## Задание 3. Рефакторинг теста под POM

1. Откройте существующий тест в **`tests/web/test_login.py`** (или аналог). Перепишите его так, чтобы в теле теста **не было** прямых вызовов **`page.fill`**, **`page.click`** и строк-селекторов.  
   - Создайте **`LoginPage(page)`** и **`DashboardPage(page)`**.  
   - Вызовите **`login_page.goto(url_логина)`** (URL из **docs/OrangeHRM_E2E.md**).  
   - Вызовите **`login_page.login("Admin", "admin123")`.  
   - Проверки: через **`dashboard_page.is_loaded()`** и/или **`assert "dashboard" in page.url`** или **`expect(page).to_have_url(...)`**.
2. Запустите веб-тесты:  
   `pytest tests/web/ -v`  
   Убедитесь, что сценарий проходит.

<!-- **Решение:**
```python
# tests/web/test_login.py
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage

LOGIN_URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"

def test_login(page):
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)
    login_page.goto(LOGIN_URL)
    login_page.login("Admin", "admin123")
    assert dashboard_page.is_loaded()
    assert "dashboard" in page.url
``` -->

---

## Задание 4. Фикстура залогиненной страницы (опционально)

1. В **`tests/conftest.py`** добавьте фикстуру **`logged_in_page`** (или **`authenticated_page`**): создаёт контекст/страницу, открывает страницу логина, выполняет логин через **`LoginPage(page).login("Admin", "admin123")`**, возвращает **`page`** (или объект нужной страницы). Используйте эту фикстуру в тесте, который проверяет сценарий уже после входа (например, проверка видимости меню дашборда).

<!-- **Решение:**
```python
@pytest.fixture
def logged_in_page(page):
    login_page = LoginPage(page)
    login_page.goto(LOGIN_URL)
    login_page.login("Admin", "admin123")
    return page
``` -->

---

## Критерии выполнения

- **BasePage**, **LoginPage**, **DashboardPage** реализованы; селекторы берутся из **selectors/pages** или из справочника.
- В тестах нет селекторов и низкоуровневых **page.fill/click** в теле теста — только методы страниц.
- **`pytest tests/web/ -v`** проходит; при падении проверены селекторы и URL в **docs/OrangeHRM_E2E.md**.
- Код читается как сценарий: goto → login → проверка дашборда.
