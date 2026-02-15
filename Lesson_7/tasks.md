# Задания к Уроку 7 (тема: Введение в Playwright, установка и основы)

Выполните задания в папке **`framework`** после прохождения теории и блока **«Применение в нашем фреймворке»** в **theory.md**. E2E-сервис: **Orange HRM** (см. **docs/OrangeHRM_E2E.md**). При затруднениях используйте ИИ-помощника.

---

## Задание 1. Установка Playwright и браузеров

1. В папке **`framework`** активируйте виртуальное окружение. Установите:  
   `pip install playwright pytest-playwright`  
   Выполните установку браузеров (один раз):  
   `playwright install`  
   Добавьте в **`requirements.txt`** строки:  
   `playwright`  
   `pytest-playwright`

<!-- **Решение:** В папке `framework`: активация venv → `pip install playwright pytest-playwright` → `playwright install`. В **requirements.txt** добавить строки `playwright` и `pytest-playwright`. -->

---

## Задание 2. Структура веб-тестов

1. Создайте папку **`tests/web`** и файл **`tests/web/__init__.py`** (пустой).
2. (Рекомендуется) Откройте в браузере вручную страницу Orange HRM (логин), выполните сценарий: введите логин и пароль (Admin / admin123), нажмите Login. Запомните URL и какие элементы нажимаете и заполняете — так проще перенести шаги в код.

<!-- **Решение:** Создать **tests/web/** и **tests/web/__init__.py**. URL логина и креды — в **docs/OrangeHRM_E2E.md**. -->

---

## Задание 3. Первый E2E-тест

1. Создайте файл **`tests/web/test_login.py`**. Напишите один тест (функция с аргументом **`page`** — фикстура pytest-playwright):  
   - **`page.goto(...)`** — переход на страницу логина Orange HRM (полный URL см. в **docs/OrangeHRM_E2E.md**).  
   - **`page.fill(...)`** — заполнение поля username и поля password (креды: Admin / admin123).  
   - **`page.click(...)`** — клик по кнопке отправки формы.  
   - Проверка: **`expect(page).to_have_url(...)`** — редирект на дашборд (URL содержит `dashboard/index` или аналогичный путь из справочника).
2. При необходимости добавьте в **`pytest.ini`** в корне `framework` настройки Playwright (например, **`base_url`** для тестового фронта) или оставьте полный URL в **`page.goto(...)`**.

<!-- **Решение:**
```python
# tests/web/test_login.py
from playwright.sync_api import Page, expect

def test_login(page: Page):
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    page.fill("input[name='username']", "Admin")
    page.fill("input[name='password']", "admin123")
    page.click("button[type='submit']")
    expect(page).to_have_url("https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index")
``` -->

---

## Задание 4. Запуск и отладка

1. Запустите только веб-тесты:  
   `pytest tests/web/ -v`  
   Убедитесь, что браузер запускается и тест проходит.
2. При падении: проверьте URL, креды и селекторы (откройте страницу в браузере и DevTools, найдите поля и кнопку). Селекторы для Orange HRM — в **docs/OrangeHRM_E2E.md**.

<!-- **Решение:** Запуск из `framework`: `pytest tests/web/ -v`. При ошибке — сверить URL и селекторы с **docs/OrangeHRM_E2E.md**. -->

---

## Критерии выполнения

- Playwright и pytest-playwright установлены, браузеры установлены через **playwright install**.
- Папка **tests/web/** создана, в ней есть хотя бы один тест.
- Тест выполняет переход на страницу логина, заполнение полей, клик и проверку URL.
- **`pytest tests/web/ -v`** из папки **framework** находит и успешно выполняет тест(ы).
- Используются URL и креды из **docs/OrangeHRM_E2E.md**.
