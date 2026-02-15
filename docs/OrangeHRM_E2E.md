# Справочник: E2E-тесты на Orange HRM

Все E2E-уроки и проект в папке `framework` используют **реальный демо-сервис Orange HRM**. Ниже — единый источник URL, учётных данных и селекторов.

## URL

| Назначение | URL |
|------------|-----|
| Базовый (главная) | `https://opensource-demo.orangehrmlive.com` |
| Страница входа | `https://opensource-demo.orangehrmlive.com/web/index.php/auth/login` |
| Дашборд после входа | `https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index` |

В конфиге удобно задать `base_url = "https://opensource-demo.orangehrmlive.com"`, а путь к логину — `"/web/index.php/auth/login"` (итого: `base_url + "/web/index.php/auth/login"`).

## Учётные данные (со страницы авторизации)

Демо-доступ указан на самой странице входа Orange HRM:

- **Username:** `Admin`
- **Password:** `admin123`

Используйте эти креды во всех примерах логина и в тестах фреймворка.

## Селекторы (страница логина и дашборд)

Подобраны под реальную вёрстку Orange HRM.

### Страница логина

| Элемент         | Селектор                  |
|-----------------|---------------------------|
| Поле «Username» | `input[name='username']` |
| Поле «Password» | `input[name='password']` |
| Кнопка «Login» | `button[type='submit']` |
| Сообщение об ошибке (неверный логин/пароль) | `.oxd-alert-content-text` или `[role="alert"]` |

### Дашборд (после входа)

| Элемент                  | Селектор                                                |
|--------------------------|---------------------------------------------------------|
| Заголовок/бренд в шапке  | `.oxd-brand-banner` или `img[alt="client brand banner"]` |
| Меню слева               | `.oxd-sidepanel`                                          |
| Заголовок «Dashboard»    | `h6:has-text("Dashboard")` или `h6.oxd-text` с текстом Dashboard |

В тестах можно проверять переход по URL на дашборд: `.../web/index.php/dashboard/index`.

## Пример теста логина

```python
def test_login(page: Page):
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
    page.fill("input[name='username']", "Admin")
    page.fill("input[name='password']", "admin123")
    page.click("button[type='submit']")
    expect(page).to_have_url(re.compile(r".*dashboard/index"))
```

Все уроки (7–10, 12) и проект `framework` должны опираться на этот документ: одни и те же URL, креды и селекторы.
