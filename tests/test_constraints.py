import uuid

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

from bas_backend.settings import Settings


@pytest.fixture(scope="module")
def engine():
    return create_engine(Settings().database_url)


@pytest.fixture()
def conn(engine):
    connection = engine.connect()
    trans = connection.begin()
    try:
        yield connection
    finally:
        trans.rollback()
        connection.close()


def _owner(conn):
    return conn.execute(
        text(
            "insert into users(email, password_hash, role) "
            "values (:e, 'h', 'coach') returning id"
        ),
        {"e": f"{uuid.uuid4()}@t.t"},
    ).scalar_one()


def _match(conn):
    owner = _owner(conn)
    return conn.execute(
        text(
            "insert into matches(owner_user_id, title, match_date, ruleset_id, rounds_planned, status) "
            "values (:o, 't', current_date, 'r1', 3, 'draft') returning id"
        ),
        {"o": owner},
    ).scalar_one()


def _video(conn, match_id):
    return conn.execute(
        text(
            "insert into videos(match_id, kind, storage_key, fps, w, h, duration_ms) "
            "values (:m, 'main', :k, 30, 1920, 1080, 60000) returning id"
        ),
        {"m": match_id, "k": str(uuid.uuid4())},
    ).scalar_one()


def _job(conn, match_id):
    video_id = _video(conn, match_id)
    return conn.execute(
        text(
            "insert into processing_jobs(match_id, video_id, status, stage, pipeline_release) "
            "values (:m, :v, 'queued', 'ingest', 'rel-1') returning id"
        ),
        {"m": match_id, "v": video_id},
    ).scalar_one()


def test_participant_corner_must_match_player(conn):
    match_id = _match(conn)
    with pytest.raises(IntegrityError):
        conn.execute(
            text(
                "insert into match_participants(match_id, player_id, corner, display_name) "
                "values (:m, 'P1', 'blue', 'x')"
            ),
            {"m": match_id},
        )


def test_participant_valid_corner_passes(conn):
    match_id = _match(conn)
    conn.execute(
        text(
            "insert into match_participants(match_id, player_id, corner, display_name) "
            "values (:m, 'P1', 'red', 'x')"
        ),
        {"m": match_id},
    )


def test_job_status_must_be_known(conn):
    match_id = _match(conn)
    video_id = _video(conn, match_id)
    with pytest.raises(IntegrityError):
        conn.execute(
            text(
                "insert into processing_jobs(match_id, video_id, status, stage, pipeline_release) "
                "values (:m, :v, 'bogus', 'ingest', 'rel-1')"
            ),
            {"m": match_id, "v": video_id},
        )


def test_official_score_must_be_10_and_7_to_9(conn):
    match_id = _match(conn)
    with pytest.raises(IntegrityError):
        conn.execute(
            text(
                "insert into official_scores(match_id, round, judge_label, score_p1, score_p2, source) "
                "values (:m, 1, 'J1', 10, 10, 'manual')"
            ),
            {"m": match_id},
        )


def test_judge_score_must_be_10_and_7_to_9(conn):
    match_id = _match(conn)
    judge = _owner(conn)
    with pytest.raises(IntegrityError):
        conn.execute(
            text(
                "insert into judge_assessments(match_id, round, judge_user_id, score_p1, score_p2) "
                "values (:m, 1, :j, 9, 8)"
            ),
            {"m": match_id, "j": judge},
        )


def test_ai_suggestion_must_be_10_9_or_9_10(conn):
    match_id = _match(conn)
    job_id = _job(conn, match_id)
    with pytest.raises(IntegrityError):
        conn.execute(
            text(
                "insert into ai_round_assessments(job_id, round_number, candidate_winner, suggested_p1, suggested_p2, confidence) "
                "values (:j, 1, 'P1', 10, 8, 0.5)"
            ),
            {"j": job_id},
        )


def test_ai_suggestion_requires_disclaimer(conn):
    match_id = _match(conn)
    job_id = _job(conn, match_id)
    with pytest.raises(IntegrityError):
        conn.execute(
            text(
                "insert into ai_round_assessments(job_id, round_number, candidate_winner, suggested_p1, suggested_p2, confidence) "
                "values (:j, 1, 'P1', 10, 9, 0.5)"
            ),
            {"j": job_id},
        )