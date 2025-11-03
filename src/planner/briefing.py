"""Daily briefing generation."""

from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
import html2text

from src.config import config
from src.storage.models import Task, TaskStatus
from src.connectors.email import EmailMessage, EmailConnector
from src.connectors.calendar import CalendarEvent, CalendarConnector
from src.planner.prioritizer import Prioritizer


class BriefingGenerator:
    """Generate daily briefing content."""

    def __init__(self):
        """Initialize briefing generator."""
        self.timezone = config.TIMEZONE
        self.prioritizer = Prioritizer()
        self.template_dir = Path(__file__).parent.parent / "templates"
        self.jinja_env = Environment(loader=FileSystemLoader(str(self.template_dir)))

    def generate(
        self,
        tasks: List[Task],
        events: List[CalendarEvent],
        emails: List[EmailMessage],
    ) -> Dict[str, str]:
        """Generate daily briefing HTML and text.

        Args:
            tasks: List of Task objects
            events: List of CalendarEvent objects
            emails: List of EmailMessage objects

        Returns:
            Dict with 'html' and 'text' keys
        """
        now = datetime.now(self.timezone)
        today = now.date()

        # Rank tasks and emails
        ranked_tasks = self.prioritizer.rank_tasks(
            tasks,
            limit=config.MAX_BRIEFING_TASKS
        )
        ranked_emails = self.prioritizer.rank_emails(
            emails,
            limit=config.MAX_BRIEFING_EMAILS
        )

        # Get focus block suggestion
        focus_block = self.prioritizer.suggest_focus_block(events)

        # Separate tasks
        overdue_tasks = [r for r in ranked_tasks if r['task'].due_at and r['task'].due_at.date() < today]
        today_tasks = [r for r in ranked_tasks if r['task'].due_at and r['task'].due_at.date() == today]
        upcoming_tasks = [r for r in ranked_tasks if not r['task'].due_at or r['task'].due_at.date() > today]

        # Top 3 priorities (mix of overdue, today, and high-score tasks)
        top_priorities = ranked_tasks[:3]

        # Filter events for today
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        today_events = [e for e in events if today_start <= e.starts_at < today_end]
        today_events.sort(key=lambda e: e.starts_at)

        # Upcoming hours events
        upcoming_hours_end = now + timedelta(hours=config.CALENDAR_HOURS_AHEAD)
        upcoming_events = [e for e in today_events if now <= e.starts_at < upcoming_hours_end]

        # Template context
        context = {
            'date': today.strftime('%A, %B %d, %Y'),
            'now': now,
            'events_count': len(today_events),
            'priorities_count': len(top_priorities),
            'events': today_events,
            'upcoming_events': upcoming_events,
            'top_priorities': top_priorities,
            'overdue_tasks': overdue_tasks,
            'today_tasks': today_tasks,
            'upcoming_tasks': upcoming_tasks[:5],  # Limit to 5
            'emails': ranked_emails,
            'focus_block': focus_block,
            'config': config,
        }

        # Render HTML
        template = self.jinja_env.get_template('daily_briefing.html')
        html_content = template.render(**context)

        # Convert to plain text
        h = html2text.HTML2Text()
        h.ignore_links = False
        h.body_width = 0  # Don't wrap
        text_content = h.handle(html_content)

        return {
            'html': html_content,
            'text': text_content,
            'subject': f"Your plan for {today.strftime('%A, %b %d')} — {len(today_events)} events, {len(top_priorities)} priorities"
        }

    def send_briefing(
        self,
        to: str,
        tasks: List[Task],
        events: List[CalendarEvent],
        emails: List[EmailMessage],
    ) -> bool:
        """Generate and send daily briefing.

        Args:
            to: Recipient email address
            tasks: List of Task objects
            events: List of CalendarEvent objects
            emails: List of EmailMessage objects

        Returns:
            True if sent successfully
        """
        briefing = self.generate(tasks, events, emails)

        email_connector = EmailConnector()
        success = email_connector.send_email(
            to=to,
            subject=briefing['subject'],
            html_body=briefing['html'],
            text_body=briefing['text']
        )

        return success


def generate_and_send_briefing(user_email: Optional[str] = None) -> bool:
    """Generate and send daily briefing (convenience function).

    Args:
        user_email: Email address to send to (default: config.USER_EMAIL)

    Returns:
        True if sent successfully
    """
    from src.storage.database import db
    from src.storage.models import User, Task
    from src.tasks.manager import TaskManager

    user_email = user_email or config.USER_EMAIL

    if not user_email:
        print("❌ No user email configured")
        return False

    try:
        # Get or create user
        with db.get_session() as session:
            user = session.query(User).filter_by(email=user_email).first()
            if not user:
                user = User(email=user_email, timezone=str(config.TIMEZONE))
                session.add(user)
                session.flush()

            # Get pending tasks
            tasks = session.query(Task).filter_by(
                user_id=user.id,
                status=TaskStatus.PENDING
            ).all()

        # Fetch calendar events
        calendar_connector = CalendarConnector()
        events = calendar_connector.fetch_today_events()

        # Fetch recent emails
        email_connector = EmailConnector()
        emails = email_connector.fetch_recent_emails(hours=24, limit=20)

        # Generate and send briefing
        generator = BriefingGenerator()
        success = generator.send_briefing(user_email, tasks, events, emails)

        if success:
            print(f"✅ Daily briefing sent to {user_email}")
        else:
            print(f"❌ Failed to send daily briefing to {user_email}")

        return success

    except Exception as e:
        print(f"❌ Error generating briefing: {e}")
        import traceback
        traceback.print_exc()
        return False



