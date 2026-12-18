# MedProfile

A small internal health-tech web service: patient records, appointments, and **structured health reports**
built from lab, wearable, genetic and epigenetic data, with an optional **locally hosted LLM** summary.
All data in this repo is synthetic; the reference ranges are demo values, not medical advice.

Built as a portfolio project for a Junior Software Engineer role in health-tech.

![API docs (Swagger UI)](docs/api-docs.png)

## What it demonstrates

| Area | Where |
|---|---|
| REST API, Python | FastAPI + SQLAlchemy 2 (`app/`) |
| PostgreSQL / SQL | Postgres 16 in Compose; SQLite only for fast tests |
| Report built from a medical spec | `specs/reference_ranges.yaml` drives `app/reports.py`; the medical team edits YAML, not code |
| Access control + audit | JWT login, roles `admin` / `clinician` / `viewer`, every read/write/failed login in `audit_log` |
| Local LLM integration | `app/llm.py` calls Ollama on our own host; only the de-identified report is sent; falls back to a deterministic summary if the model is down |
| Docker + reverse proxy + HTTPS | `Dockerfile`, `docker-compose.yml`, `deploy/Caddyfile`; only Caddy publishes ports |
| Linux ops | `scripts/backup.sh`, `scripts/restore.sh`, `scripts/harden-host.sh`, `docs/RUNBOOK.md` |
| Tests | `pytest`: report logic, API role matrix, LLM fallback (mocked HTTP) |

## Run the tests

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -q
```

## Run locally (SQLite, no Docker)

```bash
NEW_USER_PASSWORD='a-long-password' python -m app.cli create-user doc clinician
uvicorn app.main:app --reload      # docs at http://localhost:8000/docs
```

## Deploy (Docker Compose)

```bash
cp .env.example .env               # set POSTGRES_PASSWORD, DATABASE_URL and a 32+ char JWT_SECRET
docker compose up -d --build
docker compose exec api python -m app.cli create-user admin admin
```

The API refuses to start on a real database with a default or short `JWT_SECRET`.

### Local LLM (optional)

```bash
curl -fsSL https://ollama.com/install.sh | sh && ollama pull llama3.2:3b
# in .env: LLM_BACKEND=ollama
```

Ollama listens on the host only; the firewall script does not open port 11434.

## Design notes

- **Privacy:** reports contain age and sex, never the patient name, so that is all the LLM ever sees.
- **Honesty about AI output:** the prompt forbids diagnosis; the structured `flags` come from code, the LLM text is only a summary next to them.
- **Not production-ready:** no refresh tokens, rate limiting, field-level encryption or DB migrations (Alembic). Listed in `docs/RUNBOOK.md` under "Next steps".
