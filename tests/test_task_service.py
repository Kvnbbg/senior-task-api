"""
Unit tests for TaskService.
100% coverage of business logic. No commit without green suite.
"""

from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from app.models import Priority, TaskCreate, TaskStatus, TaskUpdate
from app.repositories.task_repository import InMemoryTaskRepository
from app.services.task_service import TaskNotFoundError, TaskService


@pytest.fixture
def repository() -> InMemoryTaskRepository:
    return InMemoryTaskRepository()


@pytest.fixture
def service(repository: InMemoryTaskRepository) -> TaskService:
    return TaskService(repository)


def test_create_task_success(service: TaskService) -> None:
    data = TaskCreate(
        title="  Implement senior architecture  ",
        description="Anti-vibe coding",
        priority=Priority.HIGH,
    )
    result = service.create_task(data)

    assert result.title == "Implement senior architecture"
    assert result.priority == Priority.HIGH
    assert result.status == TaskStatus.TODO
    assert result.description == "Anti-vibe coding"
    assert result.id is not None


def test_create_task_blank_title_rejected() -> None:
    with pytest.raises(ValueError):
        TaskCreate(title="   ")


def test_get_task_not_found(service: TaskService) -> None:
    with pytest.raises(TaskNotFoundError):
        service.get_task(uuid4())


def test_list_tasks_empty(service: TaskService) -> None:
    assert service.list_tasks() == []


def test_list_tasks_filtered_by_status(service: TaskService) -> None:
    service.create_task(TaskCreate(title="One", priority=Priority.LOW))
    t2 = service.create_task(TaskCreate(title="Two", priority=Priority.HIGH))
    # Update second to DONE
    service.update_task(t2.id, TaskUpdate(status=TaskStatus.DONE))

    all_tasks = service.list_tasks()
    assert len(all_tasks) == 2

    done = service.list_tasks(status=TaskStatus.DONE)
    assert len(done) == 1
    assert done[0].title == "Two"


def test_update_task_partial(service: TaskService) -> None:
    created = service.create_task(TaskCreate(title="Original"))
    updated = service.update_task(
        created.id,
        TaskUpdate(title="Updated title", priority=Priority.CRITICAL),
    )
    assert updated.title == "Updated title"
    assert updated.priority == Priority.CRITICAL
    assert updated.status == TaskStatus.TODO  # unchanged
    assert updated.updated_at > created.updated_at


def test_update_task_not_found(service: TaskService) -> None:
    with pytest.raises(TaskNotFoundError):
        service.update_task(uuid4(), TaskUpdate(title="Nope"))


def test_delete_task_success(service: TaskService) -> None:
    created = service.create_task(TaskCreate(title="To delete"))
    service.delete_task(created.id)
    with pytest.raises(TaskNotFoundError):
        service.get_task(created.id)


def test_delete_task_not_found(service: TaskService) -> None:
    with pytest.raises(TaskNotFoundError):
        service.delete_task(uuid4())


def test_update_blank_title_rejected(service: TaskService) -> None:
    created = service.create_task(TaskCreate(title="Valid"))
    with pytest.raises(ValueError):
        service.update_task(created.id, TaskUpdate(title="   "))
