"""init models

Revision ID: c9036f41843f
Revises:
Create Date: 2025-10-31 06:41:15.563997
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from geoalchemy2 import Geography

# revision identifiers, used by Alembic.
revision: str = "c9036f41843f"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    if not insp.has_table("events"):
        op.create_table(
            "events",
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("title", sa.String(length=200), nullable=False),
            sa.Column("description", sa.Text(), nullable=True),
            sa.Column("start_time", sa.DateTime(timezone=True), nullable=False),
            sa.Column("end_time", sa.DateTime(timezone=True), nullable=False),
            sa.Column("total_tickets", sa.Integer(), nullable=False),
            sa.Column("tickets_sold", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("address", sa.String(length=255), nullable=True),
            sa.Column("location", Geography(geometry_type="POINT", srid=4326)),
        )
        op.create_index(op.f("ix_events_id"), "events", ["id"], unique=False)

    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE c.relname = 'idx_events_location'
            ) THEN
                CREATE INDEX idx_events_location
                ON events
                USING GIST (location);
            END IF;
        END
        $$;
        """
    )

    if not insp.has_table("users"):
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("name", sa.String(length=100), nullable=False),
            sa.Column("email", sa.String(length=200), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
        op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)

    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_type WHERE typname = 'ticketstatus'
            ) THEN
                CREATE TYPE ticketstatus AS ENUM ('RESERVED', 'PAID', 'EXPIRED');
            END IF;
        END
        $$;
        """
    )

    ticketstatus_enum = postgresql.ENUM(
        "RESERVED", "PAID", "EXPIRED", name="ticketstatus", create_type=False
    )

    if not insp.has_table("tickets"):
        op.create_table(
            "tickets",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), nullable=False),
            sa.Column("event_id", sa.Integer(), nullable=False),
            sa.Column("status", ticketstatus_enum, nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.ForeignKeyConstraint(["event_id"], ["events.id"]),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        )
        op.create_index(op.f("ix_tickets_id"), "tickets", ["id"], unique=False)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS tickets CASCADE;")
    op.execute("DROP TABLE IF EXISTS users CASCADE;")
    op.execute("DROP INDEX IF EXISTS ix_events_id;")
    op.execute("DROP INDEX IF EXISTS idx_events_location;")
    op.execute("DROP TABLE IF EXISTS events CASCADE;")
    op.execute("DROP TYPE IF EXISTS ticketstatus;")
