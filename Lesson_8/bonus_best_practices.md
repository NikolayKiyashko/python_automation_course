# Бонус: лучшие практики (Урок 8)

Лучшие практики по Page Object Model, формам, модалкам, вкладкам и сетевым перехватам в Playwright.

---

## Page Object Model (POM)

- Один класс — одна страница (или один логический экран); URL, локаторы и действия над элементами инкапсулированы в классе. Тест вызывает только методы страницы.

```python
class LoginPage(BasePage):
    def __init__(self, page: Page, base_url: str):
        super().__init__(page)
        self.url = f"{base_url}/login"
        self.username = page.get_by_label("Username")
        self.password = page.get_by_label("Password")
        self.submit = page.get_by_role("button", name="Login")

    def open(self):
        self.page.goto(self.url)

    def login(self, username: str, password: str):
        self.username.fill(username)
        self.password.fill(password)
        self.submit.click()
```

- Базовый класс хранит общее: `goto`, `wait_for_load`, общие элементы (header, footer). Наследники добавляют свои локаторы и методы.

---

## Композиция Page объектов

- Если на странице есть повторяющиеся блоки (таблица, сайдбар), вынеси их в отдельный класс и используй композицию в Page.

```python
class TableSection:
    def __init__(self, page: Page, selector: str):
        self.root = page.locator(selector)
        self.rows = self.root.get_by_role("row")

class UsersPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.table = TableSection(page, "table.users")
```

---

## Формы: fill, select, check

- Для полей используй `fill`; для select — `select_option` по value или label; для чекбоксов — `check()`/`uncheck()`. После изменений при необходимости жди ответа сети или появления следующего элемента.

```python
page.get_by_label("Country").select_option("RU")
page.get_by_role("checkbox", name="Accept terms").check()
page.get_by_label("Date").fill("2025-01-15")
```

- Модалки (диалоги): перехватывай через `page.on("dialog", handler)` до действия, которое открывает диалог; в handler вызывай `dialog.accept()` или `dialog.dismiss()`.

```python
page.on("dialog", lambda d: d.accept())
page.get_by_role("button", name="Delete").click()
```

---

## Вкладки и окна

- Получи контекст нового окна через `page.context.wait_for_event("page")` после клика, открывающего новую вкладку; переключайся на новую page и закрывай её по завершении, чтобы не засорять контекст.

```python
with page.context.expect_page() as new_page_info:
    page.get_by_role("link", name="Open in new tab").click()
new_page = new_page_info.value
new_page.wait_for_load_state()
# работа с new_page
new_page.close()
```

---

## iframe

- Входи в фрейм через `frame = page.frame_locator("iframe#id")` или `page.frames`; все последующие локаторы строятся от `frame`, а не от `page`.

```python
frame = page.frame_locator("iframe[name='content']")
frame.get_by_role("button", name="Submit").click()
```

---

## Перехват сети (intercept, route)

- Используй для мока ответов API, блокировки трекеров или проверки, что запрос ушёл с нужными данными. Очищай перехваты после теста (один тест — один сценарий перехвата).

```python
page.route("**/api/users", lambda route: route.fulfill(status=200, body='{"id":1}'))
page.goto("/users")
# проверки при замоканном API
page.unroute("**/api/users")  # при необходимости
```

- Для проверки запросов: сохраняй запрос в переменную в route и потом assert по `request.post_data`, заголовкам и т.д.

---

## Скриншоты и Allure

- При падении E2E прикрепляй скриншот в Allure в хуке или в фикстуре с `request.node` и `allure.attach`; так в отчёте будет видно состояние страницы в момент падения.

```python
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed and "page" in item.funcargs:
        page = item.funcargs["page"]
        allure.attach(page.screenshot(), name="failure", attachment_type=allure.attachment_type.PNG)
```
