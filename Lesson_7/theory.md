# Урок 6: Введение в Playwright, установка и основы

## Что такое Playwright

*Playwright в автотестах используют для E2E-тестов веб-интерфейса: логин, формы, критические сценарии; он даёт стабильные тесты и удобную отладку (trace, видео).*

Playwright - это современный инструмент для автоматизации браузеров, разработанный Microsoft. Он поддерживает Chromium, Firefox и WebKit.

### Преимущества Playwright над Selenium
- **Автоматическое ожидание** - элементы ждут готовности автоматически
- **Быстрота** - быстрее чем Selenium
- **Надежность** - меньше flaky тестов
- **Встроенная поддержка сетевых запросов** - перехват и мокирование
- **Автоматическая запись видео** - при падении тестов
- **Trace viewer** - отладка тестов
- **Поддержка нескольких браузеров** из коробки

## Установка Playwright

*Установка Playwright и браузеров — первый шаг к запуску веб-автотестов; без этого pytest-playwright не сможет открыть браузер.*

### Установка библиотеки
```bash
pip install playwright
pip install pytest-playwright
```

### Установка браузеров
```bash
playwright install
```

### Установка конкретных браузеров
```bash
playwright install chromium
playwright install firefox
playwright install webkit
```

## Поддержка браузеров

*Выбор браузера (Chromium/Firefox/WebKit) нужен для кросс-браузерных проверок и отладки в привычном браузере; в CI часто используют один браузер.*

### Доступные браузеры
- **Chromium** - Chrome, Edge, Opera
- **Firefox** - Mozilla Firefox
- **WebKit** - Safari

### Выбор браузера
```python
from playwright.sync_api import sync_playwright  # контекстный менеджер для запуска Playwright

with sync_playwright() as p:        # контекстный менеджер: запуск и остановка Playwright
    browser = p.chromium.launch()   # или p.firefox.launch(), p.webkit.launch()
    page = browser.new_page()      # новая вкладка (страница)
    # ...
```

## Первый тест с Playwright

*Первый тест закрепляет цепочку: фикстура page → goto → проверка; на этой основе строятся все последующие E2E-сценарии.*

### Базовый тест
```python
# Как работает: фикстура page даёт объект страницы браузера; goto открывает URL; expect проверяет условие (заголовок, текст, видимость) с автоожиданием.
# Зачем: E2E-тесты имитируют пользователя — открыть страницу, что-то сделать, проверить результат. Playwright сам ждёт готовности элементов.
# Применение: проверка логина, заполнение форм, клики по кнопкам, проверка сообщений и редиректов; критичные сценарии после деплоя.

from playwright.sync_api import Page, expect  # Page — объект страницы; expect — утверждения (to_have_title и т.д.)

def test_basic(page: Page):         # page — фикстура от pytest-playwright
    page.goto("https://opensource-demo.orangehrmlive.com")  # переход по URL
    expect(page).to_have_title("Example Domain")  # проверка заголовка страницы
```

### Запуск теста
```bash
pytest test_example.py
```

## Playwright fixtures

*Фикстуры page, browser, context в pytest-playwright управляют жизненным циклом браузера и изолируют тесты; их настраивают в conftest.py.*

### page fixture
```python
def test_with_page(page: Page):    # page предоставляется pytest-playwright
    page.goto("https://opensource-demo.orangehrmlive.com")
    title = page.title()            # получить <title> страницы
    assert "Example" in title
```

### browser fixture
```python
def test_with_browser(browser: Browser):  # браузер уже запущен
    context = browser.new_context()       # изолированный контекст (cookies, storage)
    page = context.new_page()
    page.goto("https://opensource-demo.orangehrmlive.com")
    context.close()                # освобождаем контекст
```

### context fixture
```python
def test_with_context(context: BrowserContext):  # контекст без переиспользования страницы
    page = context.new_page()      # создаём страницу из контекста
    page.goto("https://opensource-demo.orangehrmlive.com")  # переход по URL
```

## Настройка конфигурации

*Конфигурация (pytest.ini, conftest) задаёт браузер, headless/headed и фикстуры; без неё каждый разработчик мог бы подключать Playwright по-разному.*

### pytest.ini
```ini
[pytest]
addopts = --browser chromium
```

