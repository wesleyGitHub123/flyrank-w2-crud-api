import fastapi, sqlite3
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

class NewTask(BaseModel):
    title: str | None = None
    description: str | None = None
    
class TaskUpdate(BaseModel):
    done: bool | None = None
    title: str | None = None

conn = sqlite3.connect("tasks.db")
conn.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, title TEXT NOT NULL, description TEXT, done BOOLEAN NOT NULL DEFAULT 0)")
count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
if count == 0:
    conn.execute("INSERT INTO tasks ( title, done) VALUES (?,?)", ("Task 1", 0))
    conn.execute("INSERT INTO tasks ( title, done) VALUES (?,?)", ("Task 2", 0))
    conn.execute("INSERT INTO tasks ( title, done) VALUES (?,?)", ("Task 3", 0))
conn.commit()
conn.close()

app = fastapi.FastAPI()
def get_conn():
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row
    return conn


tasks = [
    {"id": 1, "title": "Task 1", "description": "This is task 1", "done": False},
    {"id": 2, "title": "Task 2", "description": "This is task 2", "done": True},
    {"id": 3, "title": "Task 3", "description": "This is task 3", "done": False},]

@app.get("/", summary="Server name and version")
def read_root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}

@app.get("/health",summary="Check health")
def read_health():
    return {"status": "ok"}

@app.get("/tasks", summary="List all tasks")
def get_tasks():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM tasks").fetchall()
    conn.close()
    return [{"id": r["id"], "title": r["title"], "description": r["description"], "done": bool(r["done"])} for r in rows]


@app.get("/tasks/{id}", summary="Get one task by id")

def get_task(id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (id,)).fetchone()
    conn.close()
    if row is None:
        return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})
    return {"id": row["id"], "title": row["title"], "description": row["description"], "done": bool(row["done"])}



@app.post("/tasks", status_code=201, summary="Create a task")
def create_task(task: NewTask):

    if not task.title or not task.title.strip():
        return JSONResponse(status_code=400, content={"error": "Please add a valid title"})

    conn = get_conn()
    cur = conn.execute("INSERT INTO tasks (title, description, done) VALUES  (?, ?, ?)", (task.title, task.description, False))
    new_id = cur.lastrowid
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (new_id,)).fetchone()
    conn.commit()
    conn.close()


   
    return {"id": row["id"], "title": row["title"], "description": row["description"], "done": bool(row["done"])}


@app.put("/tasks/{id}", summary="Update a task's title and/or done")
def update_task(id: int, task_update:TaskUpdate):
    if (task_update.title is None and task_update.done is None) or (task_update.title is not  None and not task_update.title.strip()):
        return JSONResponse(status_code=400, content = {"error": "Task isn't valid"})

    for task in tasks:
        if task["id"] == id:
            if task_update.done is not None:
                task["done"] = task_update.done
            if task_update.title:
                task["title"] = task_update.title
            return task
            
    return JSONResponse(status_code=404, content = {"error": "Id isn't valid"})

@app.delete("/tasks/{id}", status_code=204, summary="Delete a task")
def delete_task(id: int):
    for task in tasks:
        if task["id"] == id:
            tasks.remove(task)
            return Response(status_code=204)
    return JSONResponse(status_code=404, content = {"error": "Id isn't valid"})