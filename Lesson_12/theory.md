# Урок 12: Завершение фреймворка - Web тесты и документация

## Реализация Web тестов с Playwright

*Веб-тесты в финальном фреймворке строятся на Page Object и конфиге; сценарии (логин, ошибки логина) короткие и читаемые.*

### Структура веб-тестов
```python
# tests/web/test_login.py
import pytest  # fixture
import allure  # title, step — аннотации для Allure-отчёта
from pages.login_page import LoginPage  # page-объект страницы логина
from pages.dashboard_page import DashboardPage  # page-объект дашборда
from config.settings import CONFIG  # base_url и настройки окружения

@allure.title("Тесты логина")     # заголовок набора в отчёте Allure
class TestLogin:
    @allure.step("Успешный логин")
    def test_successful_login(self, page):
        login_page = LoginPage(page)
        dashboard_page = DashboardPage(page)
        
        # Orange HRM: путь логина и креды — docs/OrangeHRM_E2E.md
        login_page.goto(f"{CONFIG.base_url}/web/index.php/auth/login")
        login_page.login("Admin", "admin123")
        
        assert dashboard_page.is_loaded()   # проверка, что открылась дашборд-страница
        assert "dashboard" in page.url
    
    @allure.step("Логин с неверными данными")
    def test_login_with_invalid_credentials(self, page):
        login_page = LoginPage(page)
        
        login_page.goto(f"{CONFIG.base_url}/web/index.php/auth/login")
        login_page.fill_username("wronguser")
        login_page.fill_password("wrongpass")
        login_page.click_submit()
        
        # Orange HRM: сообщение об ошибке — селектор .oxd-alert-content-text (см. docs/OrangeHRM_E2E.md)
        error_message = login_page.get_error_message()
        assert "invalid" in error_message.lower()
```

## Интеграция API и Web тестов

*Совместное использование API и UI в тестах (создание через API, проверка через UI или наоборот) ускоряет сценарии и проверяет связку бэкенд–фронт.*

### Комбинированные тесты
```python
# tests/integration/test_user_registration_flow.py
import pytest
import allure  # title, step
from clients.api_client import UsersAPIClient  # create_user, delete_user
from pages.login_page import LoginPage  # goto, login
from pages.dashboard_page import DashboardPage  # is_loaded
from config.settings import CONFIG  # base_url  # base_url

@allure.title("Полный flow регистрации и логина")
class TestRegistrationFlow:
    @allure.step("Регистрация через API и логин через UI")
    def test_register_via_api_login_via_ui(self, authenticated_api_client, page):
        user_data = {
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123"
        }
        created_user = authenticated_api_client.create_user(user_data)  # создаём через API
        user_id = created_user["id"]
        
        login_page = LoginPage(page)
        # Для Orange HRM используйте логин страницы: Admin / admin123 (docs/OrangeHRM_E2E.md)
        login_page.goto(f"{CONFIG.base_url}/web/index.php/auth/login")
        login_page.login(user_data.get("username", "Admin"), user_data.get("password", "admin123"))
        
        dashboard_page = DashboardPage(page)
        assert dashboard_page.is_loaded()
        
        authenticated_api_client.delete_user(user_id)  # очистка: удаляем пользователя через API
```

### Общие фикстуры
```python
# tests/conftest.py
import pytest  # fixture
from clients.api_client import UsersAPIClient  # для create_user, delete_user
from pages.login_page import LoginPage
from config.settings import CONFIG  # base_url

@pytest.fixture
def logged_in_user(authenticated_api_client, page):
    """Создает пользователя через API и логинится через UI"""
    # Для E2E Orange HRM используйте креды дашборда (docs/OrangeHRM_E2E.md)
    user_data = {"username": "Admin", "password": "admin123"}
    
    created_user = authenticated_api_client.create_user({"name": "Test", "email": "test@example.com"})  # опционально, если API свой
    user_id = created_user.get("id")
    
    login_page = LoginPage(page)
    login_page.goto(f"{CONFIG.base_url}/web/index.php/auth/login")
    login_page.login(user_data["username"], user_data["password"])
    
    yield {                         # тест получает этот dict; после теста выполнится код ниже
        "user_id": user_id,
        "user_data": user_data,
        "api_client": authenticated_api_client
    }
    
    authenticated_api_client.delete_user(user_id)  # teardown: удаляем пользователя

def test_with_logged_in_user(logged_in_user, page):  # logged_in_user — уже залогиненный пользователь
    page.goto(f"{CONFIG.base_url}/web/index.php/dashboard/index")  # Orange HRM дашборд
```

