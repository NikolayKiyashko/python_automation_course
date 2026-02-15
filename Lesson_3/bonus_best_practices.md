# Бонус: лучшие практики (Урок 3)

Лучшие практики по pytest, фикстурам, структуре тестов и отчётам.

---

## Структура тестов

- Один тест проверяет один сценарий; несколько assert в одном тесте допустимы, если они относятся к одному и тому же поведению.
- Имена тестов должны читаться как спецификация: `test_get_user_returns_200_when_user_exists`, а не `test_user_1`.

```python
def test_get_user_returns_200_and_correct_structure_when_user_exists(api_client):
    response = api_client.get("/users/1")
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "name" in data
    assert data["id"] == 1
```

- Следуй AAA: Arrange (подготовка данных и окружения), Act (действие), Assert (проверки). Пустая строка между блоками улучшает читаемость.

---

## Фикстуры

- Общая подготовка (клиент API, браузер, конфиг) — в `conftest.py`; фикстуры с scope `session` или `module` для тяжёлых ресурсов, `function` по умолчанию для изоляции.
- Не смешивай в одной фикстуре создание ресурса и бизнес-логику; фикстура должна делать одну вещь (дать клиент, дать пользователя, дать страницу).

```python
# conftest.py
@pytest.fixture(scope="session")
def base_url():
    return os.getenv("API_URL", "https://jsonplaceholder.typicode.com")

@pytest.fixture
def api_client(base_url):
    client = APIClient(base_url)
    yield client
    # teardown при необходимости

@pytest.fixture
def created_user(api_client):
    """Отдельная фикстура для тестов, которым нужен уже созданный пользователь."""
    return api_client.create_user({"name": "Test", "email": "test@example.com"})
```

- Зависимость фикстур от фикстур — норма; pytest сам выстроит порядок вызова.

---

## Параметризация

- Используй `@pytest.mark.parametrize` для проверки одних и тех же утверждений на разных входных данных (граничные значения, негативные кейсы).

```python
@pytest.mark.parametrize("user_id,expected_status", [
    (1, 200),
    (999, 200),   # JSONPlaceholder отдаёт 200 и фейковые данные
    (0, 404),
    (-1, 404),
])
def test_get_user_status(api_client, user_id, expected_status):
    response = api_client.get(f"/users/{user_id}")
    assert response.status_code == expected_status
```

- Имена параметров в parametrize делают вывод pytest понятнее: `ids` или осмысленные кортежи.

---

## Маркеры и конфигурация

- Выноси общие маркеры и настройки в `pytest.ini` или `pyproject.toml`; не размазывай опции по десяткам файлов.

```ini
# pytest.ini
[pytest]
markers =
    smoke: быстрые критические тесты
    api: тесты REST API
    slow: долгие тесты
addopts = -v --tb=short
```

- Пропуск и ожидание исключений: `@pytest.mark.skip`, `@pytest.mark.xfail`, `pytest.raises(ValueError)` — так явно фиксируешь ожидаемое поведение.

```python
def test_invalid_input_raises():
    with pytest.raises(ValueError, match="invalid"):
        parse("-1")
```

---

## conftest.py и плагины

- В корне тестов клади только то, что нужно всем тестам (клиент, base_url, общие фикстуры); в подпапках — свой conftest для фикстур, специфичных для api/ или web/.
- Логирование в тестах: настрой `logging` в conftest или через `caplog`; не печатай через `print` в продакшен-тестах — используй `logger` или прикрепляй логи в Allure.

---

## Отчёты и CI

- Для локальной отладки: `pytest -v --tb=long`; для CI: `--tb=short`, при падениях сохраняй артефакты (логи, скриншоты, trace).
- pytest-html/Allure настраивай один раз в проекте и используй единообразно (например, Allure для шагов и скриншотов при падении).
