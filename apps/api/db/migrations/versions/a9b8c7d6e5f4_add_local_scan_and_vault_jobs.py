"""add local scan and vault export jobs

Revision ID: a9b8c7d6e5f4
Revises: l9n1p3r5s7t9
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a9b8c7d6e5f4"
down_revision: str | Sequence[str] | None = ("l9n1p3r5s7t9", "m1n2p4r6s8t0")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "local_source_configs",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("source_kind", sa.String(32), nullable=False),
        sa.Column("root_path", sa.String(1024), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False),
        sa.Column("last_scan_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.UniqueConstraint("user_id", "source_kind", name="uq_local_source_user_kind"),
    )
    op.create_index("ix_local_source_configs_user_id", "local_source_configs", ["user_id"])
    op.create_table(
        "local_scan_jobs",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("source_id", sa.BigInteger(), nullable=False),
        sa.Column("mode", sa.String(16), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("counts_json", sa.JSON(), nullable=False),
        sa.Column("error_code", sa.String(64)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_local_scan_jobs_user_id", "local_scan_jobs", ["user_id"])
    op.create_index("ix_local_scan_user_status", "local_scan_jobs", ["user_id", "status"])
    op.create_index("ix_local_scan_jobs_source_id", "local_scan_jobs", ["source_id"])
    op.create_table(
        "local_scan_candidates",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("scan_job_id", sa.BigInteger(), nullable=False),
        sa.Column("source_key", sa.String(1024), nullable=False),
        sa.Column("file_fingerprint", sa.String(64), nullable=False),
        sa.Column("title", sa.String(512), nullable=False),
        sa.Column("session_at", sa.DateTime(timezone=True)),
        sa.Column("turn_count", sa.BigInteger(), nullable=False),
        sa.Column("file_size", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("error_code", sa.String(64)),
        sa.Column("preview_json", sa.JSON()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.UniqueConstraint("scan_job_id", "source_key", name="uq_local_candidate_job_key"),
    )
    op.create_index(
        "ix_local_scan_candidates_scan_job_id", "local_scan_candidates", ["scan_job_id"]
    )
    op.create_index(
        "ix_local_candidate_job_status", "local_scan_candidates", ["scan_job_id", "status"]
    )
    op.create_table(
        "local_source_file_states",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("source_id", sa.BigInteger(), nullable=False),
        sa.Column("source_key", sa.String(1024), nullable=False),
        sa.Column("file_fingerprint", sa.String(64), nullable=False),
        sa.Column(
            "scanned_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.UniqueConstraint("user_id", "source_id", "source_key", name="uq_local_file_state"),
    )
    op.create_index("ix_local_source_file_states_user_id", "local_source_file_states", ["user_id"])
    op.create_table(
        "vault_export_jobs",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("options_json", sa.JSON(), nullable=False),
        sa.Column("file_count", sa.BigInteger(), nullable=False),
        sa.Column("file_size", sa.BigInteger(), nullable=False),
        sa.Column("archive_path", sa.String(1024)),
        sa.Column("error_code", sa.String(64)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_vault_export_jobs_user_id", "vault_export_jobs", ["user_id"])
    op.create_index("ix_vault_export_user_expires", "vault_export_jobs", ["user_id", "expires_at"])


def downgrade() -> None:
    for table in (
        "vault_export_jobs",
        "local_source_file_states",
        "local_scan_candidates",
        "local_scan_jobs",
        "local_source_configs",
    ):
        op.drop_table(table)
