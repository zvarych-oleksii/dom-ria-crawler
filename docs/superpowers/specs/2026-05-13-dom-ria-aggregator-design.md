# DOM.RIA Aggregator — Design Spec

**Date:** 2026-05-13
**Course project:** Інтеграція програмних систем — індивідуальний проєкт
**Source:** `project.pdf`, `browser-control-search-engine.pdf` у корені репозиторію

## 1. Мета

Багатошарова система, що збирає оголошення про нерухомість із `dom.ria.com` через керування браузером, передає їх через чергу у PostgreSQL і надає GraphQL API та React UI для пошуку, фільтрації та керування власною колекцією оголошень (коментарі, теги, рейтинги, категорії, збережені пошуки).

**Практична цінність:** користувач веде особистий каталог переглянутих/уподобаних об'єктів, фільтрує за параметрами, отримує оновлення за збереженими пошуками.

## 2. Відповідність вимогам PDF

| # | Вимога | Реалізація |
|---|--------|-----------|
| 1 | Скрапер через керування браузером, без REST/HTML-парсера | Selenium WebDriver + headless Chromium у сервісі `scraper` |
| 2 | Черга + consumer + management UI | RabbitMQ (image `rabbitmq:3-management`), management UI на :15672, окремий сервіс `consumer` |
| 3 | БД + ORM | PostgreSQL 16 + SQLAlchemy 2.x + Alembic |
| 4 | GraphQL без REST + Postman | FastAPI + starlette-graphene3 + Graphene 3.x; Postman-колекція у `postman/` |
| 5 | UI (не CLI) з пагінацією | React + Vite + Apollo Client; offset-based пагінація |
| 6 | Автентифікація | JWT через GraphQL `register`/`login` mutations |
| 7 | CRUD для додаткових даних | Comments, Tags, Ratings, Categories, SavedSearches — усі CRUD через GraphQL і UI |
| 8 | Docker-контейнери | `docker-compose.yml` з 6 сервісами |
| 9 | CI | GitHub Actions: lint + test + docker build |
| 10 | Git, атомарні коміти | Single repo, кожен крок плану = окремий коміт у Conventional Commits |

## 3. Архітектура

```
┌─────────────────┐   browser    ┌──────────────┐
│   DOM.RIA       │ ◄────────────│  Scraper     │
│   (web)         │              │  service     │
└─────────────────┘              └──────┬───────┘
                                        │ publish: listings.scraped
                                        │
                                 ┌──────▼───────┐
                                 │  RabbitMQ    │
                                 │  exchange:   │◄── management UI :15672
                                 │  realestate  │
                                 └──────┬───────┘
                                        │ consume
                                 ┌──────▼───────┐
                                 │  Consumer    │
                                 │  service     │
                                 └──────┬───────┘
                                        │ upsert
                                 ┌──────▼───────┐         ┌──────────────┐
                                 │  PostgreSQL  │ ◄─────► │  GraphQL API │
                                 │              │         │  :8000       │
                                 └──────────────┘         └──────┬───────┘
                                                                 │
                                        ┌────────────────────────┘
                                        │ publish: scrape.requests
                                 ┌──────▼───────┐
                                 │  RabbitMQ    │
                                 └──────┬───────┘
                                        │ consume (also from Scraper)
                                        ▼
                                 (loop back to Scraper)

                                                          ┌──────────────┐
                                                          │  React UI    │
                                                          │  :5173       │──► GraphQL
                                                          └──────────────┘
```

**Сервіси (контейнери):**

1. `postgres` — `postgres:16-alpine`, volume для даних, healthcheck `pg_isready`.
2. `rabbitmq` — `rabbitmq:3-management`, expose 5672 + 15672 (management UI).
3. `scraper` — Python + Selenium + chromium-driver; підписується на `scrape.requests`, публікує `listings.scraped`. На старті виконує одноразовий "seed" скрап (кілька базових пошуків Київ/Львів/Одеса) для демо-даних.
4. `consumer` — Python; підписується на `listings.scraped`, робить upsert у Postgres. Володіє Alembic-міграціями.
5. `graphql` — Python + FastAPI + Graphene; expose 8000. На старті чекає Postgres, перевіряє наявність міграцій.
6. `web` — React + Vite multi-stage build → nginx serving static; expose 5173.

