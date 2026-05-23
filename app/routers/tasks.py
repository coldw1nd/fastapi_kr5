from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from app.schemas import TaskCreate, TaskOut, TaskUpdateStatus
from app.dependencies import get_current_user, get_storage

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("", response_model=TaskOut, status_code=201)
def create_task(task: TaskCreate, user: dict = Depends(get_current_user), storage = Depends(get_storage)):
    task_dict = task.model_dump()
    task_dict["owner_id"] = user["id"]
    return storage.add_task(task_dict)

@router.get("", response_model=List[TaskOut])
def get_tasks(
    status: Optional[str] = None,
    min_priority: Optional[int] = None,
    user: dict = Depends(get_current_user),
    storage = Depends(get_storage)
):
    tasks = [t for t in storage.get_all() if t["owner_id"] == user["id"]]
    if status:
        tasks = [t for t in tasks if t["status"] == status]
    if min_priority is not None:
        tasks = [t for t in tasks if t["priority"] >= min_priority]
    return tasks

@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int, user: dict = Depends(get_current_user), storage = Depends(get_storage)):
    task = storage.get_task(task_id)
    if not task or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(task_id: int, update_data: TaskUpdateStatus, user: dict = Depends(get_current_user), storage = Depends(get_storage)):
    task = storage.get_task(task_id)
    if not task or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    task["status"] = update_data.status
    return task

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, user: dict = Depends(get_current_user), storage = Depends(get_storage)):
    task = storage.get_task(task_id)
    if not task or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete_task(task_id)