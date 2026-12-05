"""initial loqui production schema

Revision ID: 20261205_0001
Revises:
Create Date: 2026-12-05 07:45:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261205_0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _table_exists(name: str) -> bool:
    bind = op.get_bind()
    return sa.inspect(bind).has_table(name)


def _index_exists(table_name: str, index_name: str) -> bool:
    bind = op.get_bind()
    return any(ix["name"] == index_name for ix in sa.inspect(bind).get_indexes(table_name))


def upgrade() -> None:
    if not _table_exists("users"):
        op.create_table(
            "users",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("username", sa.String(64), nullable=False, unique=True),
            sa.Column("email", sa.String(255), nullable=False, unique=True),
            sa.Column("display_name", sa.String(100), nullable=False),
            sa.Column("password_hash", sa.String(255), nullable=False),
            sa.Column("avatar_url", sa.String(500), nullable=False, server_default="/loqui-logo.svg"),
            sa.Column("status", sa.String(20), nullable=False, server_default="online"),
            sa.Column("custom_status", sa.String(160), nullable=False, server_default=""),
            sa.Column("bio", sa.Text(), nullable=False, server_default=""),
            sa.Column("banner_color", sa.String(32), nullable=False, server_default="#24113d"),
            sa.Column("role", sa.String(20), nullable=False, server_default="user"),
            sa.Column("token_version", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("failed_login_attempts", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True),
            sa.Column("mfa_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("mfa_secret", sa.String(64), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_users_username", "users", ["username"], unique=True)
        op.create_index("ix_users_email", "users", ["email"], unique=True)

    if not _table_exists("refresh_sessions"):
        op.create_table(
            "refresh_sessions",
            sa.Column("jti", sa.String(64), primary_key=True),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("revoked", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("replaced_by_jti", sa.String(64), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_refresh_sessions_user_id", "refresh_sessions", ["user_id"])

    if not _table_exists("password_reset_tokens"):
        op.create_table(
            "password_reset_tokens",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("token_hash", sa.String(64), nullable=False, unique=True),
            sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("used", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_password_reset_tokens_user_id", "password_reset_tokens", ["user_id"])
        op.create_index("ix_password_reset_tokens_token_hash", "password_reset_tokens", ["token_hash"], unique=True)

    if not _table_exists("uploads"):
        op.create_table(
            "uploads",
            sa.Column("filename", sa.String(80), primary_key=True),
            sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_uploads_owner_id", "uploads", ["owner_id"])

    if not _table_exists("servers"):
        op.create_table(
            "servers",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column("icon_initials", sa.String(4), nullable=False),
            sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )

    if not _table_exists("server_members"):
        op.create_table(
            "server_members",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("server_id", sa.String(36), sa.ForeignKey("servers.id", ondelete="CASCADE"), nullable=False),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("role", sa.String(20), nullable=False, server_default="member"),
            sa.Column("joined_at", sa.DateTime(timezone=True), nullable=True),
            sa.UniqueConstraint("server_id", "user_id", name="uq_server_member"),
        )

    if not _table_exists("invites"):
        op.create_table(
            "invites",
            sa.Column("code", sa.String(24), primary_key=True),
            sa.Column("server_id", sa.String(36), sa.ForeignKey("servers.id", ondelete="CASCADE"), nullable=False),
            sa.Column("created_by", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("uses", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("max_uses", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )

    if not _table_exists("channels"):
        op.create_table(
            "channels",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("server_id", sa.String(36), sa.ForeignKey("servers.id", ondelete="CASCADE"), nullable=False),
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column("type", sa.String(16), nullable=False, server_default="text"),
            sa.Column("topic", sa.String(255), nullable=False, server_default=""),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )

    if not _table_exists("messages"):
        op.create_table(
            "messages",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("channel_id", sa.String(80), nullable=False),
            sa.Column("author_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("content", sa.Text(), nullable=False, server_default=""),
            sa.Column("image_url", sa.String(500), nullable=True),
            sa.Column("edited", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_messages_channel_id", "messages", ["channel_id"])

    if not _index_exists("messages", "ix_messages_channel_created"):
        op.create_index("ix_messages_channel_created", "messages", ["channel_id", "created_at"])

    if not _table_exists("friendships"):
        op.create_table(
            "friendships",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("friend_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
            sa.UniqueConstraint("user_id", "friend_id", name="uq_friendship_pair"),
        )

    if not _table_exists("community_topics"):
        op.create_table(
            "community_topics",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("author_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("title", sa.String(200), nullable=False),
            sa.Column("content", sa.Text(), nullable=False),
            sa.Column("tag", sa.String(60), nullable=True),
            sa.Column("pinned", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )

    if not _table_exists("topic_upvotes"):
        op.create_table(
            "topic_upvotes",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column(
                "topic_id", sa.String(36), sa.ForeignKey("community_topics.id", ondelete="CASCADE"), nullable=False
            ),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.UniqueConstraint("topic_id", "user_id", name="uq_topic_upvote"),
        )

    if not _table_exists("topic_replies"):
        op.create_table(
            "topic_replies",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column(
                "topic_id", sa.String(36), sa.ForeignKey("community_topics.id", ondelete="CASCADE"), nullable=False
            ),
            sa.Column("author_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("content", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        )


def downgrade() -> None:
    for tbl in (
        "topic_replies",
        "topic_upvotes",
        "community_topics",
        "friendships",
        "messages",
        "channels",
        "invites",
        "server_members",
        "servers",
        "uploads",
        "password_reset_tokens",
        "refresh_sessions",
        "users",
    ):
        if _table_exists(tbl):
            op.drop_table(tbl)
