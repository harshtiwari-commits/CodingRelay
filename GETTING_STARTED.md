# Getting started — pythonBE on your Windows machine

Local dev only. No Docker. The database is **PostgreSQL**.
All commands are **Windows PowerShell**.

## What's in this folder

| Path | What it is |
|---|---|
| `app/main.py` | App entrypoint |
| `app/core/` | Settings, database, auth, responses |
| `app/models/` | Database tables (SQLAlchemy) |
| `app/schemas/` | Request/response models (Pydantic) |
| `app/services/` | Business logic |
| `app/routers/` | API routes + the `/admin` route |
| `app/static/` | Built admin portal, served at `/admin` |
| `requirements.txt` | Python packages |
| `.env.example` | Settings template → copy to `.env` |

Participant website: sibling folder `..\frontend` (Next.js) — no changes needed.

## 1. Prerequisites

- **Python 3.11+** (`python --version`) — tick "Add python.exe to PATH" when installing
- **PostgreSQL** — installer from postgresql.org (remember the postgres superuser password)
- **Node.js 18+** — only if you also run the participant site

## 2. Create the database (once)

```powershell
& "C:\Program Files\PostgreSQL\17\bin\createdb.exe" -U postgres coding_relay
```

(Type the postgres password when asked. Adjust the version folder `17` if yours differs.)

## 3. Install Python dependencies

```powershell
cd C:\Users\HARSH TIWARI\Downloads\yantra\pythonBE
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks scripts: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

Every new PowerShell window: `cd` into the folder and run `.\.venv\Scripts\Activate.ps1` again.

## 4. Configure `.env`

```powershell
Copy-Item .env.example .env
notepad .env
```

```env
ADMIN_PASSWORD=your-password-here
DATABASE_URL=postgres://postgres:YOUR_PG_PASSWORD@localhost:5432/coding_relay?sslmode=disable
```

## 5. Run the backend

```powershell
python -m app.main
# or: uvicorn app.main:app --host 0.0.0.0 --port 8080
```

- API: `http://localhost:8080` (docs at `http://localhost:8080/docs`)
- **Admin portal: `http://localhost:8080/admin`** — log in with `ADMIN_PASSWORD`
- Stop with `Ctrl+C`

## 6. Run the participant frontend (optional, second window)

```powershell
cd C:\Users\HARSH TIWARI\Downloads\yantra\frontend
npm install        # first time only
npm run dev
```

Open **http://localhost:3000** (it forwards `/api/*` to the backend on `:8080`).

## 7. Try an event

`/admin` → *Load sample questions* → *Create team* → *Timer → Start event* →
open `http://localhost:3000/participant1` in another tab → *Add points* as
teams finish → watch the *Leaderboard*.

## Common changes

| You want to… | Do this (PowerShell) |
|---|---|
| Change admin password | Edit `ADMIN_PASSWORD` in `.env`, restart backend (logs everyone out) |
| Point at another database | Edit `DATABASE_URL` in `.env`, restart |
| Change the port | `PORT=8090` in `.env` (+ `BACKEND_URL=http://localhost:8090` in `frontend\.env`) |
| Wipe all data | Stop backend, drop/recreate the db: `& "C:\Program Files\PostgreSQL\17\bin\dropdb.exe" -U postgres coding_relay` then `createdb` again, restart |
| Edit backend code | Edit `app\...`, restart with `python -m app.main` |
| Edit admin portal | Edit `..\backend\admin`, `npm run build` there, copy `out\` over `app\static\`, restart backend |

## Troubleshooting (one line each)

- `No module named 'greenlet'` → `pip install greenlet` (or reinstall: `pip install -r requirements.txt`)
- `ADMIN_PASSWORD must be set...` → set it in `.env` (min 8 chars)
- `connection refused` / password auth failed → check `DATABASE_URL` credentials and that PostgreSQL is running (Services → "postgresql-x64-17")
- `uvicorn`/`python` not recognized → activate the venv first (`\ .venv\Scripts\Activate.ps1`)
- Port 8080 busy → set `PORT=8090` in `.env`
- Frontend stuck on "not started" → start the timer in `/admin` first
