"""Item 5: Deterministic Majlis January Demo Seed tests (jobs 1, 2, 3, 5)."""
from __future__ import annotations

import json

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from app import actions
from app.actions import ActionEngine, ActionStore
from app.community import demo_majlis_jan as seed
from app.community.helpers import router as helpers_router
from app.community.impact import router as impact_router
from app.community.makers import router as makers_router
from app.community.moderation import router as moderation_router
from app.community.routes import router as community_router
from app.community.starter import router as starter_router
from app.community.volunteers import router as volunteers_router
from tests.fixtures.community.bind import install


@pytest.fixture
def client(tmp_path, monkeypatch):
    store = ActionStore(tmp_path / "majlis-seed.sqlite3")
    monkeypatch.setattr(actions, "_engine", ActionEngine(store))
    app = FastAPI()
    app.include_router(actions.router)
    app.include_router(community_router)
    app.include_router(moderation_router)
    app.include_router(impact_router)
    app.include_router(starter_router)
    app.include_router(helpers_router)
    app.include_router(makers_router)
    app.include_router(volunteers_router)
    install(app, store, tmp_path)
    c = TestClient(app)
    c.get("/api/session")
    yield c, store
    store.db.close()


def test_majlis_seed_cold_start_jobs_1_3_5_and_idempotency(client):
    base, store = client
    res1 = seed.apply_majlis_seed(store)
    assert res1["verify"]["ok"] is True, res1["verify"]
    res2 = seed.apply_majlis_seed(store)
    assert res2["verify"]["measured"] == res1["verify"]["measured"]

    # Real organic user experiences warm cold-start across jobs 1, 3, 5 + impact strip
    user = TestClient(base.app)
    user.get("/api/session")
    user.put(
        "/api/community/profiles/me",
        json={"handle": "live_tester", "age_band": "18+", "area": "Dubai Marina", "privacy": "public"},
    )

    # Job 1: asking about family doctor near Dubai Marina cites >=2 demo resident posts
    plan = user.post(
        "/api/community/starter/plan",
        json={
            "district": "Dubai Marina",
            "languages": ["English"],
            "weekly_need": "Find a family clinic",
            "question": "How do I find a good family doctor near Dubai Marina?",
        },
    ).json()
    assert plan["answer"]["answered"] is True
    assert len(plan["answer"]["citations"]) >= 2
    assert all(c["provenance"] == "demo_fixture" for c in plan["answer"]["citations"])
    assert len(plan["suggested_groups"]) == 2

    # Job 5: 1 live maker shop + 1 order_requested order, zero Paid states
    shops = user.get("/api/community/makers/shops").json()["shops"]
    assert len(shops) == 1
    assert shops[0]["provenance"] == "demo_fixture"
    assert shops[0]["licence_badge"] == "Maker tapped confirm"
    assert "Paid" not in json.dumps(shops)

    # Impact strip has seeded demo counts marked has_demo_data
    summary = user.get("/api/community/impact/summary").json()["metrics"]
    answered = next(m for m in summary if m["key"] == "answered_with_sources")
    assert answered["count"] >= 1 and answered["has_demo_data"] is True


def test_majlis_seed_reset_preserves_organic_data(client):
    base, store = client
    organic = TestClient(base.app)
    organic.get("/api/session")
    organic.put(
        "/api/community/profiles/me",
        json={"handle": "organic_resident", "age_band": "18+", "area": "JLT", "privacy": "public"},
    )
    organic_post_id = organic.post("/api/community/posts", json={"text": "Organic JLT post"}).json()["post"]["id"]

    seed.apply_majlis_seed(store)
    deleted = seed.reset_majlis_seed(store)
    assert deleted["cm_posts"] >= 7
    assert store.db.execute("SELECT COUNT(*) FROM cm_posts WHERE id=?", (organic_post_id,)).fetchone()[0] == 1
    assert store.db.execute("SELECT COUNT(*) FROM cm_posts WHERE id LIKE ?", (f"{seed.NAMESPACE}:%",)).fetchone()[0] == 0
