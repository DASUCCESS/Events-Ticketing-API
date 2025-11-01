"""add user latitude longitude

Revision ID: a1b2c3d4e5f6
Revises: c9036f41843f
Create Date: 2025-10-31 10:30:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, None] = "c9036f41843f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()

    conn.execute(
        sa.text(
            """
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1
                    FROM information_schema.columns
                    WHERE table_name='users' AND column_name='latitude'
                ) THEN
                    ALTER TABLE users ADD COLUMN latitude double precision;
                END IF;
            END
            $$;
            """
        )
    )

    conn.execute(
        sa.text(
            """
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1
                    FROM information_schema.columns
                    WHERE table_name='users' AND column_name='longitude'
                ) THEN
                    ALTER TABLE users ADD COLUMN longitude double precision;
                END IF;
            END
            $$;
            """
        )
    )


def downgrade() -> None:
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS latitude;")
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS longitude;")
