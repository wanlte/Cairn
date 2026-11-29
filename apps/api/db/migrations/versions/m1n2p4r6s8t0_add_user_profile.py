"""add nickname, bio and preset avatar fields to users

Revision ID: m1n2p4r6s8t0
Revises: l9n1p3r5s7t9
Create Date: 2026-11-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "m1n2p4r6s8t0"
down_revision: str | Sequence[str] | None = "l9n1p3r5s7t9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("nickname", sa.String(length=30), nullable=False, server_default=""),
    )
    op.add_column(
        "users",
        sa.Column("bio", sa.String(length=160), nullable=False, server_default=""),
    )
    op.add_column(
        "users",
        sa.Column(
            "avatar_preset",
            sa.String(length=16),
            nullable=False,
            server_default="spark",
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "avatar_color",
            sa.String(length=16),
            nullable=False,
            server_default="#4F46E5",
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "avatar_color")
    op.drop_column("users", "avatar_preset")
    op.drop_column("users", "bio")
    op.drop_column("users", "nickname")
