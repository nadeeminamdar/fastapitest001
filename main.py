from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Task Manager API", version="1.0.0")


# 1. Define data models using Pydantic for automatic validation and serialization
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, examples=["Buy groceries"])
    description: str | None = Field(None, max_length=300)
    completed: bool = False


class Task(TaskCreate):
    id: int


# 2. In-memory database for demonstration
tasks_db: dict[int, Task] = {
    1: Task(id=1, title="Set up FastAPI", description="Install dependencies", completed=True),
    2: Task(id=2, title="Build endpoints", description="Add CRUD routes", completed=False),
}
next_id = 3


# 3. Define API routes
@app.get("/")
def read_root():
    return {"status": "online", "docs": "/docs"}


@app.get("/tasks", response_model=list[Task])
def list_tasks(completed: bool | None = None):
    """Retrieve all tasks, optionally filtered by completion status via query parameter."""
    if completed is None:
        return list(tasks_db.values())
    return [task for task in tasks_db.values() if task.completed == completed]


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    """Retrieve a single task by ID."""
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks_db[task_id]


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task_in: TaskCreate):
    """Create a new task."""
    global next_id
    new_task = Task(id=next_id, **task_in.model_dump())
    tasks_db[next_id] = new_task
    next_id += 1
    return new_task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    """Delete a task by ID."""
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks_db[task_id]