## Организация селекторов в финальном проекте

*В финальном проекте селекторы выносят в классы/модули по страницам; так при изменении вёрстки правки вносятся в одном месте.*

### Централизованные селекторы
```python
# selectors/pages.py — импорт: from selectors.pages import LoginPageSelectors
class LoginPageSelectors:
    USERNAME_INPUT = "input[name='username']"
    PASSWORD_INPUT = "input[name='password']"
    SUBMIT_BUTTON = "button[type='submit']"
    # Orange HRM: сообщение «Invalid credentials» — docs/OrangeHRM_E2E.md
    ERROR_MESSAGE = ".oxd-alert-content-text"
    FORGOT_PASSWORD_LINK = "a.oxd-link"

class DashboardPageSelectors:
    # Orange HRM: боковое меню и заголовок дашборда
    TITLE = "h6.oxd-text"  # или h6 с текстом Dashboard
    SIDEPANEL = ".oxd-sidepanel"
    USER_MENU = ".oxd-userdropdown"
    LOGOUT_BUTTON = "a[href*='auth/logout']"
    NAVIGATION = ".oxd-sidepanel"

# Использование в Page классах
from selectors.pages import LoginPageSelectors  # константы селекторов (USERNAME_INPUT и т.д.)

class LoginPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.selectors = LoginPageSelectors
    
    def fill_username(self, username: str):
        self.page.fill(self.selectors.USERNAME_INPUT, username)
```

## Документация проекта

*Документация (README, docstrings) нужна, чтобы новый человек или вы через полгода могли установить зависимости, запустить тесты и понять структуру фреймворка.*

### README.md
```markdown
# Automation Framework

Фреймворк для автоматизации тестирования API и веб-приложений.

## Установка

1. Клонировать репозиторий
2. Создать виртуальное окружение:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Mac
   venv\Scripts\activate  # Windows
   ```
3. Установить зависимости:
   ```bash
   pip install -r requirements.txt
   playwright install
   ```

## Конфигурация

Создать файл `.env`:
```
ENV=dev
BASE_URL=https://opensource-demo.orangehrmlive.com
API_URL=https://jsonplaceholder.typicode.com
```

## Запуск тестов

### Все тесты
```bash
pytest
```

### API тесты
```bash
pytest tests/api/
```

### Web тесты
```bash
pytest tests/web/
```

### С отчетом Allure
```bash
pytest --alluredir=allure-results
allure serve allure-results
```

## Структура проекта

- `config/` - конфигурационные файлы
- `clients/` - API клиенты
- `pages/` - Page Object Model классы
- `selectors/` - селекторы элементов
- `utils/` - утилиты
- `tests/` - тесты
- `data/` - тестовые данные

## Примеры использования

### API тест
```python
def test_get_users(api_client):
    users = api_client.get_users()
    assert len(users) > 0
```