### conftest.py
```python
import pytest  # fixture
from playwright.sync_api import Playwright, Browser, BrowserContext, Page  # типы для фикстур браузера и страницы

@pytest.fixture(scope="session")
def playwright() -> Playwright:    # один раз на сессию — экземпляр Playwright
    with sync_playwright() as p:   # контекстный менеджер
        yield p                    # отдаём p тестам; по завершении сессии — выход

@pytest.fixture(scope="session")
def browser(playwright: Playwright) -> Browser:
    browser = playwright.chromium.launch(headless=False)  # headless=False — видимый браузер
    yield browser                  # отдаём браузер; после тестов — закрываем
    browser.close()                # teardown: закрытие браузера

@pytest.fixture
def context(browser: Browser) -> BrowserContext:  # новый контекст на тест (изоляция)
    context = browser.new_context()  # новый контекст (cookies, storage отдельно)
    yield context                  # отдаём контекст тесту
    context.close()                # teardown: закрытие контекста

@pytest.fixture
def page(context: BrowserContext) -> Page:  # новая страница на тест
    page = context.new_page()      # новая вкладка
    yield page                     # отдаём страницу тесту
    page.close()                   # teardown: закрытие страницы
```

## Автоматическое ожидание элементов

*Автоожидание в Playwright снижает количество flaky-тестов: не нужно вручную ставить sleep, элементы дожидаются готовности перед действием.*

**Как это работает:** перед действием (click, fill) Playwright ждёт, пока элемент будет в DOM, видим, стабилен и доступен для действия.
**Зачем:** избежать падений из-за «элемент ещё не появился»; не писать time.sleep и явные wait. 
**Применение:** стабильные E2E-тесты без ручных ожиданий; клик по кнопке после загрузки формы; заполнение полей без sleep.

### Auto-waiting
Playwright автоматически ждет готовности элементов:
- **Attached** - элемент в DOM
- **Visible** - элемент видим
- **Stable** - элемент стабилен
- **Enabled** - элемент включен
- **Editable** - элемент редактируемый

```python
# Playwright автоматически ждёт: элемент в DOM, видим, стабилен, включён
page.click("button")               # ждёт, пока кнопка станет кликабельной
page.fill("input", "text")         # ждёт доступности поля, затем вводит текст
```

### Явное ожидание
```python
from playwright.sync_api import expect  # to_be_visible, to_have_text, to_have_attribute

expect(page.locator("button")).to_be_visible()   # ждём видимости кнопки
expect(page.locator("h1")).to_have_text("Welcome")  # ждём точный текст в h1
expect(page.locator("input")).to_have_attribute("type", "text")  # проверка атрибута
```

## Базовые действия

*goto, click, fill — базовые действия для сценариев: открыть страницу, заполнить форму, нажать кнопку; на них строится большинство E2E-тестов.*

### goto - переход на страницу
```python
page.goto("https://opensource-demo.orangehrmlive.com")   # переход; по умолчанию ждёт load
page.goto("https://opensource-demo.orangehrmlive.com", wait_until="networkidle")  # ждать пока сеть не станет пустой
```

### click - клик
```python
page.click("button#submit")        # селектор по id
page.click("text=Login")          # клик по элементу с текстом "Login"
page.click("button", button="right")   # правый клик (контекстное меню)
page.click("button", click_count=2)   # двойной клик
```

### fill - заполнение поля
```python
# Селекторы под Orange HRM: см. docs/OrangeHRM_E2E.md
page.fill("input[name='username']", "Admin")     # очищает поле и вводит текст
page.fill("input[name='password']", "admin123")  # поле пароля на странице логина
```

### type - ввод текста как человек это делает
```python
page.type("input", "text", delay=100)  # ввод с паузой 100 мс между символами (имитация человека)
```

### Другие действия
```python
page.hover("button")               # наведение мыши на элемент
page.select_option("select", "option_value")  # выбор опции в <select> по value
page.check("input[type='checkbox']")   # отметить чекбокс
page.uncheck("input[type='checkbox']")
page.check("input[type='radio'][value='option1']")  # выбрать радиокнопку
```

## Скриншоты

*Скриншоты в тестах нужны для анализа падений и доказательства бага; их часто делают при падении (хук в conftest) и прикрепляют к Allure.*

### Автоматические скриншоты
```python
page.screenshot(path="screenshot.png")   # видимая область страницы
page.locator("button").screenshot(path="button.png")  # только элемент
page.screenshot(path="full_page.png", full_page=True)  # вся страница с прокруткой
```

### Настройка в conftest.py
```python
@pytest.fixture(autouse=True)
def screenshot_on_failure(page: Page, request):  # request — доступ к данным теста
    yield
    if request.node.rep_call.failed:   # тест упал (нужен pytest-html или аналог для rep_call)
        page.screenshot(path=f"screenshots/{request.node.name}.png")
```

## Видео

*Запись видео при падении теста помогает воспроизвести сценарий и понять, на каком шаге и что пошло не так; включают через конфиг контекста.*

### Автоматическая запись видео
```python
@pytest.fixture
def context(browser: Browser):
    context = browser.new_context(
        record_video_dir="videos/",   # папка для сохранения видео
        record_video_size={"width": 1280, "height": 720}
    )
    yield context
    context.close()                  # видео сохраняется при закрытии контекста
```

