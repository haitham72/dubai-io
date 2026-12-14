"""Stretch 4(a): Event-backed helper record and thanks button (no scores or leaderboards)."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from app import actions
from app.actions import ActionEngine, ActionStore
from app.community.helpers import router as helpers_router
from app.community.impact import router as impact_router
from app.community.moderation import router as moderation_router
from app.community.routes import router as community_router
from app.community.starter import router as starter_router
from tests.fixtures.community.bind import install


@pytest.fixture
def client(tmp_path, monkeypatch):
    store = ActionStore(tmp_path / "majlis-helpers.sqlite3")
    monkeypatch.setattr(actions, "_engine", ActionEngine(store))
    app = FastAPI()
    app.include_router(actions.router)
    app.include_router(community_router)
    app.include_router(moderation_router)
    app.include_router(impact_router)
    app.include_router(starter_router)
    app.include_router(helpers_router)
    install(app, store, tmp_path)
    c = TestClient(app)
    c.get("/api/session")
    yield c, store
    store.db.close()


def _user(base: TestClient, handle: str) -> TestClient:
    c = TestClient(base.app)
    c.get("/api/session")
    r = c.put(
        "/api/community/profiles/me",
        json={"handle": handle, "display_name": handle, "age_band": "18+", "area": "Dubai Marina", "privacy": "public"},
    )
    assert r.status_code == 200, r.text
    return c


def test_helper_record_events_and_no_leaderboard(client):
    base, _store = client
    helper = _user(base, "huda_helper")
    asker = _user(base, "layla_asker")

    # Helper posts a family doctor answer
    answer_post = helper.post(
        "/api/community/posts",
        json={"text": "Family doctor near Dubai Marina: Marina Walk Clinic takes walk-ins."},
    ).json()["post"]

    # Asker runs starter -> cites helper's post -> taps to post question
    plan = asker.post(
        "/api/community/starter/plan",
        json={
            "district": "Dubai Marina",
            "languages": ["English"],
            "weekly_need": "Find a family clinic",
            "question": "How do I find a good family doctor near Dubai Marina?",
        },
    ).json()
    posted = asker.post(
        "/api/community/starter/post",
        json={"draft_id": plan["draft_id"], "snapshot_hash": plan["snapshot_hash"], "approved": True},
    ).json()
    q_pid = posted["post"]["id"]

    # Asker marks question resolved by helper
    res = asker.post(
        f"/api/community/posts/{q_pid}/resolve-question",
        json={"helper_handle": "huda_helper"},
    )
    assert res.status_code == 200, res.text
    assert res.json()["questions_resolved"] == 1

    # Asker sends thanks (and duplicate thanks for same post is idempotent)
    t1 = asker.post("/api/community/helpers/huda_helper/thanks", json={"post_id": answer_post["id"], "note": "Very helpful"})
    assert t1.status_code == 200, t1.text
    t2 = asker.post("/api/community/helpers/huda_helper/thanks", json={"post_id": answer_post["id"]})
    assert t2.status_code == 200

    rec = helper.get("/api/community/profiles/huda_helper/helper-record")
    assert rec.status_code == 200, rec.text
    body = rec.json()["record"]
    assert body["answers_cited"] == 1
    assert body["questions_resolved"] == 1
    assert body["thanks_received"] == 1
    for forbidden in ("score", "rank", "level", "leaderboard"):
        assert forbidden not in body


def test_helper_record_failure_paths(client):
    base, _store = client
    helper = _user(base, "huda_fail")
    asker = _user(base, "layla_fail")
    other = _user(base, "other_fail")

    q_pid = asker.post("/api/community/posts", json={"text": "Need moving tips in JLT"}).json()["post"]["id"]

    # Self-thanks refused (400)
    assert helper.post("/api/community/helpers/huda_fail/thanks").status_code == 400
    # Unknown helper (404)
    assert asker.post("/api/community/helpers/nobody_here/thanks").status_code == 404
    # Non-author cannot mark question resolved (403)
    assert other.post(f"/api/community/posts/{q_pid}/resolve-question", json={"helper_handle": "huda_fail"}).status_code == 403
    # Author cannot mark self as helper (400)
    assert asker.post(f"/api/community/posts/{q_pid}/resolve-question", json={"helper_handle": "layla_fail"}).status_code == 400
