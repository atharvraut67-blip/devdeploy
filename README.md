# devdeploy

A Flask notes API containerized with Docker on port 8000.

## Routes
- / - Welcome message
- /notes - Sample notes JSON
- /health - Health check

## Week 2: App + Database with Docker Compose

This milestone adds persistent PostgreSQL storage to the Flask notes app and runs both services together using Docker Compose.

### Services
- **`app`**: Python 3.12 + Flask API (`GET /notes`, `POST /notes`, `/health`) built from `Dockerfile`, connecting to PostgreSQL over the Compose network using the `db` hostname and startup connection retries.
- **`db`**: Official `postgres:16-alpine` image with a healthcheck (`pg_isready`) and a named `pgdata` volume so notes survive `docker compose down` and `docker compose up`.

### Setup & Commands
1. Copy `.env.example` to `.env` (`.env` is gitignored and never committed):
   ```bash
   cp .env.example .env
docker compose up --build -d
docker compose down
docker compose up -d
docker compose ps
docker compose logs --tail=30 app

git add README.md
git commit -m "Document Week 2 Docker Compose and PostgreSQL setup in README"
git push
