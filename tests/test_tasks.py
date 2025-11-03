"""Tests for task management."""

import pytest
from datetime import datetime, timedelta
from src.config import config
from src.storage.database import Database
from src.storage.models import User, Task, TaskStatus, TaskPriority
from src.tasks.manager import TaskManager


@pytest.fixture
def test_db():
    """Create a test database."""
    db = Database("sqlite:///:memory:")
    db.create_tables()
    yield db
    db.drop_tables()


@pytest.fixture
def task_manager(test_db, monkeypatch):
    """Create a task manager with test database."""
    monkeypatch.setattr('src.tasks.manager.db', test_db)
    return TaskManager(user_email="test@example.com")


def test_add_task(task_manager):
    """Test adding a task."""
    task = task_manager.add_task(
        title="Test task",
        notes="Test notes",
        priority=TaskPriority.HIGH
    )
    
    assert task.id is not None
    assert task.title == "Test task"
    assert task.notes == "Test notes"
    assert task.priority == TaskPriority.HIGH
    assert task.status == TaskStatus.PENDING


def test_list_tasks(task_manager):
    """Test listing tasks."""
    # Add some tasks
    task_manager.add_task("Task 1")
    task_manager.add_task("Task 2")
    task_manager.add_task("Task 3")
    
    tasks = task_manager.list_tasks()
    assert len(tasks) == 3


def test_mark_done(task_manager):
    """Test marking task as done."""
    task = task_manager.add_task("Complete me")
    
    success = task_manager.mark_done(task.id)
    assert success
    
    updated_task = task_manager.get_task(task.id)
    assert updated_task.status == TaskStatus.COMPLETED
    assert updated_task.completed_at is not None


def test_list_today_tasks(task_manager):
    """Test listing today's tasks."""
    now = datetime.now(config.TIMEZONE)
    today = now.replace(hour=15, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    
    # Add tasks with different due dates
    task_manager.add_task("Today task", due_at=today)
    task_manager.add_task("Tomorrow task", due_at=tomorrow)
    task_manager.add_task("No due date")
    
    today_tasks = task_manager.list_today_tasks()
    assert len(today_tasks) == 1
    assert today_tasks[0].title == "Today task"


def test_delete_task(task_manager):
    """Test deleting a task."""
    task = task_manager.add_task("Delete me")
    
    success = task_manager.delete_task(task.id)
    assert success
    
    deleted_task = task_manager.get_task(task.id)
    assert deleted_task is None



