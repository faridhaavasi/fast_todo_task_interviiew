
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.database import get_db
from app.tasks.models import Task as TaskModel
from app.tasks.schemas import (
    TaskResponseSchema,
    TaskCreateSchema,
    TaskUpdateSchema,
)


router = APIRouter(
    prefix="/todos",
    tags=["Todos"],
)


def get_task_or_404(task_id: int, db: Session):
    task = (
        db.query(TaskModel)
        .filter(TaskModel.id == task_id)
        .first()
    )

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return task


# Get all tasks with pagination and filters
@router.get(
    "/tasks",
    response_model=list[TaskResponseSchema],
    status_code=status.HTTP_200_OK,
)
def get_tasks(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    is_completed: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(TaskModel)

    if is_completed is not None:
        query = query.filter(
            TaskModel.is_completed == is_completed
        )

    tasks = (
        query
        .order_by(TaskModel.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return tasks


# Get a single task
@router.get(
    "/tasks/{task_id}",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_200_OK,
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
):
    return get_task_or_404(task_id, db)


# Create a new task
@router.post(
    "/tasks",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    request: TaskCreateSchema,
    db: Session = Depends(get_db),
):
    new_task = TaskModel(
        **request.model_dump()
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


# Update an existing task
@router.patch(
    "/tasks/{task_id}",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_200_OK,
)
def update_task(
    task_id: int,
    request: TaskUpdateSchema,
    db: Session = Depends(get_db),
):
    task = get_task_or_404(task_id, db)

    update_data = request.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    return task


# Delete a task
@router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_200_OK,
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
):
    task = get_task_or_404(task_id, db)

    db.delete(task)
    db.commit()

    return {
        "message": "Task deleted successfully"
    }
