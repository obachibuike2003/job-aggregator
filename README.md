# Job Aggregator API

A Flask service that scrapes remote job listings from multiple sources, deduplicates them, and serves them through a REST API backed by PostgreSQL.

## Sources

| Source | Method |
|---|---|
| [RemoteOK](https://remoteok.com) | JSON API |
| [We Work Remotely](https://weworkremotely.com) | HTML scraping (BeautifulSoup) |
| [Himalayas](https://himalayas.app) | JS-rendered page (Selenium + ChromeDriver) |

Scraping runs automatically on startup and repeats on a configurable interval (default: every 6 hours).

## Tech Stack

- **Flask** — REST API
- **SQLAlchemy + PostgreSQL** — storage
- **Alembic** — database migrations
- **APScheduler** — scheduled scraping
- **Selenium + BeautifulSoup** — scraping
- **Gunicorn** — production WSGI server
- **Docker / Docker Compose** — containerised deployment

## Getting Started

### Option A — Docker Compose (recommended)

```bash
docker compose up --build
```

The API will be available at `http://localhost:8000`.

### Option B — Local

**Prerequisites:** Python 3.10+, PostgreSQL running locally, Google Chrome installed.

```bash
# 1. Clone and enter the project
git clone <repo-url>
cd job-aggregator

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your database credentials

# 5. Run the API
flask --app wsgi run --host 0.0.0.0 --port 8000
```

## Configuration

Copy `.env.example` to `.env` and set the values:

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql://jobuser:jobpass@localhost:5432/jobs_db` | PostgreSQL connection string |
| `SCRAPE_INTERVAL_HOURS` | `6` | How often to scrape (hours) |

## API Reference

### Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/api/v1/jobs` | List / search jobs |
| `GET` | `/api/v1/jobs/<id>` | Get a single job |
| `POST` | `/api/v1/scrape` | Trigger a manual scrape (async) |
| `GET` | `/api/v1/stats` | Job counts by source |

### Query Parameters — `GET /api/v1/jobs`

| Parameter | Type | Description |
|---|---|---|
| `keyword` | string | Search title, description, and tags |
| `company` | string | Filter by company name |
| `location` | string | Filter by location |
| `source` | string | Filter by source (`remoteok`, `weworkremotely`, `himalayas`) |
| `skip` | int | Pagination offset (default `0`) |
| `limit` | int | Page size (default `20`) |

### Example Requests

```bash
# All Python remote jobs
curl "http://localhost:8000/api/v1/jobs?keyword=python"

# Jobs at Stripe
curl "http://localhost:8000/api/v1/jobs?company=stripe"

# Jobs from RemoteOK, page 2
curl "http://localhost:8000/api/v1/jobs?source=remoteok&skip=20&limit=20"

# Trigger a manual scrape
curl -X POST "http://localhost:8000/api/v1/scrape"

# Stats
curl "http://localhost:8000/api/v1/stats"
```

## Running Tests

Tests use an in-memory SQLite database — no PostgreSQL required.

```bash
pip install pytest pytest-mock
pytest tests/ -v
```

```
46 passed in ~0.6s
```

Test coverage:
- **CRUD** — filtering, pagination, upsert deduplication, counts
- **API routes** — all endpoints, response shapes, error cases
- **Scrapers** — RemoteOK parser, WeWorkRemotely HTML parser, BaseScraper error handling

## Project Structure

```
job-aggregator/
├── app/
│   ├── main.py           # Flask app factory
│   ├── config.py         # Settings (pydantic-settings)
│   ├── database.py       # SQLAlchemy engine, session, get_db
│   ├── models.py         # Job ORM model
│   ├── schemas.py        # Pydantic schemas
│   ├── crud.py           # Database operations
│   ├── api/
│   │   └── routes.py     # Flask Blueprint with all endpoints
│   └── scrapers/
│       ├── base.py       # Abstract base scraper
│       ├── remoteok.py   # RemoteOK scraper (JSON API)
│       ├── weworkremotely.py  # WWR scraper (HTML)
│       ├── himalayas.py  # Himalayas scraper (Selenium)
│       └── scheduler.py  # APScheduler setup
├── tests/
│   ├── conftest.py
│   ├── test_crud.py
│   ├── test_api.py
│   └── test_scrapers.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## License

MIT
