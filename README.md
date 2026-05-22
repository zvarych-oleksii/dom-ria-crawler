# DOM.RIA Aggregator

Багатошарова система для збору та керування оголошеннями про нерухомість з `dom.ria.com`. Курсовий проєкт з дисципліни "Інтеграція програмних систем".

## Архітектура

```
[DOM.RIA] ← Selenium scraper → RabbitMQ → consumer → PostgreSQL → GraphQL API → React UI
```

6 Docker-сервісів: `scraper`, `rabbitmq`, `consumer`, `postgres`, `graphql`, `web`.

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

- Web UI: http://localhost:5173
- GraphQL Playground: http://localhost:8000/graphql
- RabbitMQ management: http://localhost:15672 (guest/guest)
- PostgreSQL: localhost:5432 (app/app)

При першому запуску scraper робить seed-скрап: оголошення з Києва, Львова, Одеси. Після цього він чекає на запити з UI через `runSavedSearch`.

## Розробка локально

Кожен Python-сервіс — окремий пакет. Підготовка:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e services/common[test] -e services/consumer[test] -e services/graphql_api[test] -e "services/scraper[test]"
```

Postgres і RabbitMQ для локальної розробки можна підняти окремо:
```bash
docker compose up -d postgres rabbitmq
```

Тести:
```bash
pytest services/common/tests services/consumer/tests services/graphql_api/tests
pytest services/scraper/tests -m "not selenium"
```

Web:
```bash
cd web && npm install && npm run dev
```

## Підготовче завдання

`tasks/google-search-demo/` — Selenium-демо керування браузером з пошуком у Google. Див. `tasks/google-search-demo/README.md`.

## GraphQL приклади

Див. `postman/DOM-RIA-Aggregator.postman_collection.json` — імпортуй у Postman, виконай `Register` → `Login` (токен зберігається у env-змінну) → інші запити.

## CI

GitHub Actions: `.github/workflows/ci.yml` — lint, test, docker build.
# dom-ria-crawler
