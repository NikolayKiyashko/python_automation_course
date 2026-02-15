# Бонус: лучшие практики (Урок 2)

Лучшие практики по функциям, ООП, исключениям, работе с файлами и JSON.

---

## Функции

- Одна функция — одна ответственность; если функция делает больше одного логического шага, разбей на несколько.
- Используй type hints и docstring для публичных функций — это документация и подсказки в IDE.

```python
def build_request_body(user_id: int, include_metadata: bool = False) -> dict:
    """Собирает тело запроса для API. include_metadata добавляет поля created_at, updated_at."""
    body = {"user_id": user_id}
    if include_metadata:
        body["metadata"] = get_metadata(user_id)
    return body
```

- `*args`/`**kwargs` — когда число или имена аргументов заранее неизвестны; не злоупотребляй, иначе сигнатура становится неочевидной.

---

## Классы и ООП в автотестах

- Используй классы для API-клиентов и Page Object: инкапсуляция URL, заголовков и методов запросов в одном месте.
- Наследование: общая логика в базовом классе (BaseAPIClient, BasePage), специфика — в наследниках.

```python
class BaseAPIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def _request(self, method: str, path: str, **kwargs):
        url = f"{self.base_url}{path}"
        return self.session.request(method, url, **kwargs)

class UsersClient(BaseAPIClient):
    def get_user(self, user_id: int):
        return self._request("GET", f"/users/{user_id}")
```

---

## Исключения

- Лови конкретные исключения, не голый `except:`; так не скрываются неожиданные ошибки.

```python
# Плохо
try:
    r = requests.get(url)
except:
    pass

# Хорошо
try:
    r = requests.get(url)
    r.raise_for_status()
except requests.RequestException as e:
    log.error("Request failed: %s", e)
    raise
```

- Создавай свои исключения для доменной логики (например, `ValidationError`, `AuthError`), наследуя от `Exception`.

```python
class ApiValidationError(Exception):
    """Ответ API не прошёл валидацию схемы."""
    def __init__(self, message: str, errors: list):
        super().__init__(message)
        self.errors = errors
```

---

## Контекстные менеджеры и файлы

- Всегда открывай файлы через `with`, чтобы гарантировать закрытие даже при исключении.

```python
with open("config.json", encoding="utf-8") as f:
    data = json.load(f)
```

- Для работы с путями используй `pathlib.Path` — кроссплатформенно и удобно.

```python
from pathlib import Path
config_path = Path(__file__).parent / "config.json"
text = config_path.read_text(encoding="utf-8")
```

---

## JSON

- При записи JSON для людей используй `indent` и проверяй кодировку; для логов/отчётов можно `json.dumps(obj, ensure_ascii=False)`.

```python
with open("output.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
```

- При разборе ответов API проверяй наличие ключей или используй `.get()` с дефолтом, чтобы избежать KeyError.

```python
name = response.json().get("name") or "Unknown"
items = response.json().get("items", [])
```

---

## Декораторы и генераторы

- Декораторы в тестах: переиспользование логики (retry, логирование, замер времени) без дублирования в каждой функции.
- Генераторы экономят память при обработке больших объёмов данных (по одному элементу за раз).

```python
def retry(times=3):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    continue
            raise
        return wrapper
    return decorator
```