## 4. Модель даних

SQLAlchemy 2.x декларативний стиль. Усе живе в `services/consumer/consumer/models.py` (consumer володіє моделями і міграціями; graphql-сервіс імпортує через shared `common` package або через PYTHONPATH).

```python
class Listing:
    id              int PK
    source_url      str UNIQUE NOT NULL    # дедуплікація
    title           str NOT NULL
    price_usd       int | None
    price_uah       int | None
    currency        str(3)                 # "USD" | "UAH"
    rooms           int | None
    area_total      float | None
    area_living     float | None
    area_kitchen    float | None
    floor           int | None
    floors_total    int | None
    city            str NOT NULL           # індекс
    district        str | None             # індекс
    address         str | None
    description     Text
    photo_urls      JSON                   # list[str]
    listing_type    Enum(SALE, RENT_LONG, RENT_DAILY)
    posted_at       datetime | None
    scraped_at      datetime NOT NULL
    updated_at      datetime NOT NULL      # auto on update

class User:
    id              int PK
    email           str UNIQUE NOT NULL
    password_hash   str NOT NULL           # bcrypt via passlib
    created_at      datetime NOT NULL

class Comment:
    id              int PK
    user_id         int FK(User) ON DELETE CASCADE
    listing_id      int FK(Listing) ON DELETE CASCADE
    body            Text NOT NULL
    created_at      datetime NOT NULL
    updated_at      datetime NOT NULL

class Tag:
    id              int PK
    name            str UNIQUE NOT NULL

class ListingTag:                          # M:N user-specific теги
    user_id         int FK(User) ON DELETE CASCADE   # composite PK
    listing_id      int FK(Listing) ON DELETE CASCADE
    tag_id          int FK(Tag) ON DELETE CASCADE
    created_at      datetime NOT NULL

class Rating:
    user_id         int FK(User) ON DELETE CASCADE   # composite PK
    listing_id      int FK(Listing) ON DELETE CASCADE
    score           int CHECK (score BETWEEN 1 AND 5)
    updated_at      datetime NOT NULL

class Category:                            # довідник
    id              int PK
    name            str UNIQUE NOT NULL    # FAVORITE | VIEWED | NOT_INTERESTED

class UserListingCategory:
    user_id         int FK(User) ON DELETE CASCADE   # composite PK
    listing_id      int FK(Listing) ON DELETE CASCADE
    category_id     int FK(Category) ON DELETE CASCADE
    updated_at      datetime NOT NULL

class SavedSearch:
    id              int PK
    user_id         int FK(User) ON DELETE CASCADE
    name            str NOT NULL
    filters         JSON NOT NULL          # ListingFilter shape
    created_at      datetime NOT NULL
    last_run_at     datetime | None
```

**Інваріанти:**
- `Listing.source_url` UNIQUE → consumer upsert через `INSERT ... ON CONFLICT (source_url) DO UPDATE`.
- На видалення `Listing` каскадно зникають усі прив'язки користувачів.
- `Category` seed-міграція додає 3 фіксовані значення.

**Міграції:** Alembic у `services/consumer/alembic/`. Сервіси `consumer` та `graphql` чекають Postgres healthcheck перед стартом; `consumer` виконує `alembic upgrade head` у entry-point перед запуском пилки.

## 5. GraphQL API

**Endpoint:** `POST /graphql`. GraphiQL увімкнено для розробки.

### 5.1. Types

