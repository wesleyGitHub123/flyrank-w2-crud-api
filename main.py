import fastapi, repository
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

class NewTask(BaseModel):
    title: str | None = None
    description: str | None = None
    
class TaskUpdate(BaseModel):
    done: bool | None = None
    title: str | None = None

repository.init_db()

app = fastapi.FastAPI()

    
@app.get("/", summary="Server name and version")
def read_root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}

@app.get("/health",summary="Check health")
def read_health():
    return {"status": "ok"}

@app.get("/tasks", summary="List all tasks")
def get_tasks():
    return repository.get_all_tasks()


@app.get("/tasks/{id}", summary="Get one task by id")
def get_task(id: int):
    row = repository.get_task(id)
    if row is None:
        return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})
    return row



@app.post("/tasks", status_code=201, summary="Create a task")
def create_task(task: NewTask):
    if not task.title or not task.title.strip():
        return JSONResponse(status_code=400, content={"error": "Please add a valid title"})
    return repository.create_task(task.title, task.description)


@app.put("/tasks/{id}", summary="Update a task's title and/or done")
def update_task(id: int, task_update:TaskUpdate):
    if (task_update.title is None and task_update.done is None) or (task_update.title is not  None and not task_update.title.strip()):
        return JSONResponse(status_code=400, content = {"error": "Task isn't valid"})

    row = repository.update_task(id, task_update.title, task_update.done)

    if row is None:
        return JSONResponse(status_code=404, content = {"error": "Id isn't valid"}) 
    return row

@app.delete("/tasks/{id}", status_code=204, summary="Delete a task")
def delete_task(id: int):
    row = repository.delete_task(id)
    if row is None:
        return JSONResponse(status_code=404, content={"error": "Id isn't valid"})
    return Response(status_code=204)