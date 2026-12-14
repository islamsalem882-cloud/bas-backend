"""indexes

Revision ID: d39041aae69f
Revises: 5dd7086e1056
Create Date: 2026-12-14 21:12:05.598050

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd39041aae69f'
down_revision: Union[str, Sequence[str], None] = '5dd7086e1056'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "matches",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index(
        "uq_one_active_job",
        "processing_jobs",
        ["match_id"],
        unique=True,
        postgresql_where=sa.text("status IN ('queued','running','retry_scheduled')"),
    )
    op.create_index(
        "ix_ai_events_lookup", "ai_events", ["job_id", "player", "round", "peak_ms"]
    )
    op.create_index("ix_punch_events_type", "punch_events", ["punch_type"])
    op.create_index(
        "ix_matches_owner", "matches", ["owner_user_id", sa.text("created_at DESC")]
    )
    op.create_index("ix_jobs_status", "processing_jobs", ["status"])


def downgrade() -> None:
    op.drop_index("ix_jobs_status", table_name="processing_jobs")
    op.drop_index("ix_matches_owner", table_name="matches")
    op.drop_index("ix_punch_events_type", table_name="punch_events")
    op.drop_index("ix_ai_events_lookup", table_name="ai_events")
    op.drop_index("uq_one_active_job", table_name="processing_jobs")
    op.drop_column("matches", "created_at")