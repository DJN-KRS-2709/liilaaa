"""Calendar connector for CalDAV (Apple Calendar/iCloud)."""

from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from caldav import DAVClient, Calendar
from caldav.lib.error import AuthorizationError, NotFoundError
import pytz

from src.config import config


class CalendarEvent:
    """Represents a calendar event."""

    def __init__(
        self,
        event_id: str,
        title: str,
        starts_at: datetime,
        ends_at: datetime,
        description: Optional[str] = None,
        location: Optional[str] = None,
        is_all_day: bool = False,
        is_recurring: bool = False,
        recurrence_rule: Optional[str] = None,
    ):
        self.event_id = event_id
        self.title = title
        self.starts_at = starts_at
        self.ends_at = ends_at
        self.description = description
        self.location = location
        self.is_all_day = is_all_day
        self.is_recurring = is_recurring
        self.recurrence_rule = recurrence_rule

    def __repr__(self):
        return f"<CalendarEvent(title='{self.title}', starts_at={self.starts_at})>"

    @property
    def duration_minutes(self) -> int:
        """Calculate event duration in minutes."""
        delta = self.ends_at - self.starts_at
        return int(delta.total_seconds() / 60)


class CalendarConnector:
    """Connector for CalDAV calendars (Apple/iCloud)."""

    def __init__(self):
        """Initialize calendar connector with config settings."""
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

        Raises:
            Exception: If connection fails
        """
        try:
            self._client = DAVClient(
                url=self.url,
                username=self.username,
                password=self.password
            )
            self._principal = self._client.principal()
            print(f"✅ Connected to CalDAV: {self.url}")
            return self._client
        except AuthorizationError as e:
            print(f"❌ CalDAV authorization failed: {e}")
            print("💡 Make sure you're using an app-specific password for iCloud")
            raise
        except Exception as e:
            print(f"❌ CalDAV connection failed: {e}")
            raise

    def get_calendars(self) -> List[Calendar]:
        """Get list of available calendars.

        Returns:
            List of Calendar objects
        """
        if not self._principal:
            self.connect()

        try:
            calendars = self._principal.calendars()
            print(f"📅 Found {len(calendars)} calendar(s)")
            return calendars
        except Exception as e:
            print(f"❌ Error fetching calendars: {e}")
            raise

    def fetch_events(
        self,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        calendar_name: Optional[str] = None,
    ) -> List[CalendarEvent]:
        """Fetch calendar events within a date range.

        Args:
            start: Start datetime (default: now)
            end: End datetime (default: 24 hours from start)
            calendar_name: Specific calendar name to fetch from (default: all)

        Returns:
            List of CalendarEvent objects
        """
        if not self._principal:
            self.connect()

        # Default to today's events
        if start is None:
            start = datetime.now(self.timezone).replace(hour=0, minute=0, second=0, microsecond=0)
        if end is None:
            end = start + timedelta(days=1)

        # Ensure timezone awareness
        if start.tzinfo is None:
            start = self.timezone.localize(start)
        if end.tzinfo is None:
            end = self.timezone.localize(end)

        events = []

        try:
            calendars = self.get_calendars()

            # Filter by calendar name if specified
            if calendar_name:
                calendars = [c for c in calendars if calendar_name in str(c.name)]

            for calendar in calendars:
                try:
                    # Search for events in date range
                    cal_events = calendar.date_search(start=start, end=end, expand=True)

                    for cal_event in cal_events:
                        try:
                            event = self._parse_event(cal_event)
                            if event:
                                events.append(event)
                        except Exception as e:
                            print(f"⚠️  Error parsing event: {e}")
                            continue

                except NotFoundError:
                    print(f"⚠️  Calendar not found or empty: {calendar}")
                    continue
                except Exception as e:
                    print(f"⚠️  Error fetching from calendar {calendar}: {e}")
                    continue

            print(f"📅 Fetched {len(events)} event(s) from {start.date()} to {end.date()}")

        except Exception as e:
            print(f"❌ Error fetching events: {e}")
            raise

        return sorted(events, key=lambda e: e.starts_at)

    def fetch_today_events(self, calendar_name: str = "Arbeit") -> List[CalendarEvent]:
        """Fetch today's calendar events from specified calendar.

        Args:
            calendar_name: Name of calendar to fetch from (default: "Arbeit")

        Returns:
            List of CalendarEvent objects for today
        """
        now = datetime.now(self.timezone)
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        return self.fetch_events(start=start, end=end, calendar_name=calendar_name)
    
    def fetch_next_events(self, count: int = 6, calendar_name: str = "Arbeit") -> List[CalendarEvent]:
        """Fetch next N events from specified calendar, starting from today.
        
        If there aren't enough events today, fetches upcoming events.
        
        Args:
            count: Number of events to fetch (default: 6)
            calendar_name: Name of calendar to fetch from (default: "Arbeit")
            
        Returns:
            List of up to N CalendarEvent objects
        """
        now = datetime.now(self.timezone)
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        # Look ahead 30 days to find enough events
        end = start + timedelta(days=30)
        
        all_events = self.fetch_events(start=start, end=end, calendar_name=calendar_name)
        
        # Return up to 'count' events
        return all_events[:count]

    def fetch_upcoming_events(self, hours: int = 8) -> List[CalendarEvent]:
        """Fetch upcoming events within specified hours.

        Args:
            hours: Number of hours to look ahead

        Returns:
            List of CalendarEvent objects
        """
        now = datetime.now(self.timezone)
        end = now + timedelta(hours=hours)
        return self.fetch_events(start=now, end=end)

    def _parse_event(self, cal_event) -> Optional[CalendarEvent]:
        """Parse a CalDAV event object into CalendarEvent.

        Args:
            cal_event: CalDAV event object

        Returns:
            CalendarEvent or None if parsing fails
        """
        try:
            vcard = cal_event.vobject_instance.vevent

            # Extract basic fields
            event_id = str(vcard.uid.value) if hasattr(vcard, 'uid') else None
            title = str(vcard.summary.value) if hasattr(vcard, 'summary') else "(No Title)"

            # Parse dates
            dtstart = vcard.dtstart.value
            dtend = vcard.dtend.value if hasattr(vcard, 'dtend') else dtstart

            # Check if all-day event
            is_all_day = not isinstance(dtstart, datetime)

            if is_all_day:
                # All-day events are date objects, convert to datetime
                starts_at = datetime.combine(dtstart, datetime.min.time())
                ends_at = datetime.combine(dtend, datetime.min.time())
                starts_at = self.timezone.localize(starts_at)
                ends_at = self.timezone.localize(ends_at)
            else:
                # Regular events with time
                starts_at = dtstart
                ends_at = dtend

                # Ensure timezone awareness
                if starts_at.tzinfo is None:
                    starts_at = self.timezone.localize(starts_at)
                if ends_at.tzinfo is None:
                    ends_at = self.timezone.localize(ends_at)

            # Extract optional fields
            description = str(vcard.description.value) if hasattr(vcard, 'description') else None
            location = str(vcard.location.value) if hasattr(vcard, 'location') else None

            # Check for recurrence
            is_recurring = hasattr(vcard, 'rrule')
            recurrence_rule = str(vcard.rrule.value) if is_recurring else None

            return CalendarEvent(
                event_id=event_id,
                title=title,
                starts_at=starts_at,
                ends_at=ends_at,
                description=description,
                location=location,
                is_all_day=is_all_day,
                is_recurring=is_recurring,
                recurrence_rule=recurrence_rule,
            )

        except Exception as e:
            print(f"⚠️  Error parsing event: {e}")
            return None

    def test_connection(self) -> Dict[str, Any]:
        """Test CalDAV connection.

        Returns:
            Dict with connection test results
        """
        results = {
            'success': False,
            'error': None,
            'calendars': []
        }

        try:
            self.connect()
            calendars = self.get_calendars()
            results['success'] = True
            results['calendars'] = [str(c.name) for c in calendars]
            
            # Try fetching today's events
            events = self.fetch_today_events()
            results['events_today'] = len(events)

        except Exception as e:
            results['error'] = str(e)

        return results


