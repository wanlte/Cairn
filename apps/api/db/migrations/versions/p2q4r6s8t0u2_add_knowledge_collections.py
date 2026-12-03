"""add named knowledge collections and chat grounding metadata

Revision ID: p2q4r6s8t0u2
Revises: n2o5p8r1s4t7
Create Date: 2026-12-03 14:30:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "p2q4r6s8t0u2"
down_revision: str | Sequence[str] | None = "n2o5p8r1s4t7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "knowledge_collections",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("description", sa.String(length=512), nullable=False),
        sa.Column("is_default", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "name", name="uq_knowledge_collection_user_name"),
    )
    op.create_index("ix_knowledge_collections_user_id", "knowledge_collections", ["user_id"], unique=False)
    op.create_index(
        "ix_knowledge_collections_user_default",
        "knowledge_collections",
        ["user_id", "is_default"],
        unique=False,
    )

    op.create_table(
        "knowledge_collection_sources",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("collection_id", sa.BigInteger(), nullable=False),
        sa.Column("source_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["collection_id"], ["knowledge_collections.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["knowledge_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("collection_id", "source_id", name="uq_knowledge_collection_source"),
    )
    op.create_index(
        "ix_knowledge_collection_sources_collection_id",
        "knowledge_collection_sources",
        ["collection_id"],
        unique=False,
    )
    op.create_index(
        "ix_knowledge_collection_sources_source_id",
        "knowledge_collection_sources",
        ["source_id"],
        unique=False,
    )
    op.create_index(
        "ix_knowledge_collection_sources_user_id",
        "knowledge_collection_sources",
        ["user_id"],
        unique=False,
    )
    op.create_index(
        "ix_knowledge_collection_source_user",
        "knowledge_collection_sources",
        ["user_id"],
        unique=False,
    )

    op.add_column("chat_messages", sa.Column("meta_json", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("chat_messages", "meta_json")
    op.drop_index("ix_knowledge_collection_source_user", table_name="knowledge_collection_sources")
    op.drop_index("ix_knowledge_collection_sources_user_id", table_name="knowledge_collection_sources")
    op.drop_index("ix_knowledge_collection_sources_source_id", table_name="knowledge_collection_sources")
    op.drop_index("ix_knowledge_collection_sources_collection_id", table_name="knowledge_collection_sources")
    op.drop_table("knowledge_collection_sources")
    op.drop_index("ix_knowledge_collections_user_default", table_name="knowledge_collections")
    op.drop_index("ix_knowledge_collections_user_id", table_name="knowledge_collections")
    op.drop_table("knowledge_collections")
