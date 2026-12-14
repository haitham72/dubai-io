"""Job 1 (Newcomer Starter Path) + Impact Strip event tests."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from app import actions
from app.actions import ActionEngine, ActionStore
from app.community import moderation
from app.community.impact import router as impact_router
from app.community.moderation import router as moderation_router
from app.community.routes import router as community_router
from app.community.starter import router as starter_router
from tests.fixtures.community.bind import install

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "majlis" / "starter_cases.json"


@pytest.fixture
def client(tmp_path, monkeypatch):
    store = ActionStore(tmp_path / "majlis-starter.sqlite3")
    monkeypatch.setattr(actions, "_engine", ActionEngine(store))
    app = FastAPI()
    app.include_router(actions.router)
    app.include_router(community_router)
    app.include_router(moderation_router)
    app.include_router(impact_router)
    app.include_router(starter_router)
    install(app, store, tmp_path)
    c = TestClient(app)
    c.get("/api/session")
    yield c, store
    store.db.close()


def _user(base: TestClient, handle: str, area: str = "Dubai Marina") -> tuple[TestClient, str]:
    c = TestClient(base.app)
    c.get("/api/session")
    r = c.put(
        "/api/community/profiles/me",
        json={"handle": handle, "display_name": handle, "age_band": "18+", "area": area, "privacy": "public"},
    )
    assert r.status_code == 200, r.text
    return c, r.json()["profile"]["owner"]


def test_starter_answered_with_citations_no_answer_and_live_impact_strip(client):
    fx = json.loads(FIXTURE.read_text(encoding="utf-8"))
    base, store = client
    mod_c, mod_owner = _user(base, "mod_user")
    with store.lock:
        moderation.grant_moderator(store, mod_owner, granted_by="test")
        store.db.commit()

    # Seed public groups and one private group
    public_gids = []
    private_gid = None
    for g in fx["groups"]:
        res = mod_c.post("/api/community/groups", json=g)
        assert res.status_code == 200, res.text
        gid = res.json()["group"]["id"]
        if g["visibility"] == "private":
            private_gid = gid
        else:
            public_gids.append(gid)

    # Seed 2 clean resident posts + 1 held post + 1 private-group post
    expected_cited_ids = set()
    for p in fx["resident_posts"]:
        uc, _ = _user(base, p["handle"], p["area"])
        post_res = uc.post("/api/community/posts", json={"text": p["text"]})
        assert post_res.status_code == 200, post_res.text
        if not post_res.json()["held"]:
            expected_cited_ids.add(post_res.json()["post"]["id"])
        else:
            held_pid = post_res.json()["post"]["id"]
    private_post = mod_c.post(
        "/api/community/posts",
        json={"text": "Private family doctor near Dubai Marina clinic referral.", "group_id": private_gid},
    )
    assert private_post.status_code == 200
    private_pid = private_post.json()["post"]["id"]

    # Newcomer runs 4-step starter path
    newcomer, newcomer_owner = _user(base, "layla_newcomer", "JLT")
    plan_res = newcomer.post("/api/community/starter/plan", json=fx["answered_question"])
    assert plan_res.status_code == 200, plan_res.text
    plan = plan_res.json()

    assert plan["posted"] is False and plan["auto_joined"] is False
    assert plan["district"] == "Dubai Marina"
    assert plan["answer"]["answered"] is True
    cited_ids = {c["post_id"] for c in plan["answer"]["citations"]}
    assert cited_ids == expected_cited_ids
    assert held_pid not in cited_ids
    assert private_pid not in cited_ids
    assert len(plan["suggested_groups"]) == 2
    assert all(not g["is_member"] for g in plan["suggested_groups"])

    # Nothing posted before tap
    before_posts = store.db.execute(
        "SELECT COUNT(*) FROM cm_posts WHERE owner=?", (newcomer_owner,)
    ).fetchone()[0]
    assert before_posts == 0

    # User taps to join first suggested group, then taps to post
    chosen_gid = plan["suggested_groups"][0]["id"]
    assert newcomer.post(f"/api/community/groups/{chosen_gid}/join").status_code == 200
    posted = newcomer.post(
        "/api/community/starter/post",
        json={
            "draft_id": plan["draft_id"],
            "snapshot_hash": plan["snapshot_hash"],
            "group_id": chosen_gid,
            "approved": True,
        },
    )
    assert posted.status_code == 200, posted.text
    assert posted.json()["held"] is False
    assert posted.json()["post"]["text"] == fx["answered_question"]["question"]

    # Second question with no resident evidence -> honest no_answer
    plan2 = newcomer.post("/api/community/starter/plan", json=fx["unanswered_question"]).json()
    assert plan2["answer"]["answered"] is False
    assert plan2["answer"]["citations"] == []
    assert "Not enough evidence" in plan2["answer"]["honest_notice"]
    post2 = newcomer.post(
        "/api/community/starter/post",
        json={"draft_id": plan2["draft_id"], "snapshot_hash": plan2["snapshot_hash"], "approved": True},
    )
    assert post2.status_code == 200

    # Moderator releases the held post live -> impact counter post_released increments
    q_events = mod_c.get("/api/community/moderation/queue").json()["events"]
    held_ev = next(e for e in q_events if e["target_id"] == held_pid)
    assert mod_c.post(f"/api/community/moderation/{held_ev['id']}/resolve", json={"decision": "release"}).status_code == 200

    # Impact strip reflects real DB events only (wins + honesty counters)
    summary = newcomer.get("/api/community/impact/summary")
    assert summary.status_code == 200, summary.text
    by_key = {m["key"]: m for m in summary.json()["metrics"]}
    assert by_key["answered_with_sources"]["count"] == 1
    assert by_key["question_routed"]["count"] == 1
    assert by_key["no_answer"]["count"] == 1 and by_key["no_answer"]["category"] == "honesty"
    assert by_key["post_held"]["count"] == 1
    assert by_key["post_released"]["count"] == 1 and by_key["post_released"]["category"] == "honesty"

    # Clicking metric opens event list
    ev_list = newcomer.get("/api/community/impact/events", params={"metric": "answered_with_sources"})
    assert ev_list.status_code == 200
    assert ev_list.json()["count"] == 1
    assert ev_list.json()["events"][0]["entity_id"] == posted.json()["post"]["id"]


def test_starter_and_impact_failure_paths(client):
    fx = json.loads(FIXTURE.read_text(encoding="utf-8"))
    base, store = client
    newcomer, owner = _user(base, "fail_newcomer")

    # Rejects street-level address / coordinates (district-only)
    bad_dist = newcomer.post(
        "/api/community/starter/plan",
        json={**fx["answered_question"], "district": "Building 42 Street 5, Dubai Marina"},
    )
    assert bad_dist.status_code == 422

    bad_unknown = newcomer.post(
        "/api/community/starter/plan",
        json={**fx["answered_question"], "district": "Atlantis Mars"},
    )
    assert bad_unknown.status_code == 422

    # Plan succeeds; posting without approval (400) or wrong hash (409) fails and writes 0 posts
    plan = newcomer.post("/api/community/starter/plan", json=fx["answered_question"]).json()
    assert newcomer.post(
        "/api/community/starter/post",
        json={"draft_id": plan["draft_id"], "snapshot_hash": plan["snapshot_hash"], "approved": False},
    ).status_code == 400
    assert newcomer.post(
        "/api/community/starter/post",
        json={"draft_id": plan["draft_id"], "snapshot_hash": "wronghash123", "approved": True},
    ).status_code == 409
    assert store.db.execute("SELECT COUNT(*) FROM cm_posts WHERE owner=?", (owner,)).fetchone()[0] == 0

    # Unknown impact metric returns 422
    assert newcomer.get("/api/community/impact/events", params={"metric": "invented_metric"}).status_code == 422
