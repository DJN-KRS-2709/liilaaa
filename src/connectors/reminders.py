"""Apple Reminders connector via CalDAV."""

from datetime import datetime
from typing import List, Optional
from caldav import DAVClient
import caldav
import pytz

from src.config import config
from src.storage.models import Task, TaskStatus, TaskPriority


class ReminderItem:
    """Represents an Apple Reminder item."""

    def __init__(
        self,
        reminder_id: str,
        title: str,
        notes: Optional[str] = None,
        due_date: Optional[datetime] = None,
        completed: bool = False,
        priority: int = 0
    ):
        self.reminder_id = reminder_id
        self.title = title
        self.notes = notes
        self.due_date = due_date
        self.completed = completed
        self.priority = priority


class RemindersConnector:
    """Connector for Apple Reminders via CalDAV."""

    def __init__(self):
        """Initialize reminders connector with CalDAV settings."""
        self.username = config.CALDAV_USERNAME
        self.password = config.CALDAV_PASSWORD
        self.url = config.CALDAV_URL
        self.timezone = config.TIMEZONE
        self._client: Optional[DAVClient] = None
        self._principal = None

    def connect(self) -> DAVClient:
        """Connect to CalDAV server.

        Returns:
            DAVClient instance
        """
        try:
            self._client = DAVClient(
                url=self.url,
                username=self.username,
                password=self.password
            )
            self._principal = self._client.principal()
            print(f"✅ Connected to iCloud Reminders")
            return self._client
        except Exception as e:
            print(f"❌ Reminders connection failed: {e}")
            raise

    def get_reminder_lists(self) -> List:
        """Get all reminder lists (todo calendars).

        Returns:
            List of calendar objects that are todo lists
        """
        if not self._principal:
            self.connect()

        try:
            # Get all calendars
            calendars = self._principal.calendars()
            
            # Filter for todo/reminder lists (VTODO support)
            reminder_lists = []
            for cal in calendars:
                try:
                    # Check if calendar supports todos
                    # Reminders typically have 'tasks' or 'reminders' in the name
                    name = str(cal.name) if hasattr(cal, 'name') else str(cal)
                    if 'task' in name.lower() or 'reminder' in name.lower() or 'erinnerung' in name.lower():
                        reminder_lists.append(cal)
                except:
                    continue
            
            print(f"📋 Found {len(reminder_lists)} reminder list(s)")
            return reminder_lists

        except Exception as e:
            print(f"❌ Error fetching reminder lists: {e}")
            return []

    def fetch_reminders(self, list_name: Optional[str] = None) -> List[ReminderItem]:
        """Fetch reminders from iCloud.

        Args:
            list_name: Specific list to fetch from (optional)

        Returns:
            List of ReminderItem objects
        """
        if not self._principal:
            self.connect()

        reminders = []

        try:
            lists = self.get_reminder_lists()

            if not lists:
                print("⚠️  No reminder lists found")
                print("Note: Apple Reminders may use a different CalDAV structure")
                return reminders

            for reminder_list in lists:
                try:
                    # Try to fetch todos from this calendar
                    todos = reminder_list.todos()
                    
                    for todo in todos:
                        try:
                            reminder = self._parse_reminder(todo)
                            if reminder:
                                reminders.append(reminder)
                        except Exception as e:
                            print(f"⚠️  Error parsing reminder: {e}")
                            continue

                except Exception as e:
                    print(f"⚠️  Error fetching from list: {e}")
                    continue

            print(f"📋 Fetched {len(reminders)} reminder(s)")

        except Exception as e:
            print(f"❌ Error fetching reminders: {e}")

        return reminders

    def _parse_reminder(self, todo) -> Optional[ReminderItem]:
        """Parse a CalDAV todo into ReminderItem.

        Args:
            todo: CalDAV todo object

        Returns:
            ReminderItem or None
        """
        try:
            vtodo = todo.vobject_instance.vtodo

            # Extract fields
            reminder_id = str(vtodo.uid.value) if hasattr(vtodo, 'uid') else None
            title = str(vtodo.summary.value) if hasattr(vtodo, 'summary') else "(No Title)"
            
            # Notes/description
            notes = str(vtodo.description.value) if hasattr(vtodo, 'description') else None
            
            # Due date
            due_date = None
            if hasattr(vtodo, 'due'):
                due_val = vtodo.due.value
                if isinstance(due_val, datetime):
                    due_date = due_val
                    if due_date.tzinfo is None:
                        due_date = self.timezone.localize(due_date)
            
            # Completion status
            completed = False
            if hasattr(vtodo, 'status'):
                status = str(vtodo.status.value).upper()
                completed = status == 'COMPLETED'
            
            # Priority (1-9, where 1 is highest)
            priority = 0
            if hasattr(vtodo, 'priority'):
                try:
                    priority = int(vtodo.priority.value)
                except:
                    priority = 0

            return ReminderItem(
                reminder_id=reminder_id,
                title=title,
                notes=notes,
                due_date=due_date,
                completed=completed,
                priority=priority
            )

        except Exception as e:
            print(f"⚠️  Error parsing reminder: {e}")
            return None

    def test_connection(self) -> dict:
        """Test Reminders connection.

        Returns:
            Dict with test results
        """
        results = {
            'success': False,
            'error': None,
            'lists': [],
            'reminders_count': 0
        }

        try:
            self.connect()
            lists = self.get_reminder_lists()
            results['success'] = True
            results['lists'] = [str(l.name) if hasattr(l, 'name') else str(l) for l in lists]
            
            # Try fetching reminders
            reminders = self.fetch_reminders()
            results['reminders_count'] = len(reminders)

        except Exception as e:
            results['error'] = str(e)

        return results


