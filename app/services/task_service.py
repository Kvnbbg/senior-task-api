"""
Task application service.
Orchestrates domain logic, enforces invariants, uses repository abstraction.
No direct HTTP or DB knowledge — pure business rules.
"""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from app.models import (
    Priority,
    Task,
    TaskCreate,
    TaskId,
    TaskResponse,
    TaskStatus,
    TaskUpdate,
)
from app.repositories.task_repository import TaskRepository


class TaskNotFoundError(Exception):
    def __init__(self, task_id: UUID) -> None:
        super().__init__(f"Task with id {task_id} not found")
        self.task_id = task_id


class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository

    def create_task(self, data: TaskCreate) -> TaskResponse:
        task = Task(
            id=TaskId(),
            title=data.title,
            description=data.description,
            priority=data.priority,
            due_date=data.due_date,
        )
        saved = self._repository.save(task)
        return TaskResponse.from_domain(saved)

    def get_task(self, task_id: UUID) -> TaskResponse:
        task = self._repository.get_by_id(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return TaskResponse.from_domain(task)

    def list_tasks(self, status: Optional[TaskStatus] = None) -> List[TaskResponse]:
        tasks = self._repository.list_all(status)
        return [TaskResponse.from_domain(t) for t in tasks]

    def update_task(self, task_id: UUID, data: TaskUpdate) -> TaskResponse:
        task = self._repository.get_by_id(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)

        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return TaskResponse.from_domain(task)

        # Apply updates with validation re-run via model copy
        updated = task.model_copy(update=update_data)
        updated.updated_at = datetime.utcnow()

        # Re-validate title if changed
        if "title" in update_data:
            if not updated.title.strip():
                raise ValueError("Title cannot be blank")

        saved = self._repository.save(updated)
        return TaskResponse.from_domain(saved)

    def delete_task(self, task_id: UUID) -> None:
        if not self._repository.delete(task_id):
            raise TaskNotFoundError(task_id)
