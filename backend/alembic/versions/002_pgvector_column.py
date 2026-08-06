"""Consolidate embeddings into a single indexed pgvector column

Revision ID: 002
Revises: 001
"""
from typing import Sequence, Union

from alembic import op

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Drop the redundant helper column created in 001 (never populated on insert).
    op.execute("ALTER TABLE chunk_embeddings DROP COLUMN IF EXISTS embedding_vector")

    # Convert the primary embedding column from TEXT to a real pgvector column.
    # Existing rows (if any) are cast from their text representation.
    op.execute(
        "ALTER TABLE chunk_embeddings "
        "ALTER COLUMN embedding TYPE vector(1536) "
        "USING NULLIF(embedding, '')::vector"
    )

    # HNSW index for fast approximate cosine similarity search (no training needed).
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_chunk_embeddings_hnsw "
        "ON chunk_embeddings USING hnsw (embedding vector_cosine_ops)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS idx_chunk_embeddings_hnsw")
    op.execute("ALTER TABLE chunk_embeddings ALTER COLUMN embedding TYPE text USING embedding::text")
    op.execute("ALTER TABLE chunk_embeddings ADD COLUMN IF NOT EXISTS embedding_vector vector(1536)")
