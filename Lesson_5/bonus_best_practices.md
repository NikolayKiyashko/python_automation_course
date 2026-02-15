# Бонус: лучшие практики (Урок 5)

Лучшие практики по аутентификации, валидации схем, тестовым данным, мокам и отчётности (Allure).

---

## Аутентификация в тестах

- Получай токен/сессию один раз (фикстура с scope session или module) и переиспользуй; не логинься в каждом тесте, если API это позволяет.
- Храни учётные данные в переменных окружения или конфиге, не в коде.

```python
@pytest.fixture(scope="session")
def auth_token():
    r = requests.post(
        f"{BASE_URL}/auth/login",
        json={"username": os.getenv("API_USER"), "password": os.getenv("API_PASS")},
        timeout=10
    )
    r.raise_for_status()
    return r.json()["token"]

@pytest.fixture
def api_client(auth_token):
    client = APIClient(BASE_URL)
    client.session.headers["Authorization"] = f"Bearer {auth_token}"
    return client
```

---

## Валидация схем (JSON Schema / Pydantic)

- Описывай ожидаемую структуру ответа один раз; в тестах вызывай валидатор — так падение сразу указывает на изменение контракта.

```python
from pydantic import BaseModel

class UserResponse(BaseModel):
    id: int
    name: str
    email: str

def test_get_user_returns_valid_schema(api_client):
    r = api_client.get_user(1)
    assert r.status_code == 200
    data = r.json()
    UserResponse(**data)  # выбросит ValidationError при несоответствии
```

- Для опциональных полей используй `Optional[...]` или значения по умолчанию в модели.

---

## Тестовые данные и фабрики

- Генерируй данные через фабрики (функции или классы, возвращающие словарь/объект с полями); так проще менять форматы и переиспользовать в разных тестах.
- Для уникальности используй Faker или уникальные суффиксы (timestamp, uuid), чтобы тесты не конфликтовали при параллельном запуске.

```python
import uuid
def user_payload(name=None, email=None):
    suffix = uuid.uuid4().hex[:8]
    return {
        "name": name or f"User_{suffix}",
        "email": email or f"user_{suffix}@example.com",
    }
```

---

## Мокирование внешних сервисов

- Мокай только внешние зависимости (платёжный шлюз, почта, сторонний API); не мокай свой тестируемый код без веской причины.
- Используй `responses` или `requests-mock` для HTTP; задавай точный URL и метод, чтобы не перехватывать лишнее.

```python
import responses

@responses.activate
def test_create_user_calls_external_service():
    responses.add(responses.POST, "https://external.com/notify", json={"ok": True})
    api_client.create_user({"name": "Test"})
    assert len(responses.calls) == 1
    assert responses.calls[0].request.url == "https://external.com/notify"
```

---

## Негативные сценарии

- Явно тестируй 400, 401, 404, 422: неверное тело, отсутствие токена, несуществующий id, ошибки валидации.
- Проверяй не только статус, но и тело ошибки (код, сообщение), если API это возвращает.

```python
def test_create_user_with_invalid_email_returns_422(api_client):
    r = api_client.create_user({"name": "Test", "email": "not-an-email"})
    assert r.status_code == 422
    body = r.json()
    assert "email" in body.get("errors", {}) or "detail" in body
```

---

## Allure: шаги и артефакты

- Разбивай тест на логические шаги через `@allure.step` или `allure.step()` — в отчёте будет видно, на каком шаге упало.
- При падении прикрепляй ответ: `allure.attach(body, name="response", attachment_type=allure.attachment_type.JSON)`.

```python
import allure

@allure.step("Получить пользователя {user_id}")
def get_user(api_client, user_id):
    return api_client.get(f"/users/{user_id}")

def test_user_flow(api_client):
    with allure.step("Создать пользователя"):
        r = api_client.post("/users", json={"name": "Test"})
        allure.attach(r.text, name="create_response", attachment_type=allure.attachment_type.JSON)
    assert r.status_code == 201
```

- Используй `@allure.title`, `@allure.severity`, `@allure.description` для навигации в отчёте и приоритизации.
