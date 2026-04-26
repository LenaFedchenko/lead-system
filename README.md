# Lead Processing System

## Опис
Проєкт реалізує бекенд для прийому та обробки лідів у вигляді двох незалежних FastAPI-мікросервісів в одному репозиторії:

- `landings` — приймає ліди з лендингів через API
- `core` — обробляє ліди у фоні та віддає аналітику

Сервіси не спілкуються між собою напряму. Передача лідів між ними відбувається тільки через Redis.

## Стек
- Python 3.11+
- FastAPI
- PostgreSQL
- SQLAlchemy 2 + asyncpg
- Alembic
- Redis
- JWT
- Docker Compose

## Архітектура
- `landings` приймає `POST /lead`
- `landings` перевіряє Bearer JWT
- `landings` кладе лід у Redis-чергу
- `worker` у `core` читає Redis-чергу
- `worker` виконує дедуплікацію і записує лід у PostgreSQL
- `core` віддає аналітику через `GET /leads`

## Структура проєкту
- `landings/` — API для прийому лідів
- `core/` — API аналітики та фоновий воркер
- `shared/` — спільні конфігурації, моделі, auth, Redis, схеми
- `alembic/` — конфігурація та міграції БД

## Таблиці БД
Реалізовано 3 обов'язкові таблиці:

- `affiliates(id, name)`
- `offers(id, name)`
- `leads(id, name, phone, country, offer_id, affiliate_id, created_at)`

## Авторизація
Для запитів використовується Bearer JWT.

JWT створюється на основі payload:

```json
{"id": 1}
```

Де `id` — це `affiliates.id`.

На кожному запиті:
- токен декодується
- з токена дістається `id`
- перевіряється, що такий affiliate існує в таблиці `affiliates`
- якщо affiliate не існує, запит відхиляється

Для `POST /lead` додатково перевіряється, що `affiliate_id` у body збігається з `id` із токена.

## Дедуплікація
У воркері реалізована дедуплікація: якщо лід з такими самими `name + phone + offer_id + affiliate_id` уже був оброблений протягом останніх 10 хвилин, він не записується повторно в БД.

## Змінні середовища
Проєкт використовує `.env` з такими змінними:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=leads_db
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

REDIS_HOST=redis
REDIS_PORT=6379

JWT_SECRET=super_secret_key
JWT_ALGORITHM=HS256
```

## Запуск проєкту
### 1. Підняти PostgreSQL і Redis
```bash
docker compose up -d postgres redis
```

### 2. Застосувати міграцію Alembic
```bash
docker compose run --rm core alembic -c alembic/alembic.ini upgrade head
```

### 3. Додати тестові дані
```bash
docker compose run --rm core python seed_data.py
```

Скрипт додає:
- `Affiliate(id=1, name="Test Affiliate")`
- `Offer(id=1, name="Test Offer")`

### 4. Згенерувати JWT токен
```bash
docker compose run --rm core python -c "from jose import jwt; from shared.config import JWT_SECRET, JWT_ALGORITHM; print(jwt.encode({'id': 1}, JWT_SECRET, algorithm=JWT_ALGORITHM))"
```

### 5. Запустити всі сервіси
```bash
docker compose up --build
```

## Документація API
Після запуску доступна Swagger-документація:
- `http://localhost:8001/docs` — `landings`
- `http://localhost:8002/docs` — `core`

## API
### POST /lead
URL:

```text
http://localhost:8001/lead
```

Headers:

```text
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json
```

Body:

```json
{
  "name": "Олексій",
  "phone": "+380982342123",
  "country": "UA",
  "offer_id": 1,
  "affiliate_id": 1
}
```

Успішна відповідь:

```json
{
  "status": "ok",
  "message": "Lead accepted"
}
```

### GET /leads
URL для групування по даті:

```text
http://localhost:8002/leads?date_from=2026-04-25&date_to=2026-04-25&group=date
```

URL для групування по офферу:

```text
http://localhost:8002/leads?date_from=2026-04-25&date_to=2026-04-25&group=offer
```

Headers:

```text
Authorization: Bearer <JWT_TOKEN>
```

## Alembic
У проєкті додано міграцію:
- `alembic/versions/001_create_tables.py`

Під час розробки таблиці спочатку створювалися вручну для швидкого старту, після чого стан БД був синхронізований з Alembic через `stamp`. Для нового чистого запуску достатньо виконати:

```bash
docker compose run --rm core alembic -c alembic/alembic.ini upgrade head
```

## Результат
Реалізовано:
- прийом лідів через `landings`
- JWT Bearer авторизацію
- перевірку affiliate по токену
- передачу лідів через Redis
- фонову обробку лідів воркером
- дедуплікацію за 10 хвилин
- запис лідів у PostgreSQL
- аналітику по даті та офферу через `core`
