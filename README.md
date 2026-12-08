# Task API

A CRUD API for a to-do list, built with FastAPI for the FlyRank Backend track (Week 2). Tasks live in an in-memory
list: there is no database, so every restart resets the data to the three example tasks.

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

Start the server:

```bash
fastapi dev main.py
```

It serves on http://localhost:8000. Interactive docs are at http://localhost:8000/docs.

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

The server assigns ids (highest existing id + 1) and sets `done` to `false` on create. Clients can't set either.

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

## Swagger UI

![Swagger UI listing all seven endpoints](docs/swagger.jpg)
