"""Tests for prioritization engine."""

import pytest
from datetime import datetime, timedelta
from src.config import config
from src.storage.models import Task, TaskStatus, TaskPriority
from src.connectors.email import EmailMessage
from src.planner.prioritizer import Prioritizer


@pytest.fixture
def prioritizer():
    """Create a prioritizer instance."""
    return Prioritizer()


def test_score_overdue_task(prioritizer):
    """Test scoring of overdue task."""
    now = datetime.now(config.TIMEZONE)
    yesterday = now - timedelta(days=1)
    
    task = Task(
        id=1,
        user_id=1,
        title="Overdue task",
        due_at=yesterday,
        priority=TaskPriority.MEDIUM,
        status=TaskStatus.PENDING
    )
    
    score = prioritizer.score_task(task)
    assert score > 50  # Overdue tasks get high scores


def test_score_urgent_task(prioritizer):
    """Test scoring of urgent task."""
    now = datetime.now(config.TIMEZONE)
    tomorrow = now + timedelta(days=1)
    
    task = Task(
        id=1,
        user_id=1,
        title="Urgent task",
        due_at=tomorrow,
        priority=TaskPriority.URGENT,
        status=TaskStatus.PENDING
    )
    
    score = prioritizer.score_task(task)
    assert score > 40  # Urgent tasks get high base score


def test_score_vip_email(prioritizer):
    """Test scoring of VIP sender email."""
    now = datetime.now(config.TIMEZONE)
    
    # Mock VIP sender
    if not prioritizer.vip_senders:
        prioritizer.vip_senders = ['vip@example.com']
    
    email = EmailMessage(
        message_id="123",
        subject="Important message",
        sender="vip@example.com",
        sender_name="VIP Person",
        recipients=["me@example.com"],
        body_preview="This is important",
        received_at=now,
        is_read=False,
        is_starred=False
    )
    
    score = prioritizer.score_email(email)
    assert score >= 40  # VIP senders get high scores


def test_score_unread_email(prioritizer):
    """Test scoring of unread email."""
    now = datetime.now(config.TIMEZONE)
    
    email = EmailMessage(
        message_id="123",
        subject="Test message",
        sender="sender@example.com",
        sender_name="Sender",
        recipients=["me@example.com"],
        body_preview="Test",
        received_at=now,
        is_read=False,
        is_starred=False
    )
    
    score = prioritizer.score_email(email)
    assert score >= 20  # Unread gets points


def test_rank_tasks(prioritizer):
    """Test ranking multiple tasks."""
    now = datetime.now(config.TIMEZONE)
    
    tasks = [
        Task(id=1, user_id=1, title="Low priority", due_at=now + timedelta(days=7), 
             priority=TaskPriority.LOW, status=TaskStatus.PENDING),
        Task(id=2, user_id=1, title="High priority", due_at=now + timedelta(hours=2), 
             priority=TaskPriority.HIGH, status=TaskStatus.PENDING),
        Task(id=3, user_id=1, title="Medium priority", due_at=now + timedelta(days=1), 
             priority=TaskPriority.MEDIUM, status=TaskStatus.PENDING),
    ]
    
    ranked = prioritizer.rank_tasks(tasks)
    
    assert len(ranked) == 3
    assert ranked[0]['task'].title == "High priority"  # Should be first



