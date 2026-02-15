# JSONPlaceholder — справочник API для курса

**Базовый URL:** `https://jsonplaceholder.typicode.com`

Используется в курсе как тестовый API для практики (доступен из РФ, без ключа).  
Данные на сервере **не сохраняются** — POST/PUT/PATCH/DELETE возвращают успешный ответ, но состояние не меняется.

---

## Ресурсы и объём данных

| Ресурс   | Путь      | Примерное кол-во |
|----------|-----------|-------------------|
| Posts    | /posts    | 100               |
| Comments | /comments | 500               |
| Albums   | /albums   | 100               |
| Photos   | /photos   | 5000              |
| Todos    | /todos    | 200               |
| Users    | /users    | 10                |

---

## Общие правила

- **Заголовок:** `Content-Type: application/json; charset=UTF-8` — для POST, PUT, PATCH.
- **Фильтрация:** через query-параметры, например `?userId=1`, `?postId=1`.
- **Вложенные маршруты:** один уровень вложенности (см. ниже).

---

## 1. Posts

| Метод | URL | Тело запроса | Описание |
|-------|-----|--------------|----------|
| GET | `/posts` | — | Список всех постов (100 шт.) |
| GET | `/posts?userId=1` | — | Посты пользователя с `userId=1` |
| GET | `/posts/1` | — | Один пост по `id` |
| POST | `/posts` | `{"title": "foo", "body": "bar", "userId": 1}` | «Создание» поста (фейк, вернёт 201 и объект) |
| PUT | `/posts/1` | `{"id": 1, "title": "foo", "body": "bar", "userId": 1}` | «Полное обновление» (фейк) |
| PATCH | `/posts/1` | `{"title": "foo"}` | «Частичное обновление» (фейк) |
| DELETE | `/posts/1` | — | «Удаление» (фейк, вернёт 200) |

**Поля объекта Post:** `id`, `title`, `body`, `userId`.

---

## 2. Comments

| Метод | URL | Тело запроса | Описание |
|-------|-----|--------------|----------|
| GET | `/comments` | — | Список всех комментариев |
| GET | `/comments?postId=1` | — | Комментарии к посту с `postId=1` |
| GET | `/comments/1` | — | Один комментарий по `id` |
| POST | `/comments` | `{"postId": 1, "name": "foo", "email": "a@b.com", "body": "text"}` | «Создание» комментария |
| PUT | `/comments/1` | Полный объект Comment | «Обновление» |
| PATCH | `/comments/1` | Часть полей | «Частичное обновление» |
| DELETE | `/comments/1` | — | «Удаление» |

**Поля объекта Comment:** `id`, `postId`, `name`, `email`, `body`.

---

## 3. Albums

| Метод | URL | Тело запроса | Описание |
|-------|-----|--------------|----------|
| GET | `/albums` | — | Список альбомов |
| GET | `/albums?userId=1` | — | Альбомы пользователя |
| GET | `/albums/1` | — | Один альбом по `id` |
| POST | `/albums` | `{"title": "foo", "userId": 1}` | «Создание» альбома |
| PUT | `/albums/1` | `{"id": 1, "title": "foo", "userId": 1}` | «Обновление» |
| PATCH | `/albums/1` | `{"title": "foo"}` | «Частичное обновление» |
| DELETE | `/albums/1` | — | «Удаление» |

**Поля объекта Album:** `id`, `title`, `userId`.

---

## 4. Photos

| Метод | URL | Тело запроса | Описание |
|-------|-----|--------------|----------|
| GET | `/photos` | — | Список фото |
| GET | `/photos?albumId=1` | — | Фото альбома |
| GET | `/photos/1` | — | Одно фото по `id` |
| POST | `/photos` | `{"title": "foo", "url": "https://...", "thumbnailUrl": "https://...", "albumId": 1}` | «Создание» |
| PUT | `/photos/1` | Полный объект Photo | «Обновление» |
| PATCH | `/photos/1` | Часть полей | «Частичное обновление» |
| DELETE | `/photos/1` | — | «Удаление» |

**Поля объекта Photo:** `id`, `title`, `url`, `thumbnailUrl`, `albumId`.

---

## 5. Todos

| Метод | URL | Тело запроса | Описание |
|-------|-----|--------------|----------|
| GET | `/todos` | — | Список задач |
| GET | `/todos?userId=1` | — | Задачи пользователя |
| GET | `/todos?completed=false` | — | Невыполненные |
| GET | `/todos/1` | — | Одна задача по `id` |
| POST | `/todos` | `{"title": "foo", "completed": false, "userId": 1}` | «Создание» |
| PUT | `/todos/1` | `{"id": 1, "title": "foo", "completed": true, "userId": 1}` | «Обновление» |
| PATCH | `/todos/1` | `{"completed": true}` | «Частичное обновление» |
| DELETE | `/todos/1` | — | «Удаление» |

**Поля объекта Todo:** `id`, `title`, `completed`, `userId`.

---

## 6. Users

| Метод | URL | Тело запроса | Описание |
|-------|-----|--------------|----------|
| GET | `/users` | — | Список пользователей (10 шт.) |
| GET | `/users/1` | — | Один пользователь по `id` |
| POST | `/users` | `{"name": "foo", "username": "bar", "email": "a@b.com", ...}` | «Создание» пользователя |
| PUT | `/users/1` | Полный объект User | «Обновление» |
| PATCH | `/users/1` | Часть полей | «Частичное обновление» |
| DELETE | `/users/1` | — | «Удаление» |

**Поля объекта User:** `id`, `name`, `username`, `email`, `address` (объект: `street`, `suite`, `city`, `zipcode`, `geo`), `phone`, `website`, `company` (объект: `name`, `catchPhrase`, `bs`).

---

## Вложенные маршруты (GET)

Эквивалент фильтра по связанному ресурсу:

| URL | Эквивалент |
|-----|------------|
| `GET /posts/1/comments` | `GET /comments?postId=1` |
| `GET /users/1/posts` | `GET /posts?userId=1` |
| `GET /users/1/todos` | `GET /todos?userId=1` |
| `GET /users/1/albums` | `GET /albums?userId=1` |
| `GET /albums/1/photos` | `GET /photos?albumId=1` |

---

## Примеры для тестов в курсе

- **Проверка списка:** `GET /users` → `assert isinstance(data, list)`, `assert len(data) == 10`, в первом элементе есть `id`, `name`, `email`.
- **Проверка одного объекта:** `GET /users/1` → `assert data["id"] == 1`, `assert "email" in data`.
- **Проверка создания:** `POST /posts` с телом `{"title": "Test", "body": "Body", "userId": 1}` → `assert response.status_code == 201`, в ответе есть `id`, `title`, `userId`.
- **Фильтрация:** `GET /posts?userId=1` → список постов с `userId: 1`.
- **Вложенный маршрут:** `GET /posts/1/comments` → список комментариев к посту с `id=1`.

Официальный гайд: https://jsonplaceholder.typicode.com/guide/