```graphql
scalar DateTime

enum ListingType { SALE RENT_LONG RENT_DAILY }
enum Currency    { USD UAH }
enum CategoryName { FAVORITE VIEWED NOT_INTERESTED }
enum ListingOrderBy {
  SCRAPED_AT_DESC PRICE_ASC PRICE_DESC AREA_DESC
}

type Listing {
  id: ID!
  sourceUrl: String!
  title: String!
  priceUsd: Int
  priceUah: Int
  currency: Currency!
  rooms: Int
  areaTotal: Float
  areaLiving: Float
  areaKitchen: Float
  floor: Int
  floorsTotal: Int
  city: String!
  district: String
  address: String
  description: String
  photoUrls: [String!]!
  listingType: ListingType!
  postedAt: DateTime
  scrapedAt: DateTime!

  # user-scoped поля (null якщо не залогінений)
  myComments: [Comment!]!
  myTags: [Tag!]!
  myRating: Int
  myCategory: CategoryName
}

type Comment { id: ID! user: User! listing: Listing! body: String!
               createdAt: DateTime! updatedAt: DateTime! }
type Tag     { id: ID! name: String! }
type User    { id: ID! email: String! }
type SavedSearch { id: ID! name: String! filters: JSON!
                   createdAt: DateTime! lastRunAt: DateTime }
type AuthPayload { token: String! user: User! }

type ListingConnection {
  nodes: [Listing!]!
  totalCount: Int!
  hasNextPage: Boolean!
}

input ListingFilter {
  city: String
  district: String
  minPrice: Int
  maxPrice: Int
  currency: Currency
  rooms: [Int!]
  listingType: ListingType
  minArea: Float
  maxArea: Float
  hasTagIds: [ID!]      # фільтр по власних тегах
  categoryName: CategoryName
}
```

### 5.2. Queries

```graphql
type Query {
  listings(first: Int = 20, offset: Int = 0,
           filter: ListingFilter, orderBy: ListingOrderBy = SCRAPED_AT_DESC
  ): ListingConnection!

  listing(id: ID!): Listing

  me: User
  myComments(listingId: ID): [Comment!]!
  mySavedSearches: [SavedSearch!]!
  myCategorized(category: CategoryName!): [Listing!]!

  tags: [Tag!]!
  categories: [Category!]!
}
```

### 5.3. Mutations

```graphql
type Mutation {
  # Auth
  register(email: String!, password: String!): AuthPayload!
  login(email: String!, password: String!): AuthPayload!

  # Comments
  addComment(listingId: ID!, body: String!): Comment!
  updateComment(id: ID!, body: String!): Comment!
  deleteComment(id: ID!): Boolean!

  # Tags (per-user)
  createTag(name: String!): Tag!
  assignTag(listingId: ID!, tagId: ID!): Boolean!
  unassignTag(listingId: ID!, tagId: ID!): Boolean!

  # Rating (upsert)
  setRating(listingId: ID!, score: Int!): Rating!
  clearRating(listingId: ID!): Boolean!

  # Category (upsert)
  setCategory(listingId: ID!, category: CategoryName!): Boolean!
  clearCategory(listingId: ID!): Boolean!

  # SavedSearches
  createSavedSearch(name: String!, filters: ListingFilter!): SavedSearch!
  updateSavedSearch(id: ID!, name: String, filters: ListingFilter): SavedSearch!
  deleteSavedSearch(id: ID!): Boolean!
  runSavedSearch(id: ID!): Boolean!   # публікує scrape.requests
}
```

### 5.4. Auth-flow

- `register`/`login` повертають JWT (`HS256`, secret з env `JWT_SECRET`, TTL 24h, payload `{sub: user_id, exp}`).
- Решта мутацій і user-scoped queries — захищені через декоратор `@login_required` у resolvers, який читає `info.context["user_id"]`.
- FastAPI middleware витягує `Authorization: Bearer <token>` → перевіряє JWT → кладе `user_id` у context.
- Невдалі мутації кидають `GraphQLError("UNAUTHENTICATED")` або `FORBIDDEN`.

## 6. Скрапер (Selenium)

**Цілі скрапу:**
1. На старті: seed-набір з 3 пошуків (Київ продаж, Львів оренда, Одеса продаж).
2. На запит `scrape.requests` з черги — виконати скрап за фільтрами з повідомлення.

**Кроки одного скрапу:**
1. Створити WebDriver (headless chromium, `--no-sandbox`, `--disable-dev-shm-usage` для контейнера).
2. Відкрити `https://dom.ria.com/uk/` (або відповідний пошуковий URL).
3. Через UI ввести фільтри: тип угоди (купівля/оренда), місто, кімнати — або сформувати URL пошуку напряму через query string і відкрити його (це не парсинг HTML, це навігація браузером).
4. На сторінці результатів: знайти картки оголошень через `By.CSS_SELECTOR`/`By.XPATH`, з кожної витягнути дані через `WebElement.text` та `get_attribute`.
5. Пагінація: знайти кнопку "наступна сторінка", клікнути, дочекатися завантаження (`WebDriverWait` + `expected_conditions`). Або, якщо infinite scroll — скролити до низу, поки з'являються нові елементи.
6. Для кожного оголошення: опціонально перейти на сторінку деталей (теж через клік) для повнішого опису і фото.
7. Опублікувати кожне оголошення як окреме повідомлення у `realestate` exchange з routing key `listing.scraped`.
8. Закрити driver.

