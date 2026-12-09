"""
In-memory repository for Task domain.
Structured for easy swap to PostgreSQL (SQLAlchemy) later.
Interface is protocol-based for dependency inversion.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from uuid import UUID

from app.models import Task, TaskId, TaskStatus


class TaskRepository(ABC):
    @abstractmethod
    def save(self, task: Task) -> Task:
        ...

    @abstractmethod
    def get_by_id(self, task_id: UUID) -> Optional[Task]:
        ...

    @abstractmethod
    def list_all(self, status: Optional[TaskStatus] = None) -> List[Task]:
        ...

    @abstractmethod
    def delete(self, task_id: UUID) -> bool:
        ...


class InMemoryTaskRepository(TaskRepository):
    """Concrete in-memory implementation. Thread-safe enough for tests."""

    def __init__(self) -> None:
        self._store: Dict[UUID, Task] = {}

    def save(self, task: Task) -> Task:
        self._store[task.id.value] = task
        return task

    def get_by_id(self, task_id: UUID) -> Optional[Task]:
        return self._store.get(task_id)

    def list_all(self, status: Optional[TaskStatus] = None) -> List[Task]:
        tasks = list(self._store.values())
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        return sorted(tasks, key=lambda t: t.created_at, reverse=True)

    def delete(self, task_id: UUID) -> bool:
        return self._store.pop(task_id, None) is not None
