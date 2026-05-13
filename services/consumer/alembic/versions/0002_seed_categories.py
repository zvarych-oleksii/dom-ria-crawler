"""seed categories

Revision ID: 0002
Revises: 0001
Create Date: 2026-05-13
"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "INSERT INTO categories (name) VALUES ('FAVORITE'), ('VIEWED'), ('NOT_INTERESTED')"
    )


def downgrade() -> None:
    op.execute(
        "DELETE FROM categories WHERE name IN ('FAVORITE', 'VIEWED', 'NOT_INTERESTED')"
    )
