# Northstar CRM

A full stack customer relationship manager built with FastAPI, SQLAlchemy, PostgreSQL, React, and Gemini. Each account owns its leads and all records attached to those leads. AI drafts are never sent automatically.

## Features

- Registration, login, PBKDF2 password hashing, expiring signed JWT access tokens, and user scoped API access.
- Lead CRUD, search, stage/source filters, pagination, a drag and drop sales pipeline, notes, contacts, and an append only activity timeline.
- Follow-up CRUD, status and priority filters, completion, overdue views, and lead associations.
- Database backed dashboard totals, deal value, follow-up health, and a conversion rate.
- Explainable lead priority score based on recorded source, deal value, stage, and follow-up history.
- Gemini email draft generation with validated JSON output and editable subject/body. The backend needs `GEMINI_API_KEY`; the browser never sees it.
- Alembic migrations, API docs at `/docs`, and isolated SQLite API tests.

## Local development

### Backend

From `backend/`, create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Set `DATABASE_URL` in `.env` to PostgreSQL for normal development. For a quick local smoke run, SQLite is supported. Apply the schema and start FastAPI:

```powershell
alembic upgrade head
uvicorn app.main:app --reload
```

Interactive API documentation: <http://127.0.0.1:8000/docs>.

### Frontend

In another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. The default API origin is `http://127.0.0.1:8000/api`; set `VITE_API_URL` to change it. Register a user to begin.

## Configuration

Copy `backend/.env.example` to `backend/.env`. Never commit `.env` or real keys.

| Variable | Description |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy URL, for example `postgresql+psycopg://user:password@localhost:5432/crm` |
| `JWT_SECRET` | Stable random secret for signing access tokens; set this explicitly outside local development |
| `ACCESS_TOKEN_MINUTES` | Access token lifetime (default 60) |
| `GEMINI_API_KEY` | Optional server-side Gemini key; email drafting is disabled when omitted |
| `GEMINI_MODEL` | Gemini model name (default `gemini-2.0-flash`) |
| `FRONTEND_ORIGIN` | Browser origin allowed by CORS (default `http://localhost:5173`) |

## Tests and checks

```powershell
cd backend
python -m pytest
```

```powershell
cd frontend
npm run lint
npm run build
```

## Deployment

Use a managed PostgreSQL database, configure all secrets in the deployment platform, build the frontend with `npm run build`, and serve `frontend/dist` from a static host. Deploy the backend as an ASGI service with `uvicorn app.main:app --host 0.0.0.0 --port $PORT`; run `alembic upgrade head` as a release step before serving traffic. Set `FRONTEND_ORIGIN` to the deployed frontend URL and `VITE_API_URL` to the deployed backend's `/api` URL at frontend build time. The `/docs` and `/redoc` endpoints provide the OpenAPI reference.

The initial Alembic revision supports both a fresh schema and the earlier ownerless leads/follow-ups schema. Back up an existing database first. For a legacy upgrade, set `LEGACY_OWNER_EMAIL`, `LEGACY_OWNER_NAME`, and `LEGACY_OWNER_PASSWORD` in the migration environment (password must be at least 10 characters); Alembic assigns the old leads and follow-ups to that explicit account. New installations do not need these variables. The API intentionally does not expose unowned records to newly registered users.

For a containerized local deployment, copy the root `.env.example` to `.env`, replace the database password and JWT secret, then run `docker compose up --build`. The API is available on port 8000 and the frontend on port 8080. The backend container applies Alembic migrations before it starts.

## API outline

- `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
- `/api/leads` plus `/{id}`, `/{id}/stage`, `/{id}/notes`, `/{id}/contacts`, `/{id}/activities`, `/{id}/score`, and `/{id}/email-draft`
- `/api/follow-ups` plus `/{id}`, `/{id}/complete`, `/summary`, and `/overdue`
- `GET /api/dashboard`

All CRM endpoints require `Authorization: Bearer <access_token>`.
