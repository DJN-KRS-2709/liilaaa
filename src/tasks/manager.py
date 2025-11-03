"""Task manager for CRUD operations."""

from datetime import datetime, timedelta
from typing import List, Optional
import pytz

from src.config import config
from src.storage.database import db
from src.storage.models import Task, TaskStatus, TaskPriority, User
from src.planner.prioritizer import Prioritizer


class TaskManager:
    """Manager for task operations."""

    def __init__(self, user_email: str = None):
        """Initialize task manager.

        Args:
            user_email: User email (default: config.USER_EMAIL)
        """
        self.user_email = user_email or config.USER_EMAIL
        self.timezone = config.TIMEZONE
        self.prioritizer = Prioritizer()

    def _get_or_create_user(self, session) -> User:
        """Get or create user.

        Args:
            session: Database session

        Returns:
            User object
        """
        user = session.query(User).filter_by(email=self.user_email).first()
        if not user:
            user = User(
                email=self.user_email,
                timezone=str(self.timezone)
            )
            session.add(user)
            session.flush()
        return user

    def add_task(
        self,
        title: str,
        notes: Optional[str] = None,
        due_at: Optional[datetime] = None,
        priority: TaskPriority = TaskPriority.MEDIUM,
        source: str = "cli"
    ) -> Task:
        """Add a new task.

        Args:
            title: Task title
            notes: Task notes/description
            due_at: Due date/time
            priority: Task priority
            source: Source of task creation

        Returns:
            Created Task object
        """
        with db.get_session() as session:
            user = self._get_or_create_user(session)

            task = Task(
                user_id=user.id,
                title=title,
                notes=notes,
                due_at=due_at,
                priority=priority,
                status=TaskStatus.PENDING,
                source=source
            )

            session.add(task)
            session.flush()

            # Calculate importance score
            task.importance_score = self.prioritizer.score_task(task)
            
            # Store ID before session ends
            task_id = task.id
            task_title = task.title
            
            # Refresh to ensure all attributes are loaded
            session.refresh(task)

            print(f"✅ Task created: {task_title} (ID: {task_id})")
            return task

    def get_task(self, task_id: int) -> Optional[Task]:
        """Get a task by ID.

        Args:
            task_id: Task ID

        Returns:
            Task object or None
        """
        with db.get_session() as session:
            task = session.query(Task).filter_by(id=task_id).first()
            if task:
                # Detach from session
                session.expunge(task)
            return task

    def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        include_completed: bool = False
    ) -> List[Task]:
        """List tasks.

        Args:
            status: Filter by status (None = all pending/in-progress)
            include_completed: Include completed tasks

        Returns:
            List of Task objects
        """
        with db.get_session() as session:
            user = self._get_or_create_user(session)

            query = session.query(Task).filter_by(user_id=user.id)

            if status:
                query = query.filter_by(status=status)
            elif not include_completed:
                query = query.filter(
                    Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS])
                )

            tasks = query.order_by(Task.due_at.asc().nullslast(), Task.created_at.desc()).all()

            # Detach from session
            for task in tasks:
                session.expunge(task)

            return tasks

    def list_today_tasks(self) -> List[Task]:
        """List tasks due today or overdue.

        Returns:
            List of Task objects
        """
        now = datetime.now(self.timezone)
        today_end = now.replace(hour=23, minute=59, second=59, microsecond=999999)

        with db.get_session() as session:
            user = self._get_or_create_user(session)

            tasks = session.query(Task).filter(
                Task.user_id == user.id,
                Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS]),
                Task.due_at <= today_end
            ).order_by(Task.due_at.asc().nullslast()).all()

            # Detach from session
            for task in tasks:
                session.expunge(task)

            return tasks

    def list_this_week_tasks(self) -> List[Task]:
        """List tasks due this week.

        Returns:
            List of Task objects
        """
        now = datetime.now(self.timezone)
        week_end = now + timedelta(days=7)

        with db.get_session() as session:
            user = self._get_or_create_user(session)

            tasks = session.query(Task).filter(
                Task.user_id == user.id,
                Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS]),
                Task.due_at <= week_end
            ).order_by(Task.due_at.asc().nullslast()).all()

            # Detach from session
            for task in tasks:
                session.expunge(task)

            return tasks

    def update_task(
        self,
        task_id: int,
        title: Optional[str] = None,
        notes: Optional[str] = None,
        due_at: Optional[datetime] = None,
        priority: Optional[TaskPriority] = None,
        status: Optional[TaskStatus] = None
    ) -> Optional[Task]:
        """Update a task.

        Args:
            task_id: Task ID
            title: New title
            notes: New notes
            due_at: New due date
            priority: New priority
            status: New status

        Returns:
            Updated Task object or None
        """
        with db.get_session() as session:
            task = session.query(Task).filter_by(id=task_id).first()

            if not task:
                print(f"❌ Task {task_id} not found")
                return None

            if title is not None:
                task.title = title
            if notes is not None:
                task.notes = notes
            if due_at is not None:
                task.due_at = due_at
            if priority is not None:
                task.priority = priority
            if status is not None:
                task.status = status
                if status == TaskStatus.COMPLETED:
                    task.completed_at = datetime.now(self.timezone)

            # Recalculate importance score
            task.importance_score = self.prioritizer.score_task(task)

            session.flush()
            print(f"✅ Task updated: {task.title}")

            # Detach from session
            session.expunge(task)
            return task

    def mark_done(self, task_id: int) -> bool:
        """Mark a task as completed.

        Args:
            task_id: Task ID

        Returns:
            True if successful
        """
        task = self.update_task(task_id, status=TaskStatus.COMPLETED)
        return task is not None

    def mark_in_progress(self, task_id: int) -> bool:
        """Mark a task as in progress.

        Args:
            task_id: Task ID

        Returns:
            True if successful
        """
        task = self.update_task(task_id, status=TaskStatus.IN_PROGRESS)
        return task is not None

    def delete_task(self, task_id: int) -> bool:
        """Delete a task.

        Args:
            task_id: Task ID

        Returns:
            True if successful
        """
        with db.get_session() as session:
            task = session.query(Task).filter_by(id=task_id).first()

            if not task:
                print(f"❌ Task {task_id} not found")
                return False

            session.delete(task)
            print(f"✅ Task deleted: {task.title}")
            return True

    def get_prioritized_tasks(self, limit: int = 10) -> List[dict]:
        """Get prioritized list of tasks.

        Args:
            limit: Maximum number of tasks

        Returns:
            List of dicts with task and score
        """
        tasks = self.list_tasks()
        return self.prioritizer.rank_tasks(tasks, limit=limit)

