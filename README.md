# Coding Relay backend (pythonBE)

The Coding Relay backend in **FastAPI (Python)** with a **PostgreSQL** database.
One server provides the REST API and the admin portal — same routes, JSON shapes
and behaviour as the Go version in `../backend`.

- `http://localhost:8080/admin` is the admin portal (built files in `app/static/`)
- everything else is the API used by the portal and by `../frontend`

## Layout

```
app/
  main.py            FastAPI app: CORS, exception handlers, /ping, / -> /admin
  core/
    config.py        settings (pydantic-settings, reads .env) + database URL
    database.py      async engine, session factory, startup migrations
    security.py      login tokens (HMAC, 24 h), admin dependency, login rate limiter
    responses.py     {"message","data","status"} response helpers
    errors.py        domain exceptions
  models/            SQLAlchemy tables: question, team, timer, setting
  schemas/           pydantic request/response models
  services/          timer / questions / teams business logic
  routers/           auth, teams, questions, leaderboard, admin (serves app/static)
  samples/questions.json
  static/            built admin portal, served at /admin (only needed for /admin;
                     the REST API works without these files)
```

## Run it locally (Windows)

1. Install **Python 3.11+** (tick "Add python.exe to PATH") and **PostgreSQL**
   (installer from postgresql.org). Create the database once:

   ```powershell
   & "C:\Program Files\PostgreSQL\17\bin\createdb.exe" -U postgres coding_relay
   ```

2. Set up the app:

   ```powershell
   cd C:\Users\<you>\Downloads\yantra\pythonBE
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   notepad .env
   ```

   In `.env` set `ADMIN_PASSWORD` and your database credentials, e.g.:

   ```env
   ADMIN_PASSWORD=my-secret-password
   DATABASE_URL=postgres://postgres:postgres@localhost:5432/coding_relay?sslmode=disable
   ```

3. Start it:

   ```powershell
   python -m app.main
   # or: uvicorn app.main:app --host 0.0.0.0 --port 8080
   ```

   Tables are created on first start. The server refuses to start without
   `ADMIN_PASSWORD` (min 8 characters).

4. Frontend (participant site), in a second PowerShell window:

   ```powershell
   cd ..\frontend
   npm install
   npm run dev          # http://localhost:3000, proxies /api/* to :8080
   ```

## Running an event

1. Log in at `http://localhost:8080/admin` with `ADMIN_PASSWORD`.
2. **Questions:** add at least one per difficulty, or load the samples.
3. **Create team:** add the teams.
4. **Timer:** start the event. Participants cannot enter before this.
5. **Add points:** record results as teams finish.
6. **Leaderboard:** updates every 5 seconds. Ties go to the team with more
   time remaining.

## API

Admin routes need `Authorization: Bearer <token>` from `POST /auth/login`
(valid 24 h, rate-limited).

| Method | Path | Access |
|---|---|---|
| POST | `/auth/login` `{"password": "..."}` | open (rate-limited) |
| GET | `/ping` | open |
| GET | `/leaderboard/getTimer` | open; 400 until a round is started |
| GET | `/questions/getQuestionsByDifficulty?difficulty=easy` | while the event runs; hidden test cases left out |
| GET | `/questions/:id/testCases` | while the event runs |
| POST | `/leaderboard/startTimer` `{"timer": 1.25}` (hours) | admin |
| PUT | `/leaderboard/adjustTimer` `{"minutes": 5}` | admin |
| DELETE | `/leaderboard/resetTimer` | admin |
| POST | `/leaderboard/addPoints/:id` `{"points": 1000}` | admin |
| PUT | `/leaderboard/modifyPoints/:id` `{"points": 0}` | admin |
| GET | `/teams/getAllTeams` | admin |
| POST / PUT | `/teams/createTeam`, `/teams/updateTeam` | admin |
| DELETE | `/teams/deleteTeam/:id` | admin |
| POST | `/questions/createQuestion`, `/questions/createTestCase`, `/questions/loadSamples` | admin |
| GET | `/questions/getAllTestCases` | admin |
| DELETE | `/questions/deleteQuestion/:id` | admin |

## Changing the admin portal

Its source is in `../backend/admin` (Next.js static export, basePath `/admin`).
After changing it, build it and copy `out\` over `app\static\`, then restart the
server. The copy in `app/static/` is already built.

Interactive API docs while running: `http://localhost:8080/docs`.