**Граничні умови:**
- Max сторінок на запит: 5 (захист від нескінченної роботи).
- Timeout кожного `WebDriverWait`: 10s.
- Якщо елемент не знайдено — лог, скіп оголошення, продовжити.
- Якщо driver crashed — повний рестарт скрапу, max 3 attempts.

## 7. Черга (RabbitMQ)

**Топологія:**
- Exchange `realestate` типу `topic`, durable.
- Queue `listings.scraped` bound з routing key `listing.scraped`. Споживач: `consumer`.
- Queue `scrape.requests` bound з routing key `scrape.requested`. Споживач: `scraper`.

**Формат повідомлення `listing.scraped`** (JSON, Pydantic-валідація в consumer):
```json
{
  "source_url": "https://dom.ria.com/uk/realty-...",
  "title": "2-кім квартира, Шевченківський",
  "price_usd": 75000,
  "price_uah": null,
  "currency": "USD",
  "rooms": 2,
  "area_total": 56.0,
  ...
  "city": "Київ",
  "scraped_at": "2026-05-13T10:00:00Z"
}
```

**Формат повідомлення `scrape.requested`:**
```json
{
  "saved_search_id": 42,
  "user_id": 7,
  "filters": { "city": "Київ", "rooms": [2], "listingType": "SALE", ... }
}
```

**Демонстрація черги:** RabbitMQ management UI на `http://localhost:15672` (default guest/guest), показує queues, message rates, consumers.

## 8. React UI

**Сторінки:**
- `/login`, `/register` — форми, при успіху JWT у `localStorage`, redirect на `/`.
- `/` (=`/listings`) — список оголошень: `<FilterPanel>` зліва, `<ListingCard>`-grid справа, кнопки пагінації (Prev/Next + лічильник). Без auth доступне в read-only.
- `/listings/:id` — деталі оголошення: фото-карусель, опис, секція "Мої замітки": `<CommentList>`, `<TagChips>`, `<RatingStars>`, `<CategoryToggle>` (всі CRUD UI).
- `/saved-searches` — список збережених пошуків + кнопка "Run now" (виклик `runSavedSearch`).
- `/my/:category` — переглянуті/обрані/нецікаві (3 секції).

**Apollo Client:** `httpLink` + `authLink` що додає `Authorization` header з `localStorage`. Cache-policy: `cache-and-network` для списків.

**Стилі:** Tailwind CSS — швидкий та сумісний з Vite з коробки.

## 9. Docker

`docker-compose.yml` визначає 6 сервісів з healthchecks і depends_on. Усі сервіси в одній мережі `appnet`. `.env.example` містить дефолти для:
```
POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB
RABBITMQ_DEFAULT_USER, RABBITMQ_DEFAULT_PASS
JWT_SECRET
DATABASE_URL, RABBITMQ_URL
```

Запуск: `docker compose up --build`. UI стає доступним на `http://localhost:5173`, GraphQL на `http://localhost:8000/graphql`, RabbitMQ на `http://localhost:15672`.

## 10. CI (GitHub Actions)

`.github/workflows/ci.yml`:

```yaml
on: [push, pull_request]
jobs:
  lint:
    - ruff check .
    - black --check services/
    - cd web && npm ci && npm run lint
  test:
    services: { postgres, rabbitmq }     # GitHub services
    - python -m pytest services/consumer
    - python -m pytest services/graphql_api
    - python -m pytest services/scraper -k "not selenium"   # selenium тести під skip
    - cd web && npm test -- --run
  build:
    - docker compose build               # smoke check Dockerfiles
```

## 11. Тестування

- **Consumer:** pytest + testcontainers або in-memory SQLite для unit-тестів upsert; integration з реальним Postgres у CI.
- **GraphQL:** pytest + httpx ASGI client; тести queries/mutations через GraphQL string.
- **Scraper:** unit-тести парсингу повідомлень + публікації. Live Selenium-тести під маркером `@pytest.mark.selenium` і скіпаються в CI.
- **Web:** Vitest + React Testing Library для компонентів і MSW для моков GraphQL.

