# Task API

A CRUD API for a to-do list, built with FastAPI for the FlyRank Backend track. Week 2 built the API on an in-memory
list. Week 3 moved the storage to SQLite: the endpoints, request bodies and responses are unchanged, but tasks now
survive a server restart.

## Why SQLite

- It's one file (`tasks.db`). No database server to install, start or configure.
- Python ships with it (`import sqlite3`), so the project needs nothing extra.
- It writes to disk, so data survives restarts, which the in-memory list couldn't do.
- It's enough for one API on one machine. A shared, multi-server setup would need something like Postgres.

## Run it

Needs Python 3.10 or newer.

```bash
git clone https://github.com/wesleyGitHub123/flyrank-w2-crud-api.git
cd flyrank-w2-crud-api
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

Start Postgres in Docker (needs Docker Desktop running; the volume `taskdata` keeps the data):

```bash
docker run --name taskdb -e POSTGRES_PASSWORD=dev -e POSTGRES_DB=tasks -p 5432:5432 -v taskdata:/var/lib/postgresql/data -d postgres:17
```

Start the server:

```bash
fastapi dev main.py
```

It serves on http://localhost:8000. Interactive docs are at http://localhost:8000/docs.

## The database

- **File:** `tasks.db`, next to `main.py`. It's created automatically the first time the server starts. No setup
  step.
- **Table:** `tasks (id INTEGER PRIMARY KEY, title TEXT NOT NULL, description TEXT, done BOOLEAN NOT NULL DEFAULT 0)`,
  created on startup if it's missing.
- **Seed data:** on startup the server counts the rows, and inserts three example tasks only when the table is empty.
  Restarting doesn't duplicate them.
- **Not in git:** `tasks.db` is in `.gitignore`, so every clone starts with a fresh database. To reset your data,
  stop the server, delete `tasks.db` and start it again.
- SQLite stores `done` as `0`/`1`. The API converts it back to `false`/`true`, so responses look the same as in
  Week 2.
- Every query uses `?` placeholders. Client input is never pasted into the SQL text.

## Endpoints

| Method | Path | What it does | Status codes |
|---|---|---|---|
| GET | `/` | API name, version and resource list | 200 |
| GET | `/health` | Liveness check, returns `{"status": "ok"}` | 200 |
| GET | `/tasks` | List all tasks | 200 |
| GET | `/tasks/{id}` | Get one task | 200, 404 |
| POST | `/tasks` | Create a task from `{"title": "...", "description": "..."}` (description optional) | 201, 400, 422 |
| PUT | `/tasks/{id}` | Update `title` and/or `done` | 200, 400, 404, 422 |
| DELETE | `/tasks/{id}` | Delete a task, empty response body | 204, 404 |

A task looks like `{"id": 1, "title": "...", "description": "..." or null, "done": false}`.

- **400:** the title is missing, empty or only spaces, or a PUT body has nothing to update.
- **404:** no task has that id.
- **422:** a field has the wrong type (e.g. `"done": "banana"`). This one comes from FastAPI's own validation.

400 and 404 errors are JSON: `{"error": "<message>"}`.

SQLite assigns ids on create, and `done` starts as `false`. Clients can't set either.

## Example

```bash
curl -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title":"Buy milk"}'
```

```
HTTP/1.1 201 Created
date: Tue, 08 Dec 2026 00:37:52 GMT
server: uvicorn
content-length: 59
content-type: application/json

{"id":4,"title":"Buy milk","description":null,"done":false}
```

In Windows PowerShell 5.1, JSON quotes get stripped. Use `curl.exe --%` and escaped quotes instead:

```powershell
curl.exe --% -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\":\"Buy milk\"}"
```

## SQL by hand

I opened `tasks.db` in [DB Browser for SQLite](https://sqlitebrowser.org/) and ran queries directly against it. The
API reflects the changes on its next request, with no restart, because both read the same file.

`SELECT COUNT(*) FROM tasks;` returned 7, the same number of tasks my API listed.

![DB Browser for SQLite running queries against tasks.db](docs/db-browser.png)

## Swagger UI

![Swagger UI listing all seven endpoints](docs/swagger.jpg)
