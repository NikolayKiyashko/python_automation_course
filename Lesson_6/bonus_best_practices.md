# Бонус: лучшие практики (Урок 6)

Лучшие практики по установке Playwright, первому тесту, фикстурам и базовым действиям.

---

## Установка и окружение

- Устанавливай Playwright и браузеры в том же venv, что и проект; в CI добавляй шаг `playwright install` (или `playwright install --with-deps` для системных зависимостей).
- Фиксируй версии в requirements: `playwright==1.x`, `pytest-playwright==0.x`, чтобы прогоны были воспроизводимы.

```bash
pip install playwright pytest-playwright
playwright install chromium
```

---

## Использование фикстуры page

- Не создавай браузер/страницу вручную в тестах — используй фикстуру `page` из pytest-playwright; она даёт изолированную страницу и сама закрывает контекст после теста.

```python
def test_login(page):
    page.goto("https://example.com/login")
    page.get_by_role("textbox", name="Username").fill("admin")
    page.get_by_role("textbox", name="Password").fill("admin123")
    page.get_by_role("button", name="Login").click()
    expect(page).to_have_url("**/dashboard")
```

- Для кастомного контекста (размер окна, locale, permissions) настраивай фикстуру в conftest, переопределяя `browser_context_args` или создавая свою фикстуру context.

---

## Автоожидание и стабильность

- Не используй лишние `time.sleep()` — у Playwright встроено ожидание видимости и готовности к действию; если элемент не найден или не кликабелен, увеличивай timeout локатора или действия, а не паузу.

```python
# Плохо
page.click("button")
time.sleep(2)
page.click("next")

# Лучше
page.get_by_role("button", name="Submit").click()
page.get_by_role("button", name="Next").click()  # Playwright дождётся появления и кликабельности
```

- При необходимости явного ожидания: `page.wait_for_selector(...)` или `expect(locator).to_be_visible()`.

---

## Базовые действия: goto, fill, click

- После навигации при необходимости жди готовности: `page.wait_for_load_state("networkidle")` или `"domcontentloaded"` — в зависимости от приложения.
- Для полей ввода предпочитай `fill()` (очищает и вводит) вместо `type()` посимвольно, если не нужна имитация набора с задержкой.

```python
page.goto(url)
page.wait_for_load_state("domcontentloaded")
page.get_by_label("Email").fill("user@example.com")
page.get_by_role("button", name="Submit").click()
```

- Для клика по кнопке/ссылке предпочитай роли и текст: `get_by_role("button", name="Submit")`, чтобы не зависеть от класса и разметки.

---

## Скриншоты и видео

- Включай запись видео при падении в конфиге pytest-playwright; скриншот при падении можно добавить в хуке или в Allure (attach). Не сохраняй скриншоты каждого шага по умолчанию — только при падении или по флагу, иначе раздуется объём артефактов.

```python
# conftest.py (пример для pytest-playwright)
def pytest_configure(config):
    config.option.video = "on-first-failure"
    config.option.screenshot = "on-first-failure"
```

---

## Конфигурация (pytest.ini / pyproject.toml)

- Задай базовый URL и опции браузера (headed/headless) через переменные окружения или опции pytest, чтобы локально можно было смотреть прогон в headed, в CI — headless.

```ini
[pytest]
addopts = --browser chromium --headed=false
```

Или через переменную: `HEADED=true pytest tests/`.
