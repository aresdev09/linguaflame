"""add winter 2027 features

Revision ID: a7f2c9d41b80
Revises: f3a9c1d47e21
Create Date: 2026-12-25 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a7f2c9d41b80"
down_revision: str | Sequence[str] | None = "f3a9c1d47e21"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

BIGINT = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def upgrade() -> None:
    """Создаёт таблицы новогодних функций, не затрагивая существующие данные."""
    op.create_table(
        "winter_profiles",
        sa.Column("user_id", BIGINT, nullable=False),
        sa.Column("fragments", sa.Integer(), server_default="0", nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_table(
        "winter_inventory",
        sa.Column("user_id", BIGINT, nullable=False),
        sa.Column("item_id", sa.String(length=32), nullable=False),
        sa.Column("count", sa.Integer(), server_default="1", nullable=False),
        sa.Column("first_obtained_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("user_id", "item_id"),
    )
    op.create_table(
        "winter_drops",
        sa.Column("id", BIGINT, nullable=False),
        sa.Column("user_id", BIGINT, nullable=False),
        sa.Column("activity_id", BIGINT, nullable=True),
        sa.Column("item_id", sa.String(length=32), nullable=False),
        sa.Column("is_duplicate", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("fragments_awarded", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["activity_id"], ["activity_log.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "activity_id", name="uq_winter_drops_activity"),
    )
    op.create_index(
        "ix_winter_drops_user_id_created_at", "winter_drops", ["user_id", "created_at"]
    )
    op.create_table(
        "achievements",
        sa.Column("user_id", BIGINT, nullable=False),
        sa.Column("code", sa.String(length=48), nullable=False),
        sa.Column("unlocked_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("user_id", "code"),
    )
    op.create_table(
        "learning_roadmaps",
        sa.Column("id", BIGINT, nullable=False),
        sa.Column("user_id", BIGINT, nullable=False),
        sa.Column("goal_code", sa.String(length=32), nullable=False),
        sa.Column("custom_goal", sa.Text(), nullable=True),
        sa.Column("level", sa.String(length=2), nullable=True),
        sa.Column("start_level", sa.String(length=2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_table(
        "twelve_day_progress",
        sa.Column("id", BIGINT, nullable=False),
        sa.Column("user_id", BIGINT, nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("day", sa.Integer(), nullable=False),
        sa.Column("challenge_type", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=16), server_default="started", nullable=False),
        sa.Column("correct_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("total_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reward_granted", sa.Boolean(), server_default="false", nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "year", "day", name="uq_twelve_day_progress"),
    )
    op.create_index(
        "ix_twelve_day_progress_user_year", "twelve_day_progress", ["user_id", "year"]
    )
    op.create_table(
        "winter_boss_attempts",
        sa.Column("id", BIGINT, nullable=False),
        sa.Column("user_id", BIGINT, nullable=False),
        sa.Column("level", sa.String(length=2), nullable=False),
        sa.Column("status", sa.String(length=16), server_default="in_progress", nullable=False),
        sa.Column("questions", sa.JSON(), nullable=False),
        sa.Column("current_index", sa.Integer(), server_default="0", nullable=False),
        sa.Column("correct_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("total_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("answers", sa.JSON(), nullable=False),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("percent", sa.Float(), nullable=True),
        sa.Column("strengths", sa.JSON(), nullable=False),
        sa.Column("weaknesses", sa.JSON(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_winter_boss_user_status", "winter_boss_attempts", ["user_id", "status"])


def downgrade() -> None:
    """Удаляет только таблицы новогоднего обновления."""
    op.drop_index("ix_winter_boss_user_status", table_name="winter_boss_attempts")
    op.drop_table("winter_boss_attempts")
    op.drop_index("ix_twelve_day_progress_user_year", table_name="twelve_day_progress")
    op.drop_table("twelve_day_progress")
    op.drop_table("learning_roadmaps")
    op.drop_table("achievements")
    op.drop_index("ix_winter_drops_user_id_created_at", table_name="winter_drops")
    op.drop_table("winter_drops")
    op.drop_table("winter_inventory")
    op.drop_table("winter_profiles")
