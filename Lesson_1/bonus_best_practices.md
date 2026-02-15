# Бонус: лучшие практики (Урок 1)

Краткая шпаргалка по лучшим практикам по темам урока: Python, типы данных, поток управления.

---

## Виртуальное окружение

- Всегда создавай venv в корне проекта и не коммить папку `venv/` в git.
- Фиксируй зависимости: после установки пакетов выполняй `pip freeze > requirements.txt` и коммить `requirements.txt`.

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate
pip install pytest requests
pip freeze > requirements.txt
```

---

## PEP 8 и читаемость

- Имена переменных и функций: `snake_case`. Классы: `PascalCase`. Константы: `UPPER_SNAKE`.
- Ограничивай длину строки 88–100 символов (Black по умолчанию 88).
- Пустые строки: две между функциями верхнего уровня и между методами класса; одна между логическими блоками внутри функции.

```python
MAX_RETRIES = 3

def get_user_name(user_id):
    return fetch_user(user_id).get("name")

class ApiClient:
    def request(self, path):
        pass
```

---

## Работа с коллекциями

- Списки для упорядоченных данных, словари для пар ключ–значение, множества для уникальности без порядка.
- Не меняй список во время итерации; итерируй по копии или по индексам в обратном порядке при удалении.

```python
# Плохо: изменение во время итерации
# for x in items: items.remove(x)

# Хорошо: копия или list comprehension
items = [x for x in items if x != target]
# или
for x in items[:]:
    process(x)
```

- Для частых поисков по ключу используй словарь, не перебор списка.

---

## List comprehensions vs циклы

- Comprehensions уместны для простых преобразований и фильтрации; для сложной логики или нескольких действий — обычный цикл читается лучше.

```python
# Простое преобразование — comprehension
squares = [x ** 2 for x in range(10) if x % 2 == 0]

# Сложная логика — цикл
results = []
for item in data:
    parsed = parse(item)
    if parsed and validate(parsed):
        results.append(transform(parsed))
```

---

## Условные операторы

- Избегай глубокой вложенности: выноси проверки в ранний return или отдельные функции.

```python
# Плохо: пирамида if
def process(user):
    if user:
        if user.is_active:
            if user.has_permission:
                return do_work(user)

# Лучше: guard clauses
def process(user):
    if not user:
        return None
    if not user.is_active:
        return None
    if not user.has_permission:
        return None
    return do_work(user)
```

---

## Срезы и копирование

- Срез списка создаёт копию: `items[:]` или `items[1:4]`. Для явной копии списка: `list(items)` или `items.copy()`.
- Словарь: копия через `dict.copy()` или `dict(d)` (поверхностная); для вложенных структур — `copy.deepcopy()` при необходимости.
