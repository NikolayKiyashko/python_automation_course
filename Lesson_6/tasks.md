# Задания к Уроку 6 (тема: Селекторы и локаторы в Playwright)

Выполните задания в папке **`framework`** после прохождения теории и блока **«Применение в нашем фреймворке»** в **theory.md**. E2E-сервис: **Orange HRM** (см. **docs/OrangeHRM_E2E.md**). При затруднениях используйте ИИ-помощника.

---

## Задание 1. Централизованные селекторы

1. В **`framework`** создайте папку **`selectors`** и файл **`selectors/__init__.py`** (пустой).
2. Создайте файл **`selectors/pages.py`**. Опишите класс **`LoginPageSelectors`** с константами для страницы логина Orange HRM (см. **docs/OrangeHRM_E2E.md**):  
   - поле username,  
   - поле password,  
   - кнопка отправки (submit).  
   При необходимости добавьте класс **`DashboardPageSelectors`** с константами для дашборда (например, боковое меню, заголовок).

<!-- **Решение:**
```python
# selectors/pages.py
class LoginPageSelectors:
    USERNAME = "input[name='username']"
    PASSWORD = "input[name='password']"
    SUBMIT = "button[type='submit']"

class DashboardPageSelectors:
    SIDEPANEL = ".oxd-sidepanel"
    TITLE = "h6.oxd-text"
``` -->

---

## Задание 2. Использование селекторов в тестах

1. Откройте существующий E2E-тест в **`tests/web/`** (если его ещё нет — создайте минимальный тест: переход на страницу логина Orange HRM и заполнение полей по селекторам из справочника).
2. Замените «сырые» строки селекторов на константы из **`LoginPageSelectors`**. Пример: вместо `page.fill("input[name='username']", "Admin")` используйте `page.fill(LoginPageSelectors.USERNAME, "Admin")` с импортом из `selectors.pages`.
3. Запустите веб-тесты:  
   `pytest tests/web/ -v`  
   Убедитесь, что тест по-прежнему проходит.

<!-- **Решение:**
```python
# tests/web/test_login.py
from selectors.pages import LoginPageSelectors

def test_login(page):
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    page.fill(LoginPageSelectors.USERNAME, "Admin")
    page.fill(LoginPageSelectors.PASSWORD, "admin123")
    page.click(LoginPageSelectors.SUBMIT)
    assert "dashboard" in page.url
``` -->

---

## Задание 3. Проверка селекторов в DevTools

1. Откройте в браузере страницу логина Orange HRM:  
   https://opensource-demo.orangehrmlive.com/web/index.php/auth/login  
2. Откройте DevTools (F12) → вкладка **Elements**. Найдите в DOM поля ввода username и password и кнопку Login. Убедитесь, что селекторы из **`selectors/pages.py`** соответствуют реальным атрибутам (например, `name="username"`, `name="password"`, `button[type="submit"]`). При расхождении обновите константы в **`selectors/pages.py`** и сверьтесь с **docs/OrangeHRM_E2E.md**.

<!-- **Решение:** Открыть страницу логина → F12 → Elements → найти `input[name="username"]`, `input[name="password"]`, `button[type="submit"]`. Если атрибуты другие — скорректировать константы в **selectors/pages.py** по **docs/OrangeHRM_E2E.md**. -->

---

## Задание 4. Расширение селекторов (опционально)

1. Если тестируете несколько страниц (логин, дашборд), добавьте в **`selectors/pages.py`** классы **`HomePageSelectors`**, **`DashboardPageSelectors`** с константами для кнопок, ссылок, заголовков. Пока можно не использовать их в тестах — они пригодятся на следующем уроке при создании Page Object.

<!-- **Решение:** Добавить в **selectors/pages.py** класс **DashboardPageSelectors** с константами из **docs/OrangeHRM_E2E.md** (SIDEPANEL, USER_MENU и т.д.). -->

---

## Критерии выполнения

- Класс(ы) селекторов в **`selectors/pages.py`** соответствуют документации Orange HRM и реальной вёрстке.
- В веб-тестах используются константы из селекторов, а не строки «в лоб».
- Тесты **`pytest tests/web/ -v`** проходят.
- Селекторы проверены в DevTools; при изменении вёрстки достаточно править только **selectors/pages.py**.
