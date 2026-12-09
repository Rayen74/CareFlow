# FlowCare: installation and Docker guide

## 1. Prerequisites

| Tool | Version | Check |
|---|---|---|
| [Git](https://git-scm.com/downloads) | recent | `git --version` |
| [Python](https://www.python.org/downloads/release/python-31210/) | 3.12 | `python --version` |
| [Node.js](https://nodejs.org/) | LTS | `node --version` |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | recent | `docker compose version` |

Start Docker Desktop before any `docker` command. Commands below start from the project root.

## 2. Database (PostgreSQL)

`docker-compose.yml` (root) defines the `db` service. Start it:

```bash
docker compose up -d db
```

It listens on `localhost:5433` (user `flowcare`, password `flowcare_dev`, database `flowcare`). These credentials are for local development only.

## 3. Backend (FastAPI)

Create `backend/.env` (and a root `.env` with `SECRET_KEY` for Docker Compose). Generate a strong `SECRET_KEY` (at least 32 characters) with `openssl rand -hex 32`:

```env
DATABASE_URL=postgresql+psycopg://flowcare:flowcare_dev@localhost:5433/flowcare
SECRET_KEY=<output-of-openssl-rand-hex-32>
```

Run migrations and optionally create an admin user:

```powershell
cd backend
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m app.scripts.create_admin admin@flowcare.test "ChangeMe123!"
```

Install and run (Windows):

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

- API documentation: http://localhost:8000/docs
- Database check: http://localhost:8000/health/db

## 4. Frontend (Next.js)

First time only, if `frontend/` does not exist yet:

```bash
npx create-next-app@latest frontend --typescript --tailwind --app --src-dir
```

Run it:

```bash
cd frontend
npm install
npm run dev
```

Application: http://localhost:3000

## 6. CI (GitHub Actions)

The `.github/workflows/ci.yml` workflow runs on every pull request, push to `main`, and `workflow_dispatch`:

- **backend**: installs `backend/requirements.txt` on Python 3.12 and runs `python -m pytest -v -m "not postgres"` (SQLite).
- **postgres-integration**: runs `alembic upgrade head` and `python -m pytest -v -m postgres` against PostgreSQL 17.
- **frontend**: runs `npm ci`, `npm run lint`, `npx next typegen`, `npx tsc --noEmit`, and `npm run build` on Node 24.
- **semgrep**: runs `semgrep scan --config p/default --config p/python --config p/typescript --config p/dockerfile --error --metrics=off` and uploads `semgrep-report.json`.
- **trivy-fs** & **trivy-images**: scans the filesystem (`vuln,secret,misconfig`) and built Docker images (`--ignore-unfixed`, `--pull`) in report-only mode (`TRIVY_EXIT_CODE=0`).
- **zap-dast** (`main` / `workflow_dispatch`): starts the Compose stack with a temporary `SECRET_KEY`, runs ZAP API scan (`/openapi.json`) and baseline scan (`frontend:3000`) in report-only mode (`ZAP_FAIL_FLAG=-I`), uploads reports, and runs `docker compose down -v`.
- **load-tests** (`main` / `workflow_dispatch`): runs Locust (`loadtests/locustfile.py`) in headless mode (30 users, 2 minutes) against the Compose stack, enforcing `< 1%` failure rate and `p95 < 2000 ms`, and uploads HTML/CSV reports. See [loadtests/README.md](loadtests/README.md) for local and 1-vs-3 backend scaling instructions.

To enable blocking mode later, set `TRIVY_EXIT_CODE: "1"` and remove `-I` from `ZAP_FAIL_FLAG` in `.github/workflows/ci.yml`.

To reproduce locally:

```powershell
# Backend
cd backend
$env:DATABASE_URL="sqlite:///:memory:"
$env:SECRET_KEY="ci-only-dummy-secret-key-at-least-32-chars-long"
.\.venv\Scripts\python.exe -m pytest

# Frontend
cd frontend
npm ci
npm run lint
npm run build
npx tsc --noEmit
```

### `backend/Dockerfile`

```dockerfile
FROM python:3.12-slim
WORKDIR /code
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### `backend/.dockerignore`

```text
.venv
__pycache__
.env
tests
```

### `frontend/Dockerfile`

```dockerfile
FROM node:24-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

### `frontend/.dockerignore`

```text
node_modules
.next
.env*
```

### Build

```bash
docker build -t flowcare-backend ./backend
docker build -t flowcare-frontend ./frontend
docker images
```

## 6. Use the images

Replace the root `docker-compose.yml` with:

```yaml
services:
  db:
    image: postgres:17
    environment:
      POSTGRES_USER: flowcare
      POSTGRES_PASSWORD: flowcare_dev
      POSTGRES_DB: flowcare
    ports:
      - "5433:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U flowcare -d flowcare"]
      interval: 5s
      timeout: 5s
      retries: 10

  backend:
    build: ./backend
    image: flowcare-backend
    environment:
      DATABASE_URL: postgresql+psycopg://flowcare:flowcare_dev@db:5432/flowcare
    ports:
      - "8000:8000"
    depends_on:
      db:
        condition: service_healthy

  frontend:
    build: ./frontend
    image: flowcare-frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

volumes:
  pgdata:
```

Inside Docker, the backend reaches the database at `db:5432`, not `localhost:5433`.

Stop any local `uvicorn` or `npm run dev` first, then:

```bash
docker compose up --build -d
docker compose ps
```

## 7. Useful commands

| Action | Command |
|---|---|
| View logs | `docker compose logs -f backend` |
| Stop | `docker compose down` |
| Rebuild after code changes | `docker compose up --build -d` |
| Delete containers **and all database data** | `docker compose down -v` |