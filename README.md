# SMS-Спаситель

Пет-проект, который объединяет цифровую платформу для доноров крови: REST API для регистрации доноров и пользователей, веб-интерфейс с информационными страницами и форму обратной связи, а также сервис отправки благодарственных SMS и вспомогательные утилиты для штрих‑кодов. Приложение написано на Flask, хранит данные в SQLite и готово к запуску «из коробки».

## Возможности
- регистрация/обновление доноров по уникальному коду с хранением телефона (`/donors`);
- вызов SMS-уведомления (моментально или по расписанию) через провайдера p1sms.ru;
- CRUD для пользовательских анкет (`/users`);
- многостраничный сайт (`/`, `/doctors`, `/recovery`, `/contacts`) с формой обращения, сохраняющейся в БД;
- централизованное логирование запросов/ответов и ошибок;
- CLI-утилиты для генерации и эмуляции сканирования штрих-кодов.

## Архитектура
- `app.py` — точка входа, инициализация Flask-приложения, БД и middleware для логов.
- `api/` — REST и веб-модули: `routes.py` (доноры, уведомления), `users.py`, `web_routes.py`, DI в `dependencies.py`.
- `data/` — SQLAlchemy модели (`Donor`, `User`, `SupportRequest`) и helper `db_session`.
- `services/messaging.py` + `SMS.py` — обёртка над внешним SMS-транспортом.
- `templates/` и `static/` — фронтенд без JS-фреймворков.
- `scanner/` — генерация Code128 и консольный сканер для отладки.

## Технологии
- Python 3.12+, Flask 3.1, SQLAlchemy 2.0, Pydantic 2.
- SQLite (локально), requests + dotenv для интеграции с p1sms.ru.
- Доп. зависимости для утилит штрих-кодов (`python-barcode`, `opencv-python`, `pyzbar`).

## Структура проекта
```
api/                # Flask blueprints (REST + веб)
data/               # SQLAlchemy модели и сессии
services/           # SMSMessageService
templates/, static/ # Пользовательский интерфейс
scanner/            # Утилиты штрих-кодов
logging_config.py   # Общая настройка логов
requirements.txt    # Список зависимостей
```

## Быстрый старт
1. **Зависимости ОС**: Python ≥ 3.12, virtualenv, SQLite (поставляется вместе с Python).
2. **Клонирование**
   ```bash
   git clone <repo-url>
   cd workspace
   ```
3. **Виртуальная среда (опционально)**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
4. **Установка зависимостей**
   ```bash
   pip install -r requirements.txt
   ```
5. **Секреты и конфигурация**
   - Создайте файл `config.env` в корне проекта:
     ```bash
     SMS_API_KEY=ваш_api_ключ_из_p1sms
     ```
   - Файл читается модулем `SMS.py` через `python-dotenv`.
6. **Инициализация БД** (создаст `donors.sqlite`)
   ```bash
   python - <<'PY'
   from data import db_session
   db_session.global_init("donors.sqlite")
   PY
   ```
   или просто запустите приложение — таблицы создадутся автоматически.
7. **Запуск сервиса**
   ```bash
   python app.py
   # или
   flask --app app run --debug
   ```
   Приложение будет доступно на `http://127.0.0.1:5000`.

## API
| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| POST  | `/donors/` | Создать или обновить донора (`donor_code`, `phone_number`). |
| GET   | `/donors/<donor_code>` | Получить данные донора. |
| POST  | `/donors/<donor_code>/notify` | Отправить или запланировать SMS (кастомное сообщение + `scheduled_at`). |
| POST  | `/users/` | Зарегистрировать пользователя (ФИО, пол, дата рождения, телефон). |
| GET   | `/users/<id>` | Получить пользователя по ID. |
| GET   | `/users/` | Список пользователей. |
| DELETE| `/users/<id>` | Удалить пользователя. |

Примеры запросов:
```bash
curl -X POST http://127.0.0.1:5000/donors/ \
     -H "Content-Type: application/json" \
     -d '{"donor_code":"ABC123","phone_number":"+79990000000"}'

curl -X POST http://127.0.0.1:5000/donors/ABC123/notify \
     -H "Content-Type: application/json" \
     -d '{"message":"Спасибо, ваша кровь спасла пациента!"}'
```

## Веб-интерфейс
- `/` — лендинг «SMS-Спаситель».
- `/doctors` — материалы для врачей.
- `/recovery` — памятка по восстановлению после донации.
- `/contacts` — страница обратной связи с сохранением сообщений в таблицу `support_requests`.

Шаблоны находятся в `templates/`, стили — в `static/css/style.css`. Изображения и пользовательские ассеты можно хранить в `static/`.

## Отправка SMS
- Конфигурация в `SMS.py` использует sender `VIRTA` и канал `char`.
- Для отложенной отправки передавайте `scheduled_at` в ISO-формате (UTC); значение конвертируется в UNIX timestamp.
- Ответ внешнего API полностью проксируется клиенту (`transport_response` в `NotificationResponse`).

## Штрих-коды
- `scanner/scanner/src/barcode_generator.py` — генерация Code128:
  ```bash
  python scanner/scanner/src/barcode_generator.py
  ```
- `scanner/scanner/src/barcode_scanner.py` — эмуляция чтения штрих-кода с клавиатуры; может служить заглушкой для интеграции с реальным сканером.

## Логирование
- Базовая настройка описана в `logging_config.py`: логи попадают в `logs/app.log` и `logs/errors.log` с ротацией.
- Middleware `LoggingMiddleware` в `app.py` пишет время обработки каждого запроса; ошибки фиксируются в `teardown_request`.

## Дальнейшие шаги
- добавить тесты (юнит/интеграционные) и CI;
- вынести конфиг в `.env`/`settings.py`, добавить типизацию для настроек;
- реализовать реального обработчика штрих-кодов (камеры, USB сканеры) и связать с API;
- подключить систему миграций (Alembic) для безопасного обновления схемы.

Если заметили проблему или хотите предложить улучшения — создавайте issue/PR 💬
