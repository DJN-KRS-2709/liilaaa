"""Secrets and credentials management."""

from pathlib import Path
from typing import Optional
import os

from src.config import config


def check_credentials() -> dict:
    """Check if required credentials are configured.

    Returns:
        Dict with credential status
    """
    status = {
        'email': False,
        'calendar': False,
        'user_email': False,
        'issues': []
    }

    # Check user email
    if config.USER_EMAIL:
        status['user_email'] = True
    else:
        status['issues'].append("USER_EMAIL not configured")

    # Check email credentials
    if config.EMAIL_PROVIDER == "imap":
        if all([config.IMAP_HOST, config.IMAP_USERNAME, config.IMAP_PASSWORD,
                config.SMTP_HOST, config.SMTP_USERNAME, config.SMTP_PASSWORD]):
            status['email'] = True
        else:
            status['issues'].append("IMAP/SMTP credentials incomplete")
    elif config.EMAIL_PROVIDER == "gmail":
        if all([config.GMAIL_CLIENT_ID, config.GMAIL_CLIENT_SECRET, config.GMAIL_REFRESH_TOKEN]):
            status['email'] = True
        else:
            status['issues'].append("Gmail API credentials incomplete")
    elif config.EMAIL_PROVIDER == "microsoft":
        if all([config.MICROSOFT_CLIENT_ID, config.MICROSOFT_CLIENT_SECRET, config.MICROSOFT_TENANT_ID]):
            status['email'] = True
        else:
            status['issues'].append("Microsoft Graph credentials incomplete")

    # Check calendar credentials
    if all([config.CALDAV_USERNAME, config.CALDAV_PASSWORD]):
        status['calendar'] = True
    else:
        status['issues'].append("CalDAV credentials incomplete (required for Apple Calendar)")

    return status


def validate_env_file() -> bool:
    """Validate that .env file exists and has required settings.

    Returns:
        True if valid
    """
    env_path = Path.cwd() / ".env"

    if not env_path.exists():
        print("❌ .env file not found. Please copy .env.example to .env and configure it.")
        return False

    status = check_credentials()

    if status['issues']:
        print("❌ Configuration issues found:")
        for issue in status['issues']:
            print(f"   - {issue}")
        return False

    print("✅ Configuration validated")
    return True



