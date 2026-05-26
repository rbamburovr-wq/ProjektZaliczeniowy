# Currency Rates (NBP) — Projekt Zaliczeniowy

A small full-stack web application that downloads currency exchange rates from
the [NBP public API](https://api.nbp.pl), stores them in a PostgreSQL database
and lets users browse the data aggregated by year, quarter, month or day.

## Stack

| Layer       | Technology                                |
|-------------|-------------------------------------------|
| Frontend    | Angular 18 (standalone components)        |
| Backend     | Django 5 + Django REST Framework          |
| Database    | PostgreSQL 16                             |
| External    | NBP API (`https://api.nbp.pl`)            |
| Tests       | pytest, pytest-bdd, Jasmine + Karma       |
| Container   | Docker + docker compose                   |

## Project layout

```
.
├── backend/                Django + DRF service
│   ├── currencies/         App: model, views, serializers, NBP client
│   │   └── tests/          Unit tests + BDD .feature files + steps
│   ├── currency_project/   Django project settings/urls
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/               Angular 18 SPA
│   ├── src/app/services/   CurrencyService (HttpClient wrapper)
│   ├── src/app/components/ CurrencyTableComponent (grouped table)
│   ├── Dockerfile          Multi-stage build → nginx
│   └── nginx.conf          Serves the bundle + proxies /api to backend
├── docker-compose.yml      Postgres + backend + frontend
├── .env.example
└── SPRAWOZDANIE.md         Raport końcowy (PL)
```

## Quick start with Docker

```bash
cp .env.example .env
docker compose up --build
```

Then open:

- Frontend: <http://localhost:8080>
- Backend API: <http://localhost:8000/api/currencies/>

The first time you open the UI the table is empty — click **Pobierz kursy**
to download data from NBP for the default range (last 30 days).

## REST endpoints

| Method | Path                                                 | Purpose                                       |
|--------|------------------------------------------------------|-----------------------------------------------|
| GET    | `/api/currencies/`                                   | Distinct list of currencies stored locally    |
| GET    | `/api/currencies/<YYYY-MM-DD>/`                      | Rates stored for a specific date              |
| POST   | `/api/currencies/fetch/`                             | Fetch from NBP and persist                    |
| GET    | `/api/currencies/grouped/?period=...&code=...`       | Aggregated rates by `year`/`quarter`/`month`/`day` |

`POST /api/currencies/fetch/` body (all fields optional):

```json
{ "start_date": "2024-01-01", "end_date": "2024-03-31" }
```

When omitted, the backend fetches the last 30 days up to today.

## Running tests

### Backend (Python 3.11+)

```bash
cd backend
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
```

pytest runs against an in-memory SQLite database (the production setup uses
Postgres). 23 tests cover the model, serializers, REST endpoints, the NBP
client (with mocked HTTP via `responses`) and the BDD scenarios in
`currencies/tests/features/*.feature`.

### Frontend (Node 20+)

```bash
cd frontend
npm install
npm test         # Karma + Jasmine, headless Chrome
npm run build    # Production build into dist/
```

12 tests cover `CurrencyService`, `CurrencyTableComponent` and `AppComponent`.

## Database schema

Single table `currencies_exchangerate`:

| column           | type             | notes                       |
|------------------|------------------|-----------------------------|
| id               | bigserial PK     |                             |
| code             | char(3) indexed  | e.g. `USD`, `EUR`           |
| name             | varchar(128)     | NBP currency name           |
| rate             | decimal(12,4)    | mid rate                    |
| effective_date   | date indexed     | date the rate is valid for  |
| table            | varchar(8)       | NBP table letter (default A)|
| created_at       | timestamp        | auto                        |

Uniqueness: `(code, effective_date, table)` — re-fetching the same day is
idempotent.

## Notes

- The NBP `tables/A` endpoint accepts a maximum of 93 days per query;
  `NBPClient.fetch_range` automatically splits longer ranges into chunks.
- CORS is opened to localhost origins in development.
