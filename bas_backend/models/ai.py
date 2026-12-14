import uuid

from sqlalchemy import Float, ForeignKey, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from bas_backend.models.base import Base


class AiEvent(Base):
    __tablename__ = "ai_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("processing_jobs.id"), nullable=False
    )
    match_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False
    )
    round: Mapped[int] = mapped_column(Integer, nullable=False)
    player: Mapped[str] = mapped_column(String(8), nullable=False)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    start_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    end_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    peak_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    attributes: Mapped[dict] = mapped_column(JSONB, nullable=False)


class PunchEvent(Base):
    __tablename__ = "punch_events"

    event_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("ai_events.id"), primary_key=True
    )
    punch_type: Mapped[str] = mapped_column(String(32), nullable=False)
    hand_side: Mapped[str] = mapped_column(String(16), nullable=False)
    hand_role: Mapped[str] = mapped_column(String(16), nullable=False)
    target_zone: Mapped[str] = mapped_column(String(32), nullable=False)
    outcome: Mapped[str] = mapped_column(String(32), nullable=False)
    combination_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("combinations.id")
    )


class DefensiveEvent(Base):
    __tablename__ = "defensive_events"

    event_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("ai_events.id"), primary_key=True
    )
    defense_type: Mapped[str] = mapped_column(String(32), nullable=False)
    against_event_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


class Combination(Base):
    __tablename__ = "combinations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("processing_jobs.id"), nullable=False
    )
    player_id: Mapped[str] = mapped_column(String(8), nullable=False)
    round_number: Mapped[int] = mapped_column(Integer, nullable=False)
    pattern: Mapped[str] = mapped_column(String(64), nullable=False)
    event_ids: Mapped[list[uuid.UUID]] = mapped_column(
        ARRAY(UUID(as_uuid=True)), nullable=False
    )


class PerformanceMetric(Base):
    __tablename__ = "performance_metrics"

    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("processing_jobs.id"), primary_key=True
    )
    player_id: Mapped[str] = mapped_column(String(8), primary_key=True)
    round_number: Mapped[int] = mapped_column(Integer, primary_key=True)
    metric_key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    sample_size: Mapped[int] = mapped_column(Integer, nullable=False)
    reliability: Mapped[float] = mapped_column(Float, nullable=False)


class AiRoundAssessment(Base):
    __tablename__ = "ai_round_assessments"

    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("processing_jobs.id"), primary_key=True
    )
    round_number: Mapped[int] = mapped_column(Integer, primary_key=True)
    candidate_winner: Mapped[str] = mapped_column(String(8), nullable=False)
    suggested_p1: Mapped[int | None] = mapped_column(Integer)
    suggested_p2: Mapped[int | None] = mapped_column(Integer)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    disclaimer_code: Mapped[str | None] = mapped_column(String(64))


class CoachingReport(Base):
    __tablename__ = "coaching_reports"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("uuidv7()")
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("processing_jobs.id"), nullable=False
    )
    player_id: Mapped[str] = mapped_column(String(8), nullable=False)
    language: Mapped[str] = mapped_column(String(8), nullable=False)
    report_jsonb: Mapped[dict] = mapped_column(JSONB, nullable=False)
    generator: Mapped[str] = mapped_column(String(64), nullable=False)


class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("uuidv7()")
    )
    report_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("coaching_reports.id"), nullable=False
    )
    weakness_code: Mapped[str] = mapped_column(String(64), nullable=False)
    exercise_id: Mapped[str] = mapped_column(String(64), nullable=False)
    evidence: Mapped[str] = mapped_column(Text, nullable=False)
    reliability: Mapped[float] = mapped_column(Float, nullable=False)