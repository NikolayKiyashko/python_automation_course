# Бонус: лучшие практики (Урок 4)

Лучшие практики по HTTP, REST API и работе с requests в автотестах.

---

## Выбор HTTP-метода и идемпотентность

- GET — только для получения данных; не меняй состояние сервера через GET.
- POST — создание ресурса; PUT — полная замена; PATCH — частичное обновление; DELETE — удаление. В тестах проверяй, что используемый метод соответствует документации API.

```python
# Создание — POST, обновление — PUT/PATCH
response = session.post(f"{base_url}/users", json=payload)
assert response.status_code in (200, 201)
response = session.put(f"{base_url}/users/1", json=updated)
assert response.status_code == 200
```

---

## Обработка ответов

- Всегда проверяй статус-код перед разбором тела; используй `raise_for_status()` или явный assert, чтобы не маскировать ошибки.

```python
response = session.get(f"{base_url}/users/1")
response.raise_for_status()  # выбросит HTTPError при 4xx/5xx
data = response.json()
```

- Для тестов явные assert часто нагляднее: `assert response.status_code == 200`, затем проверка полей в `response.json()`.

---

## Таймауты и retry

- Не оставляй запросы без таймаута — зависший запрос может блокировать весь прогон.

```python
response = session.get(url, timeout=10)
# или (connect_timeout, read_timeout)
response = session.get(url, timeout=(5, 30))
```

- Retry только для неустойчивых операций (сетевые сбои); не ретраить 4xx (клиентская ошибка) — это не временная проблема.

```python
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

retries = Retry(total=3, backoff_factor=0.5, status_forcelist=[502, 503])
session.mount("https://", HTTPAdapter(max_retries=retries))
```

---

## API Client (Page Object для API)

- Выноси все запросы в клиенты по ресурсам: один класс на ресурс или группу эндпоинтов; тесты вызывают методы клиента, а не `requests.get/post` напрямую.

```python
class UsersAPIClient:
    def __init__(self, base_url: str, session: requests.Session):
        self.base_url = base_url.rstrip("/")
        self.session = session

    def get_user(self, user_id: int):
        return self.session.get(f"{self.base_url}/users/{user_id}", timeout=10)

    def create_user(self, payload: dict):
        return self.session.post(f"{self.base_url}/users", json=payload, timeout=10)
```

- Базовый класс с общим `_request(method, path, **kwargs)` уменьшает дублирование и упрощает добавление общих заголовков и логирования.

---

## Заголовки и конфигурация

- Задавай `Content-Type: application/json` при отправке JSON; для аутентификации — единообразный заголовок (например, `Authorization: Bearer <token>`) в сессии после логина.
- Base URL и общие заголовки храни в конфиге (переменные окружения, config-модуль), не хардкодь в тестах.

```python
session.headers.update({
    "Content-Type": "application/json",
    "Accept": "application/json",
})
# После получения токена:
session.headers["Authorization"] = f"Bearer {token}"
```

---

## Валидация ответа

- Проверяй не только статус, но и структуру и ключевые поля: наличие обязательных ключей, типы, граничные значения.

```python
data = response.json()
assert "id" in data
assert "name" in data
assert isinstance(data["id"], int)
assert len(data["name"]) > 0
```

- Для сложной схемы используй JSON Schema или Pydantic — один раз описал модель, валидация во всех тестах единообразна.