### Web тест (Orange HRM — креды в docs/OrangeHRM_E2E.md)
```python
def test_login(page):
    login_page = LoginPage(page)
    login_page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    login_page.login("Admin", "admin123")
```
```

### Документация кода
```python
# clients/api_client.py
class UsersAPIClient(BaseAPIClient):
    """
    Клиент для работы с API пользователей.
    
    Пример использования:
        client = UsersAPIClient("https://jsonplaceholder.typicode.com", token="abc123")
        users = client.get_users()
    """
    
    def get_users(self, params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Получает список пользователей.
        
        Args:
            params: Параметры запроса (page, limit и т.д.)
        
        Returns:
            Словарь с данными пользователей
        
        Raises:
            requests.HTTPError: При ошибке HTTP запроса
        """
        response = self.get("/api/users", params=params)
        response.raise_for_status()
        return response.json()
```

## Финальный code review

*Финальный ревью проверяет, что фреймворк готов к передаче или использованию в команде: тесты зелёные, код оформлен, конфиг и селекторы вынесены.*

### Чеклист качества кода
- [ ] Все тесты проходят
- [ ] Код следует PEP 8
- [ ] Используются type hints
- [ ] Есть docstrings для классов и методов
- [ ] Нет дублирования кода
- [ ] Правильная обработка ошибок
- [ ] Логирование на всех уровнях
- [ ] Allure отчеты настроены
- [ ] Конфигурация вынесена в отдельные файлы
- [ ] Селекторы централизованы

### Примеры улучшений

#### Добавление type hints
```python
# До
def get_user(self, user_id):
    return self.get(f"/api/users/{user_id}").json()

# После
def get_user(self, user_id: int) -> Dict[str, Any]:
    response = self.get(f"/api/users/{user_id}")
    response.raise_for_status()
    return response.json()
```

#### Улучшение обработки ошибок
```python
# До
def get_user(self, user_id):
    return self.get(f"/api/users/{user_id}").json()

# После
def get_user(self, user_id: int) -> Dict[str, Any]:
    try:
        response = self.get(f"/api/users/{user_id}")
        response.raise_for_status()
        return response.json()
    except requests.HTTPError as e:
        logger.error(f"Ошибка при получении пользователя {user_id}: {e}")
        raise
```

## Презентация проектов

*Презентация фреймворка показывает объём автотестов, архитектуру и ключевые решения; полезна для защиты курса или онбординга команды.*

### Структура презентации
1. **Обзор проекта** - что тестируется
2. **Архитектура** - структура фреймворка
3. **Ключевые особенности** - что выделяет проект
4. **Примеры тестов** - демонстрация работы
5. **Метрики** - покрытие, результаты
6. **Выводы** - что было достигнуто

### Пример презентации
```markdown
# Автоматизация тестирования Example App

## Обзор
- API тесты: 50+ тестов
- Web тесты: 30+ тестов
- Покрытие: 80% критичных сценариев

## Архитектура
- Page Object Model для веб-тестов
- API Client классы для API тестов
- Централизованная конфигурация
- Allure отчетность

## Ключевые особенности
- Параллельный запуск тестов
- Интеграция API и Web тестов
- Автоматическая генерация тестовых данных
- Поддержка нескольких окружений

## Примеры
[Демонстрация запуска тестов и отчетов]
```

## Разбор типичных проблем и их решений

*Типичные проблемы (flaky, медленные тесты, хардкод) и их решения помогают поддерживать фреймворк и не наступать на одни и те же грабли.*

### Проблема: Flaky тесты
**Решение:**
```python
# Добавление явных ожиданий
def test_flaky(page):
    page.goto("https://opensource-demo.orangehrmlive.com")
    # Явное ожидание вместо неявного
    page.wait_for_selector(".element", state="visible")
    page.click(".element")
```

### Проблема: Медленные тесты
**Решение:**
```python
# Использование параллельного запуска
pytest -n auto

# Оптимизация ожиданий
page.wait_for_load_state("networkidle")  # Вместо sleep
```

### Проблема: Дублирование кода
**Решение:**
```python
# Вынесение в базовые классы
class BasePage:
    def click_with_wait(self, selector: str):
        self.page.wait_for_selector(selector)
        self.page.click(selector)
```

### Проблема: Хардкод значений
**Решение:**
```python
# Использование конфигурации (Orange HRM — путь логина см. docs/OrangeHRM_E2E.md)
from config.settings import CONFIG  # base_url и настройки окружения

page.goto(f"{CONFIG.base_url}/web/index.php/auth/login")
```

### Проблема: Нестабильные селекторы
**Решение:**
```python
# Использование data-testid
page.get_by_test_id("submit-button")

# Использование ролей
page.get_by_role("button", name="Submit")
```

## Практические примеры

*Примеры показывают полный интеграционный сценарий (API + UI) и обработку ошибок со скриншотами — так выглядят сложные сценарии в готовом фреймворке.*

### Полный пример интеграционного теста
```python
# tests/integration/test_complete_user_journey.py
import pytest
import allure  # title, step
from clients.api_client import UsersAPIClient  # create_user, get_user, delete_user
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.profile_page import ProfilePage  # страница профиля (update_name и т.д.)
from config.settings import CONFIG  # base_url
from data.test_data import TestDataFactory  # create_user_data() — тестовые данные

@allure.title("Полный путь пользователя")
class TestUserJourney:
    @allure.step("Регистрация -> Логин -> Обновление профиля")
    def test_complete_user_journey(
        self, 
        authenticated_api_client: UsersAPIClient,
        page
    ):
        # 1. Создание пользователя через API
        user_data = TestDataFactory.create_user_data()
        created_user = authenticated_api_client.create_user(user_data)
        user_id = created_user["id"]
        
        try:
            # 2. Логин через UI
            login_page = LoginPage(page)
            login_page.goto(f"{CONFIG.base_url}/web/index.php/auth/login")
            login_page.login(user_data.get("username", "Admin"), user_data.get("password", "admin123"))
            
            # 3. Проверка dashboard
            dashboard_page = DashboardPage(page)
            assert dashboard_page.is_loaded()
            
            # 4. Обновление профиля через UI
            profile_page = ProfilePage(page)
            profile_page.goto(f"{CONFIG.base_url}/profile")
            new_name = "Updated Name"
            profile_page.update_name(new_name)
            
            # 5. Проверка через API
            updated_user = authenticated_api_client.get_user(user_id)
            assert updated_user["name"] == new_name
            
        finally:
            # Очистка
            authenticated_api_client.delete_user(user_id)
```

### Пример с обработкой ошибок
```python
import pytest
import allure  # title
import logging  # getLogger — логирование ошибок в тесте
from pages.login_page import LoginPage  # page-объект страницы логина

logger = logging.getLogger(__name__)

@allure.title("Тест с полной обработкой ошибок")
def test_with_error_handling(page):
    login_page = LoginPage(page)
    
    try:
        login_page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
        login_page.login("Admin", "admin123")
        
        # Проверка успешного входа
        assert "dashboard" in page.url
        
    except Exception as e:
        logger.error(f"Ошибка в тесте: {e}")
        # Скриншот при ошибке
        screenshot = page.screenshot()
        allure.attach(
            screenshot,
            name="Error Screenshot",
            attachment_type=allure.attachment_type.PNG
        )
        raise
```

## Заключение

*Итог курса: собран фреймворк с API и веб-тестами, конфигом, отчётностью и документацией; дальше — расширять покрытие и встраивать в процесс разработки.*

### Ключевые достижения
- Создан полноценный фреймворк для автоматизации
- Реализованы API и Web тесты
- Настроена отчетность через Allure
- Организована структура проекта
- Документирован код и процессы

### Следующие шаги
- Расширение покрытия тестами
- Добавление новых тестовых сценариев
- Интеграция в CI/CD
- Оптимизация производительности
- Регулярный code review и рефакторинг

---

## Распространённые ошибки и на что обратить внимание

- **Путь к логину в конфиге:** везде, где используется «логин», должен быть полный путь для Orange HRM: `base_url + "/web/index.php/auth/login"`. Использование просто `base_url + "/login"` приведёт к 404. Держите путь в одном месте (конфиг или константа) и переиспользуйте — см. **docs/OrangeHRM_E2E.md**.
- **Селектор сообщения об ошибке:** для проверки «Invalid credentials» на странице логина Orange HRM используйте селектор из справочника (например, `.oxd-alert-content-text`). Универсальный класс вроде `.error-message` на этом сайте может не подойти.
- **Интеграционные тесты API + UI:** если тест создаёт пользователя через API и логинится через UI, учтите: на демо Orange HRM пользователей через API не создают — используйте готовые креды (Admin / admin123). Примеры с create_user через API ориентированы на связку «ваш бэкенд + ваш фронт».
- **README и запуск:** в README укажите точные команды (активация venv, `pytest tests/api/`, `pytest tests/web/`, `pytest --alluredir=allure-results`, `allure serve`). Неполная инструкция приведёт к тому, что новый человек или вы через время не сможете воспроизвести запуск.
- **Скриншоты при падении:** убедитесь, что в conftest при падении теста делается скриншот и он прикрепляется к Allure. Без этого в отчёте будет только сообщение об ошибке, без визуального контекста.
- **Финальная проверка:** перед сдачей/передачей фреймворка прогоните все тесты с нуля (чистое окружение, `pip install -r requirements.txt`, `playwright install`), откройте Allure-отчёт и проверьте, что селекторы и креды соответствуют **docs/OrangeHRM_E2E.md** и тесты стабильно проходят.
