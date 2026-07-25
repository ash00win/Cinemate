# 🎬 Cinemate

A full-stack movie discovery platform — browse and search films, view cast and
crew details, compare movies side by side, and build a personal watchlist.

**Live demo:** _coming soon_ · **API:** _coming soon_

> Django REST Framework backend, React + Redux frontend, PostgreSQL, JWT auth.

---

## Features

- **Movie discovery** — search, browse, and filter by genre, powered by the TMDB API
- **Detail pages** — synopsis, ratings, cast and crew
- **Comparisons** — put two movies side by side
- **Personal watchlist** — save and manage films across sessions, per user
- **Authentication** — registration, login, and email verification using JWT
  (access + refresh tokens)
- **Polished UX** — skeleton loading states and animated transitions rather than
  spinners and layout jumps

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Django 6, Django REST Framework |
| Auth | SimpleJWT (access + refresh tokens) |
| Database | PostgreSQL |
| Frontend | React, Redux Toolkit, Vite |
| HTTP / UI | Axios, Framer Motion, Lucide |
| External API | TMDB |

## Architecture

```
Cinemate/
├── backend/
│   ├── apps/
│   │   ├── accounts/      # custom user model, registration, JWT login, verification
│   │   ├── movies/        # TMDB integration, search, detail
│   │   ├── watchlist/     # per-user saved films
│   │   └── comparisons/   # side-by-side movie comparison
│   └── config/
│       └── settings/      # base.py · development.py · production.py
└── frontend/
    └── src/
        ├── api/           # axios client + auth interceptor
        └── ...            # pages, components, Redux store
```

Settings are split so development and production never share defaults —
`wsgi.py` loads `config.settings.production`, `manage.py` loads
`config.settings.development`.

## Running locally

**Requirements:** Python 3.13+, Node 18+, PostgreSQL, and a free
[TMDB API key](https://www.themoviedb.org/settings/api).

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `backend/.env`:

```env
SECRET_KEY=your-django-secret-key
DEBUG=True
DB_NAME=cinemate
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
TMDB_API_KEY=your-tmdb-key
```

```bash
python manage.py migrate
python manage.py runserver          # http://127.0.0.1:8000
```

### Frontend

```bash
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

```bash
npm run dev                          # http://localhost:5173
```

## Deployment

The backend runs under **gunicorn** with **WhiteNoise** serving static files, and
reads its entire configuration from environment variables:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DATABASE_URL` | Postgres connection string |
| `ALLOWED_HOSTS` | Comma-separated hostnames |
| `CORS_ALLOWED_ORIGINS` | Deployed frontend origin |
| `TMDB_API_KEY` | TMDB API key |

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
