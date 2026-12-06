"""add dm client_message_id idempotency key

Revision ID: 20261205_0003
Revises: 20261205_0002
Create Date: 2026-12-05 22:45:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261205_0003"
down_revision: str | Sequence[str] | None = "20261205_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _column_exists(table_name: str, column_name: str) -> bool:
    bind = op.get_bind()
    return any(col["name"] == column_name for col in sa.inspect(bind).get_columns(table_name))


def _index_exists(table_name: str, index_name: str) -> bool:
    bind = op.get_bind()
    return any(ix["name"] == index_name for ix in sa.inspect(bind).get_indexes(table_name))


def upgrade() -> None:
    if not _column_exists("dm_messages", "client_message_id"):
        with op.batch_alter_table("dm_messages") as batch_op:
            batch_op.add_column(sa.Column("client_message_id", sa.String(64), nullable=True))
    if not _index_exists("dm_messages", "ix_dm_client_idempotency"):
        op.create_index(
            "ix_dm_client_idempotency",
            "dm_messages",
            ["conversation_id", "sender_id", "client_message_id"],
            unique=True,
        )


def downgrade() -> None:
    if _index_exists("dm_messages", "ix_dm_client_idempotency"):
        op.drop_index("ix_dm_client_idempotency", table_name="dm_messages")
    if _column_exists("dm_messages", "client_message_id"):
        with op.batch_alter_table("dm_messages") as batch_op:
            batch_op.drop_column("client_message_id")
