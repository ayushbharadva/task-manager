from typing import Annotated
from fastapi import FastAPI, Path, status, HTTPException
from pydantic import BaseModel, Field


class Task(BaseModel):
    id: int = Field(title="The ID of the task", gt=0)
    title: str = Field(title="The title of the task", max_length=70, min_length=1)
    description: str | None = Field(
        default=None, title="The description of task", max_length=500, min_length=1
    )
    completed: bool = False


class TaskList(BaseModel):
    tasks: list[Task]


app = FastAPI()

tasks: list[Task] = []


def find_task_index(task_id: int) -> int | None:
    for index, task in enumerate(tasks):
        if task.id == task_id:
            return index
    return None


@app.get("/")
def read_root():
    return {"message": "Welcome to Task Manager!"}


# GET
@app.get("/tasks")
def get_tasks() -> TaskList:
    return TaskList(tasks=tasks)


@app.get("/tasks/{task_id}")
def get_task(task_id: Annotated[int, Path(title="The ID of the task", gt=0)]):
    task_index = find_task_index(task_id)
    if task_index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found!"
        )
    return {"task": tasks[task_index]}


# POST
@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(task: Task):
    task_index = find_task_index(task.id)
    if task_index is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Task already exists!"
        )
    tasks.append(task)
    return {"message": "Task added successfully"}


# PUT
@app.put("/tasks/{task_id}", status_code=status.HTTP_200_OK)
def update_task(
    task_id: Annotated[int, Path(title="The ID of the task", gt=0)], updated_task: Task
):
    if task_id != updated_task.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID in URL and body don't match!",
        )
    task_index = find_task_index(task_id)
    if task_index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found!"
        )
    tasks[task_index] = updated_task
    return {"message": "Task updated successfully"}


# DELETE
@app.delete("/tasks/{task_id}", status_code=status.HTTP_200_OK)
def delete_task(task_id: Annotated[int, Path(title="The ID of the task", gt=0)]):
    task_index = find_task_index(task_id)
    if task_index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found!"
        )
    tasks.pop(task_index)
    return {"message": "Task deleted successfully"}
