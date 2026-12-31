"""Create users and login audit tables."""

import sqlalchemy as sa

from alembic import op


revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_table(
        "login_audit",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("attempted_email", sa.String(length=320), nullable=False),
        sa.Column("success", sa.Boolean(), nullable=False),
        sa.Column("reason", sa.String(length=40), nullable=False),
        sa.Column("client_ip", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_login_audit_attempted_email", "login_audit", ["attempted_email"])
    op.create_index("ix_login_audit_created_at", "login_audit", ["created_at"])
    op.create_index("ix_login_audit_success", "login_audit", ["success"])


def downgrade() -> None:
    op.drop_index("ix_login_audit_success", table_name="login_audit")
    op.drop_index("ix_login_audit_created_at", table_name="login_audit")
    op.drop_index("ix_login_audit_attempted_email", table_name="login_audit")
    op.drop_table("login_audit")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
