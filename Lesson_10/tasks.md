# Задания к Уроку 10: Управление конфигурацией, данными, логированием и отчётностью

Выполните задания в папке **`framework`** после прохождения теории и блока **«Применение в нашем фреймворке»** в **theory.md**. При затруднениях используйте ИИ-помощника.

---

## Задание 1. Конфигурация окружений

1. Соберите все настройки окружений в одном месте: **`config/settings.py`** (или отдельные модули). Реализуйте выбор конфигурации по переменной окружения **`ENV`** (dev, staging, prod): словарь или класс с **base_url**, **api_url** (если отличается), таймаутами. Импортируйте эти значения в клиентах и в тестах из config.
2. Используйте **`.env`** в корне **`framework`** и **python-dotenv**: в начале загрузки конфига вызовите **`load_dotenv()`**, читайте переменные через **`os.getenv(...)`**. Файл **`.env`** добавьте в **`.gitignore`** (не коммитьте секреты). В **`.env`** задайте минимум: **ENV=dev**, **BASE_URL**, при необходимости **USERNAME**/**PASSWORD** для E2E (Orange HRM: Admin / admin123).

<!-- **Решение:** См. задание 2 Урока 5 (конфиг по ENV). В **.env**: `ENV=dev`, `BASE_URL=https://opensource-demo.orangehrmlive.com`, при необходимости `USERNAME=Admin`, `PASSWORD=admin123`. В начале **config/settings.py**: `load_dotenv()`. -->

---

## Задание 2. Логирование

1. В **`tests/conftest.py`** или в **`config/logging_config.py`** настройте **logging**: уровень (INFO или DEBUG), формат сообщений, при необходимости вывод в файл. В тестах и в ключевых местах (API-клиент, BasePage) создайте логгер: **`logger = logging.getLogger(__name__)`** и добавляйте вызовы **`logger.info(...)`** при входе в тест, при вызове API, при переходе по странице.
2. Обновите **requirements.txt**, если подключали **python-dotenv** или другие зависимости.

<!-- **Решение:**
```python
# config/logging_config.py или в conftest
import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
# В тестах: logger = logging.getLogger(__name__); logger.info("Начало теста ...")
``` -->

---

## Задание 3. Allure и скриншоты при падении

1. Убедитесь, что в тестах используются **`@allure.step`**, **`@allure.title`**; при необходимости **`allure.attach`** для JSON и логов.
2. Для E2E-тестов добавьте в **conftest** хук или фикстуру, которая при **падении** теста делает **скриншот** страницы и прикрепляет его к отчёту Allure (**`allure.attach(..., attachment_type=allure.attachment_type.PNG)`**). Запуск: **`pytest --alluredir=allure-results`**, просмотр: **`allure serve allure-results`**.
3. Проверьте: при намеренном падении одного веб-теста в отчёте Allure должен появиться скриншот.

<!-- **Решение:** В conftest добавить хук:
```python
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed and "page" in item.funcargs:
        page = item.funcargs["page"]
        allure.attach(page.screenshot(), name="screenshot", attachment_type=allure.attachment_type.PNG)
``` -->

---

## Задание 4. Data-Driven (опционально)

1. Добавьте папку **`data`** и подготовьте JSON или CSV с наборами данных (например, пары логин/пароль для негативных проверок или параметры запросов). В тесте используйте **`@pytest.mark.parametrize`** или фикстуру, которая читает данные из файла и возвращает список кейсов. Убедитесь, что тестовые данные не содержат реальных секретов.

<!-- **Решение:** Создать **data/invalid_logins.json**: `[{"username": "wrong", "password": "wrong"}]`. В тесте: `with open("data/invalid_logins.json") as f: data = json.load(f)` и `@pytest.mark.parametrize("creds", data)`. -->

---

## Задание 5. Запуск с разным окружением и README

1. Проверьте запуск с разным **ENV**: в терминале задайте переменную и запустите тесты (например, **Windows:** `set ENV=staging && pytest -v`, **Linux/macOS:** `ENV=staging pytest -v`). Убедитесь, что тесты обращаются к правильному **base_url** из конфига.
2. Обновите **README.md** в корне **framework**: как установить зависимости (**`pip install -r requirements.txt`**), как запустить API-тесты (**`pytest tests/api/`**), веб-тесты (**`pytest tests/web/`**), как задать окружение (**ENV=...**), как сгенерировать и открыть отчёт Allure. Кратко опишите структуру папок (config, clients, pages, tests, selectors, utils).

<!-- **Решение:** В README указать: установка Python, venv, `pip install -r requirements.txt`, `playwright install`; команды `pytest tests/api/ -v`, `pytest tests/web/ -v`, `ENV=staging pytest -v`; `pytest --alluredir=allure-results`, `allure serve allure-results`; список папок и их назначение. -->

---

## Критерии выполнения

- Единый конфиг окружений; переменные читаются из .env и ENV.
- Логирование настроено; в тестах и ключевых модулях есть логи.
- Allure подключён; при падении E2E-теста скриншот прикрепляется к отчёту.
- README описывает установку, запуск тестов и генерацию Allure.
- Запуск с **ENV=staging** (или другим) использует соответствующий конфиг.
