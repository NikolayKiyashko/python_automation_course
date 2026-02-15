# Бонус: лучшие практики (Урок 7)

Лучшие практики по селекторам и локаторам в Playwright: стабильность, организация, поддерживаемость.

---

## Приоритет селекторов

1. **data-testid** — самый стабильный, не зависит от текста и стилей; договорись с фронтом о атрибутах для критичных элементов.
2. **Роли + имя** — `get_by_role("button", name="Submit")` — доступность и семантика.
3. **Текст** — `get_by_text("Submit")` для кнопок/ссылок; осторожно с переводами и пробелами.
4. **CSS по семантическим атрибутам** — `input[name="email"]`, `button[type="submit"]`.
5. **Избегай** хрупких цепочек классов (`div.class1 div.class2 span`) и индексов (`nth=0`), если можно обойтись ролью или testid.

```python
# Предпочтительно
page.get_by_test_id("submit-button")
page.get_by_role("button", name="Submit")
page.locator("input[name='email']")

# Только при необходимости
page.locator(".form button.primary").first
```

---

## Хранение селекторов

- Выноси селекторы в один слой: классы/модули/словари в папке `selectors/` или внутри Page-классов; в теле теста не должно быть «магических» строк с селекторами.

```python
# selectors/login.py
class LoginSelectors:
    USERNAME = "input[name='username']"
    PASSWORD = "input[name='password']"
    SUBMIT = "button[type='submit']"
    ERROR = "[data-testid='login-error']"
```

```python
# В Page или тесте
from selectors.login import LoginSelectors
page.locator(LoginSelectors.USERNAME).fill("admin")
```

- Для локаторов, зависящих от контекста (например, строка в строке таблицы), делай фабрики: функция, принимающая параметр и возвращающая селектор/локатор.

---

## Композиция и фильтрация

- Сужай область поиска от контейнера к элементу: так меньше шанс захватить не тот элемент при нескольких похожих на странице.

```python
form = page.locator("form#login")
form.locator("input[name='username']").fill("admin")
form.get_by_role("button", name="Login").click()
```

- Фильтруй по тексту/атрибуту: `page.get_by_role("row").filter(has_text="John")` вместо сложного XPath, когда возможно.

---

## Ожидание и assert

- Используй `expect(locator)` для утверждений — встроенное ожидание до таймаута уменьшает flaky.

```python
from playwright.sync_api import expect
expect(page.get_by_test_id("success-message")).to_be_visible()
expect(page).to_have_url("**/dashboard")
expect(page.get_by_role("heading", name="Welcome")).to_be_visible()
```

- Для явного ожидания перед действием: `locator.wait_for(state="visible")` или просто выполнять действие — Playwright сам ждёт готовности.

---

## Динамические селекторы

- Если id/класс генерируются (например, `id="item-123"`), используй частичное совпадение: `page.locator("[id^='item-']")` или данные из API (реальный id), переданные в тест.
- Избегай селекторов по порядковому номеру в списке, если список может меняться; привязывайся к содержимому (текст, data-атрибут).

```python
# Хрупко
page.locator("table tbody tr").nth(2)

# Лучше
page.get_by_role("row").filter(has_text="Expected Name")
```

---

## Интеграция с Page Object

- В Page-классах храни локаторы как атрибуты (или свойства), методы страницы вызывают действия по этим локаторам; тест не знает селекторов, только методы типа `login_page.fill_username("admin")`.
