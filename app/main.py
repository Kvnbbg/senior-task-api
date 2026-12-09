"""
FastAPI application entry point.
Thin controllers, dependency injection, strict response models.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from app.models import TaskCreate, TaskResponse, TaskStatus, TaskUpdate
from app.repositories.task_repository import InMemoryTaskRepository, TaskRepository
from app.services.task_service import TaskNotFoundError, TaskService

app = FastAPI(
    title="Senior Task API",
    description="Strictly typed, domain-driven task management service. Anti-vibe-coding architecture.",
    version="1.0.0",
)

# Singleton repository for the process (in real app: proper DI container or lifespan)
_repository: TaskRepository = InMemoryTaskRepository()


def get_task_service() -> TaskService:
    return TaskService(repository=_repository)


@app.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(
    payload: TaskCreate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    return service.create_task(payload)


@app.get("/tasks", response_model=List[TaskResponse])
def list_tasks(
    status: Optional[TaskStatus] = Query(None),
    service: TaskService = Depends(get_task_service),
) -> List[TaskResponse]:
    return service.list_tasks(status)


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    try:
        return service.get_task(task_id)
    except TaskNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: UUID,
    payload: TaskUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    try:
        return service.update_task(task_id, payload)
    except TaskNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
) -> None:
    try:
        service.delete_task(task_id)
    except TaskNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "architecture": "senior-rigor"}
