"""Prioritization engine for tasks and emails."""

from datetime import datetime, timedelta
from typing import List, Dict, Any
import pytz

from src.config import config
from src.storage.models import Task, TaskStatus
from src.connectors.email import EmailMessage
from src.connectors.calendar import CalendarEvent


class Prioritizer:
    """Prioritization engine for tasks, emails, and events."""

    def __init__(self):
        """Initialize prioritizer with config settings."""
        self.vip_senders = [s.strip().lower() for s in config.VIP_SENDERS]
        self.important_keywords = [k.strip().lower() for k in config.IMPORTANT_KEYWORDS]
        self.timezone = config.TIMEZONE

    def score_task(self, task: Task) -> float:
        """Calculate priority score for a task.

        Higher score = higher priority

        Scoring factors:
        - Due date proximity (0-50 points)
        - Explicit priority (0-30 points)
        - Overdue penalty (+50 points)
        - No due date penalty (-20 points)

        Args:
            task: Task object

        Returns:
            Priority score (0-100+)
        """
        score = 0.0
        now = datetime.now(self.timezone)

        # Priority level base score
        priority_scores = {
            'URGENT': 30,
            'HIGH': 20,
            'MEDIUM': 10,
            'LOW': 5
        }
        score += priority_scores.get(task.priority.name, 10)

        # Due date scoring
        if task.due_at:
            # Make due_at timezone-aware if needed
            due_at = task.due_at
            if due_at.tzinfo is None:
                due_at = self.timezone.localize(due_at)

            time_diff = (due_at - now).total_seconds()
            hours_until_due = time_diff / 3600

            if hours_until_due < 0:
                # Overdue - highest priority
                score += 50 + min(abs(hours_until_due), 50)
            elif hours_until_due <= 24:
                # Due within 24 hours
                score += 40
            elif hours_until_due <= 48:
                # Due within 48 hours
                score += 30
            elif hours_until_due <= 168:  # 7 days
                # Due this week
                score += 20
            else:
                # Due later
                score += 10
        else:
            # No due date - lower priority
            score -= 20

        return max(0, score)

    def score_email(self, email: EmailMessage) -> float:
        """Calculate priority score for an email.

        Higher score = higher priority

        Scoring factors:
        - VIP sender (+40 points)
        - Important keywords in subject (+30 points)
        - Unread (+20 points)
        - Starred/flagged (+25 points)
        - Recent (<6 hours) (+10 points)

        Args:
            email: EmailMessage object

        Returns:
            Priority score (0-100+)
        """
        score = 0.0
        now = datetime.now(self.timezone)

        # VIP sender
        sender_lower = email.sender.lower()
        if any(vip in sender_lower for vip in self.vip_senders):
            score += 40

        # Important keywords in subject
        subject_lower = email.subject.lower()
        keyword_matches = sum(1 for keyword in self.important_keywords if keyword in subject_lower)
        score += min(keyword_matches * 15, 30)

        # Unread
        if not email.is_read:
            score += 20

        # Starred/flagged
        if email.is_starred:
            score += 25

        # Recency
        received_at = email.received_at
        if received_at.tzinfo is None:
            received_at = self.timezone.localize(received_at)

        hours_ago = (now - received_at).total_seconds() / 3600
        if hours_ago <= 6:
            score += 10
        elif hours_ago <= 12:
            score += 5

        return score

    def rank_tasks(self, tasks: List[Task], limit: int = None) -> List[Dict[str, Any]]:
        """Rank tasks by priority score.

        Args:
            tasks: List of Task objects
            limit: Maximum number of tasks to return

        Returns:
            List of dicts with task and score, sorted by priority
        """
        ranked = []

        for task in tasks:
            if task.status in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]:
                score = self.score_task(task)
                ranked.append({
                    'task': task,
                    'score': score,
                })

        # Sort by score (descending)
        ranked.sort(key=lambda x: x['score'], reverse=True)

        if limit:
            ranked = ranked[:limit]

        return ranked

    def rank_emails(self, emails: List[EmailMessage], limit: int = None) -> List[Dict[str, Any]]:
        """Rank emails by priority score.

        Args:
            emails: List of EmailMessage objects
            limit: Maximum number of emails to return

        Returns:
            List of dicts with email and score, sorted by priority
        """
        ranked = []

        for email in emails:
            score = self.score_email(email)
            ranked.append({
                'email': email,
                'score': score,
            })

        # Sort by score (descending)
        ranked.sort(key=lambda x: x['score'], reverse=True)

        if limit:
            ranked = ranked[:limit]

        return ranked

    def suggest_focus_block(
        self,
        events: List[CalendarEvent],
        preferred_duration: int = 120,
        work_hours_start: int = 9,
        work_hours_end: int = 18,
    ) -> Dict[str, Any]:
        """Suggest a focus block time slot.

        Finds the longest gap between calendar events during work hours.

        Args:
            events: List of CalendarEvent objects for today
            preferred_duration: Desired duration in minutes
            work_hours_start: Work day start hour (24h format)
            work_hours_end: Work day end hour (24h format)

        Returns:
            Dict with suggested start time, end time, and duration
        """
        now = datetime.now(self.timezone)
        work_start = now.replace(hour=work_hours_start, minute=0, second=0, microsecond=0)
        work_end = now.replace(hour=work_hours_end, minute=0, second=0, microsecond=0)

        # Filter events to today's work hours only
        relevant_events = [
            e for e in events
            if not e.is_all_day and e.starts_at >= now and e.ends_at <= work_end
        ]

        # Sort by start time
        relevant_events.sort(key=lambda e: e.starts_at)

        # Find gaps
        gaps = []
        current_time = max(now, work_start)

        for event in relevant_events:
            if event.starts_at > current_time:
                gap_duration = (event.starts_at - current_time).total_seconds() / 60
                if gap_duration >= 30:  # Minimum 30 min gap
                    gaps.append({
                        'start': current_time,
                        'end': event.starts_at,
                        'duration': int(gap_duration)
                    })
            current_time = max(current_time, event.ends_at)

        # Check gap after last event
        if current_time < work_end:
            gap_duration = (work_end - current_time).total_seconds() / 60
            if gap_duration >= 30:
                gaps.append({
                    'start': current_time,
                    'end': work_end,
                    'duration': int(gap_duration)
                })

        if not gaps:
            return {
                'available': False,
                'message': 'No available time slots today'
            }

        # Find best gap (closest to preferred duration, but prefer longer)
        best_gap = max(gaps, key=lambda g: g['duration'])

        # Adjust to preferred duration if gap is longer
        if best_gap['duration'] > preferred_duration:
            suggested_end = best_gap['start'] + timedelta(minutes=preferred_duration)
            best_gap['end'] = suggested_end
            best_gap['duration'] = preferred_duration

        return {
            'available': True,
            'start': best_gap['start'],
            'end': best_gap['end'],
            'duration': best_gap['duration'],
            'formatted_start': best_gap['start'].strftime('%H:%M'),
            'formatted_end': best_gap['end'].strftime('%H:%M'),
        }

    def get_next_action(
        self,
        tasks: List[Task],
        events: List[CalendarEvent],
        time_available: int = 60
    ) -> Dict[str, Any]:
        """Get next recommended action based on time available and upcoming events.

        Args:
            tasks: List of pending tasks
            events: Upcoming events today
            time_available: Minutes available right now

        Returns:
            Dict with recommended action
        """
        now = datetime.now(self.timezone)

        # Find next event
        upcoming_events = [e for e in events if e.starts_at > now]
        upcoming_events.sort(key=lambda e: e.starts_at)

        next_event = upcoming_events[0] if upcoming_events else None
        minutes_until_next = None

        if next_event:
            minutes_until_next = int((next_event.starts_at - now).total_seconds() / 60)
            time_available = min(time_available, minutes_until_next - 5)  # Buffer before event

        # Rank tasks
        ranked_tasks = self.rank_tasks(tasks, limit=5)

        if not ranked_tasks:
            return {
                'action': 'relax',
                'message': 'No pending tasks. Time to take a break!',
                'next_event': next_event,
                'minutes_until_next': minutes_until_next
            }

        # Find task that fits time available
        suitable_task = ranked_tasks[0]['task']  # Default to highest priority

        return {
            'action': 'task',
            'task': suitable_task,
            'message': f"Work on: {suitable_task.title}",
            'time_available': time_available,
            'next_event': next_event,
            'minutes_until_next': minutes_until_next,
            'other_priorities': [r['task'] for r in ranked_tasks[1:3]]
        }



