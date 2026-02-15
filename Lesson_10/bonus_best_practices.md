# Бонус: лучшие практики (Урок 10)

Лучшие практики по конфигурации, данным, логированию и отчётности (Allure, Trace).

---

## Конфигурация: один источник правды

- Храни настройки окружений (base_url, api_url) в YAML/JSON или в .env; в коде только чтение конфига и подстановка в клиенты/страницы. Не дублируй URL и креды в тестах.

```python
# config/settings.py
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")
ENV = os.getenv("ENV", "dev")
BASE_URL = os.getenv("BASE_URL", "https://example.com")
```

- Секреты — только в переменных окружения или в защищённом хранилище; не коммить .env с реальными паролями, используй .env.example с заглушками.

---

## Разные окружения (dev, staging, prod)

- Переключай окружение одной переменной (ENV=staging); конфиг подставляет соответствующие URL и опции. В тестах не хардкодь окружение — бери из конфига.

```python
ENVIRONMENTS = {
    "dev": {"base_url": "https://dev.example.com", "timeout": 30},
    "staging": {"base_url": "https://staging.example.com", "timeout": 20},
}
config = ENVIRONMENTS[os.getenv("ENV", "dev")]
```

---

## Data-Driven Testing

- Параметризуй тесты через @pytest.mark.parametrize или внешние данные (JSON/YAML); один тест — много наборов входных данных и ожиданий. Данные храни в data/ или рядом с тестом в читаемом виде.

```python
import json
with open("data/login_cases.json") as f:
    cases = json.load(f)

@pytest.mark.parametrize("case", cases, ids=[c["id"] for c in cases])
def test_login(page, case):
    login(page, case["username"], case["password"])
    assert case["expected_message"] in page.content()
```

---

## Генерация данных (Faker) и очистка

- Используй Faker для уникальных имён, email, телефонов; так тесты не конфликтуют при параллельном запуске и не зависят от жёстко заданных строк.
- Если тест создаёт данные в системе (пользователь, заказ), по возможности удаляй или откатывай их в teardown (фикстура с yield), чтобы не засорять окружение.

```python
@pytest.fixture
def created_user(api_client):
    user = api_client.create_user({"name": fake.name(), "email": fake.email()})
    yield user
    api_client.delete_user(user["id"])
```

---

## Логирование

- Настрой один раз в conftest или в config: уровень, формат, вывод в файл/консоль. В тестах и клиентах используй `logging.getLogger(__name__)` и не печатай через print в продакшен-прогонах.
- Структурированные логи (JSON) удобны для парсинга в CI; для человека достаточно формата с уровнем, временем и сообщением.

```python
import logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
logger = logging.getLogger(__name__)
logger.info("Request: %s %s", method, url)
```

---

## Allure: степы и артефакты

- Крупные шаги теста оборачивай в @allure.step или allure.step(); при падении прикрепляй скриншот, тело ответа или лог — так проще воспроизвести проблему.

```python
with allure.step("Открыть страницу логина"):
    page.goto(login_url)
with allure.step("Ввести креды и отправить"):
    login_page.login("Admin", "admin123")
if request.node.rep_call.failed:
    allure.attach(page.screenshot(), name="screen", attachment_type=allure.attachment_type.PNG)
```

- Trace Playwright сохраняй при падении (trace="on-first-failure"); просмотр через `playwright show-trace trace.zip` даёт полную картину действий и сети.

---

## Отчёты в CI

- Генерируй Allure отчёт из артефактов (results); в CI сохраняй папку с результатами и артефакты (скриншоты, trace), затем вызывай `allure serve` или `allure generate` для отчёта. Документируй команды в README.
