"""direct messages complete schema

Revision ID: 20261205_0002
Revises: 20261205_0001
Create Date: 2026-12-05 21:40:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261205_0002"
down_revision: str | Sequence[str] | None = "20261205_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _table_exists(name: str) -> bool:
    bind = op.get_bind()
    return sa.inspect(bind).has_table(name)


def _index_exists(table_name: str, index_name: str) -> bool:
    bind = op.get_bind()
    return any(ix["name"] == index_name for ix in sa.inspect(bind).get_indexes(table_name))


def upgrade() -> None:
    if not _table_exists("conversations"):
        op.create_table(
            "conversations",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("pair_key", sa.String(80), nullable=False, unique=True),
            sa.Column("last_message_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("last_message_preview", sa.String(240), nullable=False, server_default=""),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
    if not _index_exists("conversations", "ix_conversations_pair_key"):
        op.create_index("ix_conversations_pair_key", "conversations", ["pair_key"], unique=True)
    if not _index_exists("conversations", "ix_conversations_last_message_at"):
        op.create_index("ix_conversations_last_message_at", "conversations", ["last_message_at"])

    if not _table_exists("conversation_participants"):
        op.create_table(
            "conversation_participants",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("conversation_id", sa.String(36), sa.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("archived", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("muted", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("hidden_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("last_read_message_id", sa.String(36), nullable=True),
            sa.Column("last_read_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("joined_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("conversation_id", "user_id", name="uq_conversation_participant"),
        )
    if not _index_exists("conversation_participants", "ix_conv_participants_user_state"):
        op.create_index(
            "ix_conv_participants_user_state",
            "conversation_participants",
            ["user_id", "archived", "hidden_at"],
        )

    if not _table_exists("dm_messages"):
        op.create_table(
            "dm_messages",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("conversation_id", sa.String(36), sa.ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False),
            sa.Column("sender_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("content", sa.Text(), nullable=False, server_default=""),
            sa.Column("reply_to_id", sa.String(36), sa.ForeignKey("dm_messages.id", ondelete="SET NULL"), nullable=True),
            sa.Column("edited", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("edited_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("deleted", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
    if not _index_exists("dm_messages", "ix_dm_messages_conv_created"):
        op.create_index("ix_dm_messages_conv_created", "dm_messages", ["conversation_id", "created_at"])

    if not _table_exists("message_attachments"):
        op.create_table(
            "message_attachments",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("message_id", sa.String(36), sa.ForeignKey("dm_messages.id", ondelete="CASCADE"), nullable=True),
            sa.Column("uploader_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("filename", sa.String(80), nullable=False, unique=True),
            sa.Column("original_name", sa.String(255), nullable=False),
            sa.Column("mime_type", sa.String(120), nullable=False),
            sa.Column("file_size", sa.Integer(), nullable=False),
            sa.Column("kind", sa.String(20), nullable=False),
            sa.Column("url", sa.String(500), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
    if not _index_exists("message_attachments", "ix_message_attachments_message_id"):
        op.create_index("ix_message_attachments_message_id", "message_attachments", ["message_id"])

    if not _table_exists("message_reactions"):
        op.create_table(
            "message_reactions",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("message_id", sa.String(36), sa.ForeignKey("dm_messages.id", ondelete="CASCADE"), nullable=False),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("emoji", sa.String(16), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("message_id", "user_id", "emoji", name="uq_dm_message_reaction"),
        )

    if not _table_exists("message_receipts"):
        op.create_table(
            "message_receipts",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("message_id", sa.String(36), sa.ForeignKey("dm_messages.id", ondelete="CASCADE"), nullable=False),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("status", sa.String(16), nullable=False, server_default="delivered"),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("message_id", "user_id", name="uq_dm_message_receipt"),
        )

    if not _table_exists("user_presence"):
        op.create_table(
            "user_presence",
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
            sa.Column("status", sa.String(16), nullable=False, server_default="offline"),
            sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False),
        )

    if not _table_exists("user_blocks"):
        op.create_table(
            "user_blocks",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("blocker_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("blocked_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("blocker_id", "blocked_id", name="uq_user_block_pair"),
        )

    if not _table_exists("user_reports"):
        op.create_table(
            "user_reports",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("reporter_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("reported_user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("conversation_id", sa.String(36), nullable=True),
            sa.Column("reason", sa.String(500), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )

    if not _table_exists("conversation_settings"):
        op.create_table(
            "conversation_settings",
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
            sa.Column("allow_dms_from", sa.String(20), nullable=False, server_default="everyone"),
            sa.Column("read_receipts_enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )


def downgrade() -> None:
    for table in (
        "conversation_settings",
        "user_reports",
        "user_blocks",
        "user_presence",
        "message_receipts",
        "message_reactions",
        "message_attachments",
        "dm_messages",
        "conversation_participants",
        "conversations",
    ):
        if _table_exists(table):
            op.drop_table(table)
