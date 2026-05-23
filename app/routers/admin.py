from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import require_admin, get_storage

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])

@router.get("/stats")
def get_stats(storage = Depends(get_storage)):
    tasks = storage.get_all()
    todo = sum(1 for t in tasks if t["status"] == "todo")
    in_progress = sum(1 for t in tasks if t["status"] == "in_progress")
    done = sum(1 for t in tasks if t["status"] == "done")
    return {
        "total_tasks": len(tasks),
        "by_status": {
            "todo": todo,
            "in_progress": in_progress,
            "done": done
        }
    }

@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(task_id: int, storage = Depends(get_storage)):
    if not storage.get_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete_task(task_id)