## 12. Error handling

- Скрапер: будь-яка помилка Selenium → лог, skip оголошення; помилка RabbitMQ publish → retry з exponential backoff, потім fail-loud.
- Consumer: NACK з requeue=False при помилці валідації Pydantic (poison message → dead-letter queue `listings.dead`); retry при transient DB errors.
- GraphQL: усі resolvers загорнуті в try/except → `GraphQLError` зі зрозумілим повідомленням. Не повертати traceback клієнту в prod.
- UI: Apollo `errorPolicy: "all"`; кожен query/mutation відображає toast при помилці.

## 13. Послідовність атомарних комітів

Кожен пункт = окремий коміт у Conventional Commits, короткий subject, без body, без Co-Authored-By.

0. `feat(tasks): google search demo via selenium`
1. `chore: scaffold monorepo with docker-compose skeleton`
2. `feat(scraper): selenium driver setup for dom.ria with google chrome`
3. `feat(scraper): parse listing cards on results page`
4. `feat(scraper): pagination support`
5. `feat(scraper): publish listings to rabbitmq`
6. `feat(db): sqlalchemy models for listings and users`
7. `feat(db): alembic migrations and category seed`
8. `feat(consumer): consume listings.scraped and upsert`
9. `feat(api): fastapi + graphene scaffolding`
10. `feat(api): listings query with pagination and filters`
11. `feat(auth): jwt register and login mutations`
12. `feat(api): comments crud mutations`
13. `feat(api): tags assignment mutations`
14. `feat(api): ratings upsert mutations`
15. `feat(api): categories assignment mutations`
16. `feat(api): saved searches crud and run trigger`
17. `feat(scraper): consume scrape.requests and execute`
18. `feat(web): vite scaffold with apollo and tailwind`
19. `feat(web): login and register pages`
20. `feat(web): listings page with filters and pagination`
21. `feat(web): listing detail with notes section`
22. `feat(web): saved searches page`
23. `feat(web): my collections by category`
24. `ci: github actions workflow`
25. `docs: readme and postman collection`

## 13a. Окреме завдання: Browser-controlled Search (Google)

Згідно з `browser-control-search-engine.pdf` — підготовче завдання курсу: керувати браузером для пошуку в Google.

**Розташування:** `tasks/google-search-demo/` — окрема Python-утиліта, не входить у docker-compose.

**Вимоги:**
- Selenium + Chrome (варіант = Google).
- Прийняти запит з командної стрічки: `python -m google_search_demo "ваш запит"`.
- Відкрити `https://www.google.com`, ввести запит, натиснути Enter.
- Надрукувати заголовки результатів.
- Перейти на наступні сторінки результатів (поки доступна кнопка "Далі") і друкувати з них також.

**Файли:**
```
tasks/google-search-demo/
├── pyproject.toml          # selenium тільки
├── README.md
└── google_search_demo/
    ├── __init__.py
    └── __main__.py
```

**Коміт:** додається перед основним планом як `feat(tasks): google search demo via selenium`.

## 14. Non-goals

- ML/AI оцінка цін.
- Email/SMS notifications.
- Адмін-панель.
- Багатомовність UI (тільки українська).
- Production-grade scaling, HA для RabbitMQ/Postgres.
- Інтеграція з зовнішніми авторизаційними провайдерами (Google/Facebook).

## 15. Ризики і пом'якшення

| Ризик | Пом'якшення |
|------|------------|
| DOM.RIA міняє верстку → селектори ламаються | Селектори ізольовані в `services/scraper/scraper/dom_ria.py` — оновлення в одному файлі |
| Cloudflare/anti-bot блокує Selenium | Використати `undetected-chromedriver` як fallback; user-agent randomization; обмеження частоти |
| Headless Chromium в Docker вимагає `--no-sandbox` | Передбачено у Dockerfile; root-less образ |
| Долгі скрапи блокують consumer черги | Окремі queues для scrape requests; scraper має свій consumer |
| Selenium тести нестабільні в CI | Маркер `@pytest.mark.selenium` + skip у CI; smoke-тест парсингу через статичний HTML-fixture |
