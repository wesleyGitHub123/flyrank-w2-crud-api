import fastapi
from fastapi.responses import JSONResponse
from pydantic import BaseModel

class NewTask(BaseModel):
    title: str | None = None
    description: str | None = None
    

app = fastapi.FastAPI()

tasks = [
    {"id": 1, "title": "Task 1", "description": "This is task 1", "done": False},
    {"id": 2, "title": "Task 2", "description": "This is task 2", "done": True},
    {"id": 3, "title": "Task 3", "description": "This is task 3", "done": False},]

@app.get("/")
def read_root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}

@app.get("/health")
def read_health():
    return {"status": "ok"}

@app.get("/tasks")
def get_tasks():
    return tasks

@app.get("/tasks/{id}")
def get_task(id: int):
    for task in tasks:
        if task["id"] == id:
            return task
    return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})


@app.post("/tasks", status_code=201)
def create_task(task: NewTask):

    if not task.title or not task.title.strip():
        return JSONResponse(status_code=400, content={"error": "Please add a valid title"})

    
    new_task = {"id": (max(task["id"] for task in tasks) + 1), "title": task.title, "description" : task.description, "done": False}

    tasks.append(new_task)

    return new_task


