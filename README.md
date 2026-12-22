# Task API

A CRUD API for a to-do list, built with FastAPI for the FlyRank Backend track. The same API has now run on three
kinds of storage:

| Assignment | Where tasks live |
|---|---|
| A1 | a Python list in memory (gone on restart) |
| A2 | a SQLite file, `tasks.db` |
| A3 (this version) | a PostgreSQL server running in Docker |

The endpoints, request bodies and responses are the same in all three. In this version the app and its database run
together in Docker, started with one command.

## Run it

Needs [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or another Docker engine) running. You don't
need Python or Postgres installed.

```bash
git clone https://github.com/wesleyGitHub123/flyrank-w2-crud-api.git
cd flyrank-w2-crud-api
cp .env.example .env            # Windows PowerShell: copy .env.example .env
docker compose up
```

The API serves on http://localhost:8000, and the interactive docs are at http://localhost:8000/docs. On the first
start, the database creates the `tasks` table and three example tasks.

Stop with Ctrl+C, then `docker compose down`. Your data stays in the `taskdata` volume. `docker compose down -v` also
deletes the volume, which means all tasks.

## Configuration

Settings come from environment variables, never from the code. `.env.example` lists them with placeholder values;
copy it to `.env` (git-ignored) and change the password if you like:

| Variable | Used by | Meaning |
|---|---|---|
| `POSTGRES_PASSWORD` | `compose.yaml` | Password for the database, used both to create it and by the API to connect |
| `DATABASE_URL` | only when running `main.py` directly, outside Docker | `postgres://user:password@host:port/db`. Compose builds its own with host `db` |

Inside Docker Compose the API reaches the database by its service name, `db`, not `localhost`: each container has its
own `localhost`.

## How it's built

| File | Role |
|---|---|
| `main.py` | The routes: validation, status codes. No SQL. |
| `repository.py` | Connects to PostgreSQL, runs `init.sql` at API startup, and implements CRUD |
| `init.sql` | Creates the tasks table if missing and inserts three example tasks when the table is empty |
| `Dockerfile` | Builds the API image (Python 3.12 slim, installs `requirements.txt`, runs `fastapi run`) |
| `compose.yaml` | Two services, `api` and `db` (`postgres:17`), plus the `taskdata` volume |
| `.env.example` | The variables to set, with placeholders |

- **Table:** `tasks (id SERIAL PRIMARY KEY, title TEXT, description TEXT, done BOOLEAN)`, created on startup if missing.
- **Seed:** three example tasks, inserted only when the table is empty. Restarts don't duplicate them.
- **Queries:** queries that take client input pass it as parameters using psycopg's `%s` placeholders.
- **Startup order:** the database has a health check (`pg_isready`), and the API waits for it to report healthy before
  starting. Without that, the API started while Postgres was still initializing and crashed on the first run.

**Honest note on "routes unchanged":** in A2 my routes ran their SQL directly. In this assignment I first moved every
database line out of `main.py` into `repository.py`, so the route functions did change once, to call the repository
instead. The URLs, request bodies, responses and status codes did not change. From now on, a storage swap touches only
`repository.py`.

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

400 and 404 errors are JSON: `{"error": "<message>"}`. Postgres assigns ids on create, and `done` starts as `false`.

## Example

A task created before a full `docker compose down` and `up`, still there afterwards:

```bash
curl -i http://localhost:8000/tasks/4
```

```
HTTP/1.1 200 OK
date: Fri, 18 Dec 2026 07:25:23 GMT
server: uvicorn
content-length: 70
content-type: application/json

{"id":4,"title":"survive the restart","description":null,"done":false}
```

In Windows PowerShell 5.1, JSON quotes in a request body get stripped. Use `curl.exe --%` and escaped quotes:

```powershell
curl.exe --% -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\":\"Buy milk\"}"
```

## Persistence: how I checked

1. `docker compose up` on a fresh volume: `GET /tasks` returned the three seeded tasks.
2. `POST /tasks` with `{"title": "survive the restart"}`: 201, id 4.
3. Ctrl+C, then `docker compose down`, which removes both containers.
4. `docker compose up` again: both containers were newly created, and `GET /tasks` still listed task 4.

The rows live in the named volume `taskdata`, outside the containers, so deleting and recreating the containers
doesn't touch them.

## The data in Postgres

`docker compose exec db psql -U postgres -d tasks -c "\dt" -c "SELECT * FROM tasks;"`

![psql inside the db container listing the tasks table and its rows](docs/postgres.png)

## Swagger UI

![Swagger UI listing all seven endpoints](docs/swagger.jpg)
