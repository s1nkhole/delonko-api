import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Column, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.constants import PROJECT_STATUS_ACTIVE
from app.database import Base


def new_id(prefix):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def now_utc():
    return datetime.now(timezone.utc)


class Project(Base):
    __tablename__ = "projects"

    id = Column(String(20), primary_key=True, default=lambda: new_id("prj"))
    name = Column(String(255), nullable=False)
    fpg_grant_id = Column(String(50), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    org_size = Column(Integer, nullable=False)
    description = Column(Text)
    status = Column(String(20), nullable=False, default=PROJECT_STATUS_ACTIVE)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_utc)


class ProjectHistory(Base):
    """Журнал изменений карточки проекта. Строки отсюда никогда не удаляются."""

    __tablename__ = "project_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(String(20), ForeignKey("projects.id"), nullable=False, index=True)
    field = Column(String(50), nullable=False)
    old_value = Column(Text)
    new_value = Column(Text)
    changed_at = Column(DateTime(timezone=True), nullable=False, default=now_utc)


class Event(Base):
    __tablename__ = "events"

    id = Column(String(20), primary_key=True, default=lambda: new_id("evt"))
    project_id = Column(String(20), ForeignKey("projects.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    date = Column(Date, nullable=False)
    location = Column(String(255))
    description = Column(Text)

    participants = relationship("Participant", cascade="all, delete-orphan")
    attachments = relationship("Attachment", cascade="all, delete-orphan")


class Participant(Base):
    # реальных имён тут нет, только псевдоним вида P-xxxxxxxx
    __tablename__ = "participants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(20), ForeignKey("events.id"), nullable=False, index=True)
    pseudonym = Column(String(10), nullable=False)
    category = Column(String(100), nullable=False)


class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(20), ForeignKey("events.id"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    material_type = Column(String(100), nullable=False)
    url = Column(String(1000), nullable=False)


class Indicator(Base):
    __tablename__ = "indicators"

    id = Column(String(20), primary_key=True, default=lambda: new_id("ind"))
    project_id = Column(String(20), ForeignKey("projects.id"), nullable=False, index=True)
    event_id = Column(String(20), ForeignKey("events.id"), nullable=True)
    name = Column(String(255), nullable=False)
    indicator_type = Column(String(20), nullable=False)
    value = Column(Float, nullable=False)
    target_value = Column(Float)
    unit = Column(String(50))
    period = Column(String(50))


class Report(Base):
    __tablename__ = "reports"

    id = Column(String(20), primary_key=True, default=lambda: new_id("rep"))
    project_id = Column(String(20), ForeignKey("projects.id"), nullable=False, index=True)
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    status = Column(String(20), nullable=False)
    summary = Column(JSON, nullable=False)
    completeness_pct = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_utc)
