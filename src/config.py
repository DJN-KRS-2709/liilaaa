"""Configuration management for Liilaaa."""

import os
from pathlib import Path
from typing import Optional, List
from dotenv import load_dotenv
import pytz

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)


class Config:
    """Application configuration."""

    # General settings
    TIMEZONE = pytz.timezone(os.getenv("TIMEZONE", "Europe/Berlin"))
    BRIEFING_TIME = os.getenv("BRIEFING_TIME", "07:30")
    BRIEFING_DAYS = os.getenv("BRIEFING_DAYS", "MON,TUE,WED,THU,FRI,SAT,SUN").split(",")
    USER_EMAIL = os.getenv("USER_EMAIL", "")

    # Email settings
    EMAIL_PROVIDER = os.getenv("EMAIL_PROVIDER", "imap")
    
    # IMAP
    IMAP_HOST = os.getenv("IMAP_HOST", "")
    IMAP_PORT = int(os.getenv("IMAP_PORT", "993"))
    IMAP_USERNAME = os.getenv("IMAP_USERNAME", "")
    IMAP_PASSWORD = os.getenv("IMAP_PASSWORD", "")
    IMAP_USE_SSL = os.getenv("IMAP_USE_SSL", "true").lower() == "true"
    
    # SMTP
    SMTP_HOST = os.getenv("SMTP_HOST", "")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
    SMTP_FROM_NAME = os.getenv("SMTP_FROM_NAME", "Liilaaa Assistant")

    # Gmail API (optional)
    GMAIL_CLIENT_ID = os.getenv("GMAIL_CLIENT_ID", "")
    GMAIL_CLIENT_SECRET = os.getenv("GMAIL_CLIENT_SECRET", "")
    GMAIL_REFRESH_TOKEN = os.getenv("GMAIL_REFRESH_TOKEN", "")

    # Microsoft Graph API (optional)
    MICROSOFT_CLIENT_ID = os.getenv("MICROSOFT_CLIENT_ID", "")
    MICROSOFT_CLIENT_SECRET = os.getenv("MICROSOFT_CLIENT_SECRET", "")
    MICROSOFT_TENANT_ID = os.getenv("MICROSOFT_TENANT_ID", "")
    MICROSOFT_REFRESH_TOKEN = os.getenv("MICROSOFT_REFRESH_TOKEN", "")

    # Apple Calendar (CalDAV)
    CALDAV_USERNAME = os.getenv("CALDAV_USERNAME", "")
    CALDAV_PASSWORD = os.getenv("CALDAV_PASSWORD", "")
    CALDAV_URL = os.getenv("CALDAV_URL", "https://caldav.icloud.com")

    # Google Calendar (optional)
    GOOGLE_CALENDAR_CLIENT_ID = os.getenv("GOOGLE_CALENDAR_CLIENT_ID", "")
    GOOGLE_CALENDAR_CLIENT_SECRET = os.getenv("GOOGLE_CALENDAR_CLIENT_SECRET", "")
    GOOGLE_CALENDAR_REFRESH_TOKEN = os.getenv("GOOGLE_CALENDAR_REFRESH_TOKEN", "")

    # Email prioritization
    VIP_SENDERS: List[str] = os.getenv("VIP_SENDERS", "").split(",") if os.getenv("VIP_SENDERS") else []
    IMPORTANT_KEYWORDS: List[str] = os.getenv("IMPORTANT_KEYWORDS", "urgent,important,asap,deadline,review").split(",")

    # Task management
    TASK_STORAGE = os.getenv("TASK_STORAGE", "internal")
    TODOIST_API_TOKEN = os.getenv("TODOIST_API_TOKEN", "")
    NOTION_API_TOKEN = os.getenv("NOTION_API_TOKEN", "")
    NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID", "")

    # Instagram (Phase 2)
    INSTAGRAM_ACCESS_TOKEN = os.getenv("INSTAGRAM_ACCESS_TOKEN", "")
    INSTAGRAM_ACCOUNT_ID = os.getenv("INSTAGRAM_ACCOUNT_ID", "")
    CONTENT_THEMES: List[str] = os.getenv(
        "CONTENT_THEMES",
        "Tests & Experiments,Behind the Scenes,Tips & Tutorials,Influencer Visits"
    ).split(",")

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR}/liilaaa.db")

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = LOGS_DIR / os.getenv("LOG_FILE", "liilaaa.log")

    # Advanced settings
    EMAIL_RETENTION_DAYS = int(os.getenv("EMAIL_RETENTION_DAYS", "30"))
    EVENT_RETENTION_DAYS = int(os.getenv("EVENT_RETENTION_DAYS", "30"))
    TASK_RETENTION_DAYS = int(os.getenv("TASK_RETENTION_DAYS", "90"))
    MAX_BRIEFING_EMAILS = int(os.getenv("MAX_BRIEFING_EMAILS", "5"))
    MAX_BRIEFING_TASKS = int(os.getenv("MAX_BRIEFING_TASKS", "10"))
    CALENDAR_HOURS_AHEAD = int(os.getenv("CALENDAR_HOURS_AHEAD", "8"))

    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration."""
        errors = []

        if not cls.USER_EMAIL:
            errors.append("USER_EMAIL is required")

        if cls.EMAIL_PROVIDER == "imap":
            if not all([cls.IMAP_HOST, cls.IMAP_USERNAME, cls.IMAP_PASSWORD]):
                errors.append("IMAP credentials incomplete")
            if not all([cls.SMTP_HOST, cls.SMTP_USERNAME, cls.SMTP_PASSWORD]):
                errors.append("SMTP credentials incomplete")

        if cls.EMAIL_PROVIDER == "gmail":
            if not all([cls.GMAIL_CLIENT_ID, cls.GMAIL_CLIENT_SECRET, cls.GMAIL_REFRESH_TOKEN]):
                errors.append("Gmail API credentials incomplete")

        if cls.EMAIL_PROVIDER == "microsoft":
            if not all([cls.MICROSOFT_CLIENT_ID, cls.MICROSOFT_CLIENT_SECRET, cls.MICROSOFT_TENANT_ID]):
                errors.append("Microsoft Graph API credentials incomplete")

        if not all([cls.CALDAV_USERNAME, cls.CALDAV_PASSWORD]):
            errors.append("CalDAV credentials incomplete (required for Apple Calendar)")

        if errors:
            print("❌ Configuration validation failed:")
            for error in errors:
                print(f"   - {error}")
            return False

        print("✅ Configuration validated successfully")
        return True


# Create a singleton instance
config = Config()