### Настройка в pytest.ini
```ini
[pytest]
playwright_context_args = {"record_video_dir": "videos/"}
```

## Практические примеры

*Примеры показывают типичные E2E-сценарии: логин и отправка формы с проверками через expect — так выглядят реальные веб-тесты.*

### Пример: Простой тест логина (Orange HRM)
```python
# Креды и селекторы — см. docs/OrangeHRM_E2E.md
def test_login(page: Page):
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    page.fill("input[name='username']", "Admin")
    page.fill("input[name='password']", "admin123")
    page.click("button[type='submit']")   # отправка формы
    expect(page).to_have_url("https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index")  # проверка редиректа
```

### Пример: Логин и проверка дашборда (Orange HRM)
```python
def test_login_and_dashboard(page: Page):
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    page.fill("input[name='username']", "Admin")
    page.fill("input[name='password']", "admin123")
    page.click("button[type='submit']")
    
    # Проверка перехода на дашборд и видимости меню
    expect(page).to_have_url(re.compile(r".*dashboard/index"))
    expect(page.locator(".oxd-sidepanel")).to_be_visible()  # боковое меню Orange HRM
```

---

## Применение в нашем фреймворке

Продолжаем в папке **`framework`**: добавляем веб-тесты на Playwright в тот же проект, где уже есть API-тесты. Ниже — пошаговая инструкция.

**1.** Откройте папку **`framework`** и активируйте виртуальное окружение.

**2.** Установите Playwright и плагин для pytest:  
`pip install playwright pytest-playwright`

**3.** Установите браузеры (один раз):  
`playwright install`

**4.** Добавьте в **`requirements.txt`** строки:  
`playwright`  
`pytest-playwright`

**5.** Создайте папку **`tests/web`**. В ней создайте файл **`tests/web/__init__.py`** (пустой).

**6.** (Рекомендуется) Откройте в браузере фронт вашего тестового приложения. Вручную выполните сценарий, который будете автоматизировать (например: зайти на главную, нажать кнопку, заполнить поле). Запомните URL и элементы — так проще перенести шаги в код.

**7.** Создайте файл **`tests/web/test_login.py`** (или `test_home_page.py` — под ваш сценарий). В файле напишите один тест: функция с аргументом **`page`** (фикстура от pytest-playwright). Внутри теста:  
- `page.goto("URL вашего фронта")` — переход на страницу;  
- одно или несколько действий: `page.fill("селектор", "текст")`, `page.click("селектор")`;  
- проверка через `expect(page.locator("...")).to_have_text(...)` или `expect(page).to_have_url(...)`.  
Селекторы пока можно задать строками (CSS или text); на следующем уроке вынесем их в отдельный модуль.

**8.** При необходимости добавьте в **`pytest.ini`** в корне `framework` настройки Playwright (например, `base_url` для тестового фронта), чтобы в тестах можно было писать относительные пути. Либо оставьте полный URL в `page.goto(...)`.

**9.** Запустите только веб-тесты из папки `framework`:  
`pytest tests/web/ -v`  
Убедитесь, что браузер запускается и тест проходит. При падении проверьте URL и селекторы (откройте страницу в браузере и DevTools и найдите нужные элементы).

После этого урока в `framework` есть и API-тесты (`tests/api/`), и E2E-тесты (`tests/web/`). На следующем уроке добавим организацию селекторов и страницы (Page Object).

---

## Распространённые ошибки и на что обратить внимание

- **Браузеры не установлены:** после `pip install playwright` нужно один раз выполнить `playwright install`, иначе при запуске тестов будет ошибка о недоступности браузера. В CI это тоже необходимо.
- **Фикстура page:** тест должен принимать фикстуру `page` как аргумент (от pytest-playwright). Если писать свой контекст и страницу вручную, не забывайте закрывать контекст/браузер в конце, иначе ресурсы останутся висеть.
- **Селектор не найден / timeout:** тест падает по таймауту — элемент не появился. Проверьте URL (страница та, что нужна?), селектор в DevTools (элемент есть и видим?), возможно страница грузится долго — увеличьте timeout или дождитесь конкретного элемента перед действием.
- **Действие до загрузки:** не вызывайте `click` или `fill` сразу после `goto` — дождитесь появления формы (Playwright делает auto-wait, но при медленной сети можно добавить `page.wait_for_selector(...)` перед действием).
- **Проверка URL и текста:** для проверки редиректа после логина используйте полный URL или регулярное выражение (`re.compile(r".*dashboard")`). Убедитесь, что ожидаемый текст совпадает с тем, что реально на странице (пробелы, регистр).
- **Запуск только веб-тестов:** чтобы не трогать API-тесты, запускайте `pytest tests/web/ -v`. Убедитесь, что в тестах указан правильный URL фронта (Orange HRM — см. **docs/OrangeHRM_E2E.md**).
