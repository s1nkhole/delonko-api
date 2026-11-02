"""начальная схема

Revision ID: 0001
Revises:
Create Date: 2025-03-01 10:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "projects",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("fpg_grant_id", sa.String(50), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("org_size", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "project_history",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("project_id", sa.String(20), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("field", sa.String(50), nullable=False),
        sa.Column("old_value", sa.Text()),
        sa.Column("new_value", sa.Text()),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_project_history_project_id", "project_history", ["project_id"])

    op.create_table(
        "events",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("project_id", sa.String(20), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("location", sa.String(255)),
        sa.Column("description", sa.Text()),
    )
    op.create_index("ix_events_project_id", "events", ["project_id"])

    op.create_table(
        "participants",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("event_id", sa.String(20), sa.ForeignKey("events.id"), nullable=False),
        sa.Column("pseudonym", sa.String(10), nullable=False),
        sa.Column("category", sa.String(100), nullable=False),
    )
    op.create_index("ix_participants_event_id", "participants", ["event_id"])

    op.create_table(
        "attachments",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("event_id", sa.String(20), sa.ForeignKey("events.id"), nullable=False),
        sa.Column("file_name", sa.String(255), nullable=False),
        sa.Column("material_type", sa.String(100), nullable=False),
        sa.Column("url", sa.String(1000), nullable=False),
    )
    op.create_index("ix_attachments_event_id", "attachments", ["event_id"])

    op.create_table(
        "indicators",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("project_id", sa.String(20), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("event_id", sa.String(20), sa.ForeignKey("events.id"), nullable=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("indicator_type", sa.String(20), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("target_value", sa.Float()),
        sa.Column("unit", sa.String(50)),
        sa.Column("period", sa.String(50)),
    )
    op.create_index("ix_indicators_project_id", "indicators", ["project_id"])

    op.create_table(
        "reports",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("project_id", sa.String(20), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("period_start", sa.Date(), nullable=False),
        sa.Column("period_end", sa.Date(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("summary", sa.JSON(), nullable=False),
        sa.Column("completeness_pct", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_reports_project_id", "reports", ["project_id"])


def downgrade():
    op.drop_table("reports")
    op.drop_table("indicators")
    op.drop_table("attachments")
    op.drop_table("participants")
    op.drop_table("events")
    op.drop_table("project_history")
    op.drop_table("projects")
