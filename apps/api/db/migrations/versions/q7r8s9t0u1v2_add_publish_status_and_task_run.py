"""add publish status, task run tracking, and knowledge grounding references

Revision ID: q7r8s9t0u1v2
Revises: p2q4r6s8t0u2
Create Date: 2026-12-03 16:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "q7r8s9t0u1v2"
down_revision: str | Sequence[str] | None = "p2q4r6s8t0u2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Ensure pgcrypto is available for uuid_generate_v4()
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")

    # --- review_reports: publish_status + knowledge refs ---
    op.add_column(
        "review_reports",
        sa.Column(
            "publish_status",
            sa.String(length=16),
            nullable=False,
            server_default=sa.text("'DONE'"),
        ),
    )
    op.add_column(
        "review_reports",
        sa.Column("approved_task_run_id", sa.String(length=36), nullable=True),
    )
    op.add_column(
        "review_reports",
        sa.Column(
            "knowledge_collection_ids",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'::json"),
        ),
    )
    op.create_index(
        "ix_review_report_user_publish",
        "review_reports",
        ["user_id", "publish_status"],
        unique=False,
    )

    # --- profile_snapshots: publish_status + knowledge refs ---
    op.add_column(
        "profile_snapshots",
        sa.Column(
            "publish_status",
            sa.String(length=16),
            nullable=False,
            server_default=sa.text("'DONE'"),
        ),
    )
    op.add_column(
        "profile_snapshots",
        sa.Column("approved_task_run_id", sa.String(length=36), nullable=True),
    )
    op.add_column(
        "profile_snapshots",
        sa.Column(
            "knowledge_collection_ids",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'::json"),
        ),
    )
    op.create_index(
        "ix_profile_snapshot_user_publish",
        "profile_snapshots",
        ["user_id", "publish_status"],
        unique=False,
    )

    # --- workspace_tasks: session + task_run + execution tracking ---
    op.add_column(
        "workspace_tasks",
        sa.Column(
            "task_run_id",
            sa.String(length=36),
            nullable=False,
            server_default=sa.text("gen_random_uuid()::text"),
        ),
    )
    op.add_column(
        "workspace_tasks",
        sa.Column("session_id", sa.String(length=64), nullable=True),
    )
    op.add_column(
        "workspace_tasks",
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "workspace_tasks",
        sa.Column("error_message", sa.Text(), nullable=True),
    )
    op.create_unique_constraint(
        "uq_workspace_task_run_id", "workspace_tasks", ["task_run_id"]
    )
    op.create_index(
        "ix_workspace_task_session",
        "workspace_tasks",
        ["user_id", "session_id"],
        unique=False,
    )
    op.create_index(
        "ix_workspace_task_run_id",
        "workspace_tasks",
        ["task_run_id"],
        unique=False,
    )

    # --- workspace_task_events: task_run_id + knowledge refs ---
    op.add_column(
        "workspace_task_events",
        sa.Column(
            "task_run_id",
            sa.String(length=36),
            nullable=False,
            server_default=sa.text("''"),
        ),
    )
    op.add_column(
        "workspace_task_events",
        sa.Column(
            "knowledge_refs",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'::json"),
        ),
    )
    # Backfill existing events from their parent task's task_run_id
    op.execute(
        sa.text(
            "UPDATE workspace_task_events AS e "
            "SET task_run_id = t.task_run_id "
            "FROM workspace_tasks AS t "
            "WHERE e.task_id = t.id"
        )
    )
    # Remove the dummy server default now that backfill is done
    op.alter_column(
        "workspace_task_events",
        "task_run_id",
        server_default=None,
    )
    op.create_index(
        "ix_workspace_event_run_seq",
        "workspace_task_events",
        ["task_run_id", "seq"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_workspace_event_run_seq", table_name="workspace_task_events")
    op.drop_column("workspace_task_events", "knowledge_refs")
    op.drop_column("workspace_task_events", "task_run_id")

    op.drop_index("ix_workspace_task_run_id", table_name="workspace_tasks")
    op.drop_index("ix_workspace_task_session", table_name="workspace_tasks")
    op.drop_constraint("uq_workspace_task_run_id", "workspace_tasks", type_="unique")
    op.drop_column("workspace_tasks", "error_message")
    op.drop_column("workspace_tasks", "started_at")
    op.drop_column("workspace_tasks", "session_id")
    op.drop_column("workspace_tasks", "task_run_id")

    op.drop_index("ix_profile_snapshot_user_publish", table_name="profile_snapshots")
    op.drop_column("profile_snapshots", "knowledge_collection_ids")
    op.drop_column("profile_snapshots", "approved_task_run_id")
    op.drop_column("profile_snapshots", "publish_status")

    op.drop_index("ix_review_report_user_publish", table_name="review_reports")
    op.drop_column("review_reports", "knowledge_collection_ids")
    op.drop_column("review_reports", "approved_task_run_id")
    op.drop_column("review_reports", "publish_status")
