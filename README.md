# Jobby

Job application tracker, standalone: no Docker and no Olympus needed.

- **Backend** (`backend/`) - FastAPI + SQLite. CRUD over applications and file-backed CV sources
  with PDF generation (WeasyPrint needs Pango/HarfBuzz system libraries).
- **Frontend** (`frontend/`) - Vue 3 + Vite + Tailwind: overview table with activity heat map,
  detail view, CV sources.
- **Chrome extension** (`extension/`) - captures a job posting from the current tab into Jobby.

## Run

```bash
cd backend  && uv sync && uv run alembic upgrade head && uv run uvicorn jobby.main:app --port 8002
cd frontend && pnpm install && pnpm dev        # http://localhost:5173
```

Data lives in `backend/data/jobby.sqlite3` (back this file up). Config is in `backend/.env`
(see `.env.example`); the frontend reads `frontend/.env`.

In the homelab it runs from systemd units (`~/homelab/systemd/jobby-*.service`); the frontend
service serves the built files, so run `pnpm build` after frontend changes.

## Develop

- API contract: `SPEC.md`; design: `DESIGN.md`.
- Tests: `cd backend && uv run pytest`
- Regenerate frontend API types after changing the API: `cd frontend && pnpm api:generate`
- Mock mode without a backend: `VITE_USE_MOCKS=true pnpm dev`
