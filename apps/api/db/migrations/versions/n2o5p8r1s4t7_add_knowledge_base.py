"""add knowledge base tables and vector index

Revision ID: n2o5p8r1s4t7
Revises: a9b8c7d6e5f4
Create Date: 2026-12-02 20:00:00.000000

"""
from collections.abc import Sequence

import pgvector.sqlalchemy
import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "n2o5p8r1s4t7"
down_revision: str | Sequence[str] | None = "a9b8c7d6e5f4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "knowledge_sources",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("root_path", sa.String(length=1024), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False),
        sa.Column("last_scan_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "root_path", name="uq_knowledge_source_user_path"),
    )
    op.create_index("ix_knowledge_sources_user_id", "knowledge_sources", ["user_id"], unique=False)

    op.create_table(
        "knowledge_files",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("source_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("rel_path", sa.String(length=1024), nullable=False),
        sa.Column("source_key", sa.String(length=1024), nullable=False),
        sa.Column("file_type", sa.String(length=16), nullable=False),
        sa.Column("file_fingerprint", sa.String(length=64), nullable=False),
        sa.Column("file_size", sa.BigInteger(), nullable=False),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("error_code", sa.String(length=64), nullable=True),
        sa.Column("chunk_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["source_id"], ["knowledge_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "source_id", "source_key", name="uq_knowledge_file_key"),
    )
    op.create_index("ix_knowledge_files_source_id", "knowledge_files", ["source_id"], unique=False)
    op.create_index("ix_knowledge_files_user_id", "knowledge_files", ["user_id"], unique=False)
    op.create_index("ix_knowledge_file_source_status", "knowledge_files", ["source_id", "status"], unique=False)

    op.create_table(
        "knowledge_chunks",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("file_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("seq", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("content_hash", sa.String(length=64), nullable=False),
        sa.Column("char_count", sa.Integer(), nullable=False),
        sa.Column("embedding", pgvector.sqlalchemy.vector.VECTOR(dim=1536), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["file_id"], ["knowledge_files.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_knowledge_chunk_file", "knowledge_chunks", ["file_id"], unique=False)
    op.create_index("ix_knowledge_chunk_user", "knowledge_chunks", ["user_id"], unique=False)
    op.create_index(
        "ix_knowledge_chunk_embedding_hnsw",
        "knowledge_chunks",
        ["embedding"],
        unique=False,
        postgresql_using="hnsw",
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )

    op.create_table(
        "knowledge_scan_jobs",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("source_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("mode", sa.String(length=16), nullable=False),
        sa.Column("counts_json", sa.JSON(), nullable=False),
        sa.Column("error_code", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["source_id"], ["knowledge_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_knowledge_scan_jobs_source_id", "knowledge_scan_jobs", ["source_id"], unique=False)
    op.create_index("ix_knowledge_scan_jobs_user_id", "knowledge_scan_jobs", ["user_id"], unique=False)
    op.create_index("ix_knowledge_scan_user_status", "knowledge_scan_jobs", ["user_id", "status"], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_knowledge_scan_user_status", table_name="knowledge_scan_jobs")
    op.drop_index("ix_knowledge_scan_jobs_user_id", table_name="knowledge_scan_jobs")
    op.drop_index("ix_knowledge_scan_jobs_source_id", table_name="knowledge_scan_jobs")
    op.drop_table("knowledge_scan_jobs")

    op.drop_index("ix_knowledge_chunk_embedding_hnsw", table_name="knowledge_chunks", postgresql_using="hnsw", postgresql_ops={"embedding": "vector_cosine_ops"})
    op.drop_index("ix_knowledge_chunk_user", table_name="knowledge_chunks")
    op.drop_index("ix_knowledge_chunk_file", table_name="knowledge_chunks")
    op.drop_table("knowledge_chunks")

    op.drop_index("ix_knowledge_file_source_status", table_name="knowledge_files")
    op.drop_index("ix_knowledge_files_user_id", table_name="knowledge_files")
    op.drop_index("ix_knowledge_files_source_id", table_name="knowledge_files")
    op.drop_table("knowledge_files")

    op.drop_index("ix_knowledge_sources_user_id", table_name="knowledge_sources")
    op.drop_table("knowledge_sources")
