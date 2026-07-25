# 🎬 Cinemate

A full-stack movie discovery platform — browse and search films, view cast and
crew details, compare movies side by side, and build a personal watchlist.

**Live demo:** _coming soon_ · **API:** _coming soon_

> Django REST Framework backend, React + Redux frontend, PostgreSQL, JWT auth.

---

## Features

- **Movie discovery** — search, browse, and filter by genre, powered by the TMDB API
- **Detail pages** — synopsis, ratings, cast and crew
- **Comparisons** — line films up side by side and read their numbers together
- **Personal watchlist** — save and manage films across sessions, per user
- **Authentication** — registration, login, and email verification using JWT,
  with silent access-token refresh so a session survives past the token's hour
- **Polished UX** — skeleton loading states and animated transitions rather than
  spinners and layout jumps

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Django 6, Django REST Framework |
| Auth | SimpleJWT (access + refresh tokens) |
| Database | PostgreSQL |
| Frontend | React, Redux Toolkit + RTK Query, Vite |
| HTTP / UI | Axios, Framer Motion, Lucide |
| External API | TMDB |
| Tests | pytest + pytest-django, Vitest + Testing Library |
| Lint / format | ruff, black, ESLint, Prettier |

## Architecture

```
Cinemate/
├── backend/
│   ├── apps/
│   │   ├── accounts/      # custom user model, registration, JWT login, verification
│   │   ├── movies/        # TMDB integration, search, detail
│   │   ├── watchlist/     # per-user saved films
│   │   └── comparisons/   # side-by-side movie comparison
│   ├── config/
│   │   ├── settings/      # base.py · development.py · production.py · test.py
│   │   └── exception_handler.py
│   └── tests/             # pytest suite, one module per app
└── frontend/
    └── src/
        ├── api/           # axios client, refresh interceptor, RTK Query slices
        ├── components/
        ├── features/      # auth + watchlist Redux slices
        └── pages/
```

A few decisions worth knowing before reading the code:

- **Settings never share defaults across environments.** `manage.py` loads
  `config.settings.development`, `wsgi.py` loads `config.settings.production`,
  and pytest loads `config.settings.test`. `base.py` supplies development
  defaults for everything so that importing it can never fail on its own;
  `production.py` re-reads the security-critical names with no default, so a
  missing variable is a loud boot failure rather than a quietly insecure app.
- **Every TMDB call goes through `TMDBClient`.** It caches (24 h for details,
  1 h for listings), times out, and raises `TMDBError` — which
  `config.exception_handler` turns into a single `502` instead of leaking
  exception text as a `500`.
- **Watchlist and comparison rows are hydrated in one batch.** Each row's film
  used to be fetched from TMDB one at a time, serially, inside the response.

## Running locally

**Requirements:** Python 3.12+, Node 20+, PostgreSQL, and a free
[TMDB API key](https://www.themoviedb.org/settings/api).

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt   # requirements.txt + test/lint tooling

cp .env.example .env             # then fill in SECRET_KEY, TMDB_API_KEY, DB_*

python manage.py migrate
python manage.py runserver       # http://127.0.0.1:8000
```

Mail goes to the console in development, so the verification link for a new
account appears in the `runserver` output — no SMTP setup needed to sign up.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev                      # http://localhost:5173
```

## Tests and checks

Both suites run offline: the backend mocks TMDB with `responses` and uses an
in-memory SQLite database, so no Postgres or network is needed.

```bash
# backend
cd backend
pytest                           # 80 tests
pytest --cov=apps                # with coverage
ruff check . && black --check .

# frontend
cd frontend
npm run test                     # 46 tests
npm run lint
npm run format:check
npm run build
```

CI runs all of the above on every push — see
[.github/workflows/ci.yml](.github/workflows/ci.yml).

## Deployment

The backend runs under **gunicorn** with **WhiteNoise** serving static files and
reads its entire configuration from environment variables. `production.py`
requires these — the app will refuse to boot without them:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key (50+ random characters) |
| `TMDB_API_KEY` | TMDB API key |
| `DATABASE_URL` | Postgres connection string |
| `FRONTEND_URL` | Deployed frontend origin. Verification emails link here — point it at the API by mistake and no one can activate an account |
| `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP credentials. Without them the console backend swallows every verification email |

Optional:

| Variable | Default | Purpose |
|---|---|---|
| `ALLOWED_HOSTS` | Render's hostname is added automatically | Comma-separated hostnames |
| `CORS_ALLOWED_ORIGINS` | empty | Deployed frontend origin |
| `CSRF_TRUSTED_ORIGINS` | mirrors `CORS_ALLOWED_ORIGINS` | |
| `EMAIL_PORT` | `587` | |
| `DEFAULT_FROM_EMAIL` | `EMAIL_HOST_USER` | |
| `REDIS_URL` | unset (per-process in-memory cache) | Shares the TMDB cache across workers |
| `THROTTLE_ANON` / `THROTTLE_USER` | `60/min` / `200/min` | Rate limits |
| `LOG_LEVEL` | `INFO` | |

```bash
# build
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate

# start
gunicorn config.wsgi:application
```

The frontend is a static Vite build (`npm run build`) with `VITE_API_BASE_URL`
pointing at the deployed API.

## License

MIT
