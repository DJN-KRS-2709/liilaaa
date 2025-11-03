#!/usr/bin/env python3
"""Scheduler for daily briefing and automated tasks."""

import sys
from datetime import datetime
from pathlib import Path
import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import config
from src.planner.briefing import generate_and_send_briefing
from src.storage.database import init_database

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def send_daily_briefing():
    """Task to send daily briefing."""
    try:
        logger.info("Starting daily briefing job")
        
        success = generate_and_send_briefing()
        
        if success:
            logger.info("✅ Daily briefing sent successfully")
        else:
            logger.error("❌ Failed to send daily briefing")
            
    except Exception as e:
        logger.error(f"❌ Error in daily briefing job: {e}", exc_info=True)


def cleanup_old_data():
    """Task to cleanup old cached data."""
    try:
        from src.storage.database import db
        from src.storage.models import Email, Event, Task, TaskStatus
        from datetime import timedelta

        logger.info("Starting data cleanup job")
        
        now = datetime.now(config.TIMEZONE)
        email_cutoff = now - timedelta(days=config.EMAIL_RETENTION_DAYS)
        event_cutoff = now - timedelta(days=config.EVENT_RETENTION_DAYS)
        task_cutoff = now - timedelta(days=config.TASK_RETENTION_DAYS)

        with db.get_session() as session:
            # Clean old emails
            old_emails = session.query(Email).filter(Email.received_at < email_cutoff).delete()
            
            # Clean old events
            old_events = session.query(Event).filter(Event.synced_at < event_cutoff).delete()
            
            # Clean old completed tasks
            old_tasks = session.query(Task).filter(
                Task.status == TaskStatus.COMPLETED,
                Task.completed_at < task_cutoff
            ).delete()

            logger.info(f"✅ Cleanup complete: {old_emails} emails, {old_events} events, {old_tasks} tasks")

    except Exception as e:
        logger.error(f"❌ Error in cleanup job: {e}", exc_info=True)


def main():
    """Run the scheduler."""
    logger.info("🚀 Starting Liilaaa scheduler")
    
    # Ensure database is initialized
    try:
        init_database()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        sys.exit(1)

    # Create scheduler
    scheduler = BlockingScheduler(timezone=str(config.TIMEZONE))

    # Parse briefing time
    try:
        hour, minute = map(int, config.BRIEFING_TIME.split(':'))
    except ValueError:
        logger.error(f"❌ Invalid BRIEFING_TIME format: {config.BRIEFING_TIME}")
        sys.exit(1)

    # Convert day names to cron format
    day_mapping = {
        'MON': 'mon',
        'TUE': 'tue',
        'WED': 'wed',
        'THU': 'thu',
        'FRI': 'fri',
        'SAT': 'sat',
        'SUN': 'sun'
    }

    days = [day_mapping[day.upper()] for day in config.BRIEFING_DAYS]
    days_str = ','.join(days)

    # Schedule daily briefing
    scheduler.add_job(
        send_daily_briefing,
        CronTrigger(
            hour=hour,
            minute=minute,
            day_of_week=days_str,
            timezone=config.TIMEZONE
        ),
        id='daily_briefing',
        name='Send Daily Briefing',
        replace_existing=True
    )

    logger.info(f"📅 Daily briefing scheduled: {config.BRIEFING_TIME} on {', '.join(config.BRIEFING_DAYS)}")

    # Schedule data cleanup (weekly on Sunday at 2 AM)
    scheduler.add_job(
        cleanup_old_data,
        CronTrigger(
            hour=2,
            minute=0,
            day_of_week='sun',
            timezone=config.TIMEZONE
        ),
        id='data_cleanup',
        name='Cleanup Old Data',
        replace_existing=True
    )

    logger.info("🧹 Data cleanup scheduled: Sunday at 02:00")

    # Print scheduled jobs
    logger.info("\n📋 Scheduled Jobs:")
    for job in scheduler.get_jobs():
        logger.info(f"   - {job.name}: {job.trigger}")

    # Start scheduler
    try:
        logger.info("\n✅ Scheduler started. Press Ctrl+C to exit.\n")
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("\n👋 Scheduler stopped")
        scheduler.shutdown()


if __name__ == "__main__":
    # Check if running as one-shot command
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "send-briefing":
            # Send briefing immediately and exit
            logger.info("Sending briefing immediately...")
            send_daily_briefing()
            sys.exit(0)
        elif command == "cleanup":
            # Run cleanup immediately and exit
            logger.info("Running cleanup immediately...")
            cleanup_old_data()
            sys.exit(0)
        else:
            logger.error(f"Unknown command: {command}")
            logger.info("Available commands: send-briefing, cleanup")
            sys.exit(1)
    else:
        # Run as persistent scheduler
        main()



