"""Database models for Liilaaa."""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Boolean,
    Float,
    ForeignKey,
    Enum as SQLEnum
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class TaskStatus(enum.Enum):
    """Task status enumeration."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriority(enum.Enum):
    """Task priority enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class InfluencerStage(enum.Enum):
    """Influencer pipeline stage enumeration."""
    IDEA = "idea"
    OUTREACH = "outreach"
    CONFIRMED = "confirmed"
    SCHEDULED = "scheduled"
    DONE = "done"


class User(Base):
    """User model."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    timezone = Column(String(50), nullable=False, default="Europe/Berlin")
    briefing_time = Column(String(5), nullable=False, default="07:30")
    instagram_connected = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")
    influencers = relationship("Influencer", back_populates="user", cascade="all, delete-orphan")


class Task(Base):
    """Task model."""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    notes = Column(Text, nullable=True)
    due_at = Column(DateTime, nullable=True, index=True)
    priority = Column(SQLEnum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING, nullable=False, index=True)
    source = Column(String(50), nullable=True)  # e.g., "cli", "email", "voice"
    importance_score = Column(Float, default=0.0)  # Calculated priority score
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="tasks")

    def __repr__(self):
        return f"<Task(id={self.id}, title='{self.title}', status={self.status.value})>"


class Event(Base):
    """Calendar event model (cached from external calendars)."""
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    provider_id = Column(String(255), unique=True, nullable=False, index=True)  # External event ID
    provider = Column(String(50), nullable=False)  # e.g., "caldav", "google"
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    location = Column(String(500), nullable=True)
    starts_at = Column(DateTime, nullable=False, index=True)
    ends_at = Column(DateTime, nullable=False, index=True)
    is_all_day = Column(Boolean, default=False)
    is_recurring = Column(Boolean, default=False)
    recurrence_rule = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    synced_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Event(id={self.id}, title='{self.title}', starts_at={self.starts_at})>"


class Email(Base):
    """Email model (cached important emails)."""
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, autoincrement=True)
    provider_id = Column(String(255), unique=True, nullable=False, index=True)  # External message ID
    subject = Column(String(500), nullable=True)
    sender = Column(String(255), nullable=False, index=True)
    sender_name = Column(String(255), nullable=True)
    recipients = Column(Text, nullable=True)  # Comma-separated
    body_preview = Column(Text, nullable=True)  # First 200 chars
    received_at = Column(DateTime, nullable=False, index=True)
    is_read = Column(Boolean, default=False)
    is_starred = Column(Boolean, default=False)
    importance_score = Column(Float, default=0.0, index=True)  # Calculated priority score
    labels = Column(Text, nullable=True)  # Comma-separated labels/folders
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Email(id={self.id}, subject='{self.subject}', from='{self.sender}')>"


class ContentTheme(Base):
    """Instagram content theme model."""
    __tablename__ = "content_themes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<ContentTheme(id={self.id}, name='{self.name}')>"


class Influencer(Base):
    """Influencer visit pipeline model."""
    __tablename__ = "influencers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    handle = Column(String(255), nullable=True)
    contact = Column(String(255), nullable=True)  # Email or phone
    location = Column(String(255), nullable=True)
    stage = Column(SQLEnum(InfluencerStage), default=InfluencerStage.IDEA, nullable=False, index=True)
    next_action = Column(String(500), nullable=True)
    due_at = Column(DateTime, nullable=True, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="influencers")

    def __repr__(self):
        return f"<Influencer(id={self.id}, name='{self.name}', stage={self.stage.value})>"



