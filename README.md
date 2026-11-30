# urlshort

A URL shortener with click tracking. Paste a long URL, get a short code; hitting the
code redirects and counts the visit. Built to show a small, well-tested FastAPI service
backed by Redis, with a React frontend.

**Stack:** Python / FastAPI / Redis / pydantic / React (Vite). Tested with pytest +
fakeredis, containerised with Docker Compose.

## How it works

- A Redis counter (`INCR`) hands each new link a unique integer id.
- The id is **base62-encoded** into a short code (`62^4 ≈ 14.7M` codes in 4 chars).
- `url:<code>` stores the target; `clicks:<code>` is incremented on each redirect.

No database - Redis holds everything, which is a natural fit for short-lived,
read-heavy, counter-style data.

## Run

```sh
docker compose up --build        # Redis + API on :8000
```

Frontend:

```sh
cd frontend
npm install
npm run dev                      # http://localhost:5173
```

Or backend alone (needs a local Redis):

```sh
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload    # http://localhost:8000, docs at /docs
```

## Tests

```sh
cd backend
pip install -r requirements-dev.txt
pytest
```

Tests run against `fakeredis`, so no Redis server is needed.

## API

| Method | Path                 | Notes                                    |
|--------|----------------------|------------------------------------------|
| POST   | `/api/shorten`       | `{url}` -> `{code, short_url}` (201)      |
| GET    | `/{code}`            | 302 redirect to the target, counts click |
| GET    | `/api/stats/{code}`  | `{code, url, clicks}`                     |

URLs are validated by pydantic's `HttpUrl`, so a non-URL body returns 422.

## Design notes

- **base62 over a counter** gives short, collision-free codes with no lookup to check
  for duplicates - the counter guarantees uniqueness.
- **Redis as the only store** keeps it simple and fast; the trade-off is durability,
  so enable Redis persistence (AOF/RDB) if the links must survive a restart.
- **Dependency-injected Redis client** (`get_redis`) lets tests swap in `fakeredis`
  with no real server.
