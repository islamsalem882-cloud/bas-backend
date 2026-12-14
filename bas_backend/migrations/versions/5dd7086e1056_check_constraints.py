"""check constraints

Revision ID: 5dd7086e1056
Revises: 73fcd66b034c
Create Date: 2026-12-14 21:03:32.147898

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5dd7086e1056'
down_revision: Union[str, Sequence[str], None] = '73fcd66b034c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_participant_corner",
        "match_participants",
        "player_id IN ('P1','P2') AND ((player_id='P1' AND corner='red') OR (player_id='P2' AND corner='blue'))",
    )
    op.create_check_constraint(
        "ck_job_status",
        "processing_jobs",
        "status IN ('queued','running','retry_scheduled','succeeded','canceled','failed')",
    )
    op.create_check_constraint(
        "ck_official_score",
        "official_scores",
        "(score_p1 = 10 AND score_p2 BETWEEN 7 AND 9) OR (score_p2 = 10 AND score_p1 BETWEEN 7 AND 9)",
    )
    op.create_check_constraint(
        "ck_judge_score",
        "judge_assessments",
        "(score_p1 = 10 AND score_p2 BETWEEN 7 AND 9) OR (score_p2 = 10 AND score_p1 BETWEEN 7 AND 9)",
    )
    op.create_check_constraint(
        "ck_ai_suggestion",
        "ai_round_assessments",
        "(suggested_p1 IS NULL AND suggested_p2 IS NULL) OR (suggested_p1 = 10 AND suggested_p2 = 9) OR (suggested_p1 = 9 AND suggested_p2 = 10)",
    )
    op.create_check_constraint(
        "ck_ai_disclaimer",
        "ai_round_assessments",
        "(suggested_p1 IS NULL AND suggested_p2 IS NULL) OR (disclaimer_code IS NOT NULL AND disclaimer_code = 'AI_ASSIST_NOT_OFFICIAL')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_ai_disclaimer", "ai_round_assessments", type_="check")
    op.drop_constraint("ck_ai_suggestion", "ai_round_assessments", type_="check")
    op.drop_constraint("ck_judge_score", "judge_assessments", type_="check")
    op.drop_constraint("ck_official_score", "official_scores", type_="check")
    op.drop_constraint("ck_job_status", "processing_jobs", type_="check")
    op.drop_constraint("ck_participant_corner", "match_participants", type_="check")
