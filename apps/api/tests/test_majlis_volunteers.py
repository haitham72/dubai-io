"""Stretch 4(d): Thin Volunteer On-Call Board (Job 2)."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from app import actions
from app.actions import ActionEngine, ActionStore
from app.community.impact import router as impact_router
from app.community.routes import router as community_router
from app.community.volunteers import router as volunteers_router
from tests.fixtures.community.bind import install

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "majlis" / "volunteer_cases.json"


@pytest.fixture
def client(tmp_path, monkeypatch):
    store = ActionStore(tmp_path / "majlis-volunteers.sqlite3")
    monkeypatch.setattr(actions, "_engine", ActionEngine(store))
    app = FastAPI()
    app.include_router(actions.router)
    app.include_router(community_router)
    app.include_router(impact_router)
    app.include_router(volunteers_router)
    install(app, store, tmp_path)
    c = TestClient(app)
    c.get("/api/session")
    yield c, store
    store.db.close()


def _user(base: TestClient, handle: str) -> tuple[TestClient, str]:
    c = TestClient(base.app)
    c.get("/api/session")
    r = c.put(
        "/api/community/profiles/me",
        json={"handle": handle, "display_name": handle, "age_band": "18+", "area": "Dubai Marina", "privacy": "public"},
    )
    assert r.status_code == 200, r.text
    return c, r.json()["profile"]["owner"]


def test_volunteer_board_approve_contact_accept_and_resolve(client):
    fx = json.loads(FIXTURE.read_text(encoding="utf-8"))
    base, _store = client
    requester, _ = _user(base, "layla_req")
    vols = []
    for v in fx["volunteers"]:
        vc, vowner = _user(base, v["handle"])
        res = vc.put(
            "/api/community/volunteers/me",
            json={"district": v["district"], "skills": v["skills"], "available": True},
        )
        assert res.status_code == 200, res.text
        vols.append((vc, vowner))

    # 1. Create help request -> proposed, 0 notifications sent yet
    created = requester.post("/api/community/help-requests", json=fx["request"])
    assert created.status_code == 200, created.text
    req = created.json()["help_request"]
    assert req["status"] == "proposed"
    assert len(req["proposed_volunteers"]) == 2
    assert vols[0][0].get("/api/community/inbox").json()["unread_count"] == 0
    assert vols[1][0].get("/api/community/inbox").json()["unread_count"] == 0

    # 2. Requester approves ONLY the first volunteer -> status contacted (never accepted/matched), only 1 notified
    approved = requester.post(
        f"/api/community/help-requests/{req['id']}/approve-contact",
        json={"volunteer_owners": [vols[0][1]]},
    )
    assert approved.status_code == 200, approved.text
    assert approved.json()["help_request"]["status"] == "contacted"
    assert vols[0][0].get("/api/community/inbox").json()["unread_count"] == 1
    assert vols[1][0].get("/api/community/inbox").json()["unread_count"] == 0

    # 3. Approved volunteer accepts -> accepted -> requester resolves
    acc = vols[0][0].post(
        f"/api/community/help-requests/{req['id']}/respond",
        json={"decision": "accept"},
    )
    assert acc.status_code == 200, acc.text
    assert acc.json()["help_request"]["status"] == "accepted"
    assert acc.json()["help_request"]["accepted_by"] == vols[0][1]

    res = requester.post(f"/api/community/help-requests/{req['id']}/resolve")
    assert res.status_code == 200, res.text
    assert res.json()["help_request"]["status"] == "resolved"
    assert res.json()["help_request"]["resolved_at"]


def test_volunteer_board_failure_paths(client):
    fx = json.loads(FIXTURE.read_text(encoding="utf-8"))
    base, store = client
    requester, _ = _user(base, "req_fail")
    vol_c, vol_owner = _user(base, "vol_ok")
    unapproved_c, _ = _user(base, "vol_unapproved")

    vol_c.put(
        "/api/community/volunteers/me",
        json={"district": "Dubai Marina", "skills": ["moving"], "available": True},
    )
    # Past expiry or street-level district rejected (422)
    assert (
        requester.post(
            "/api/community/help-requests",
            json={**fx["request"], "expires_at": "2020-01-01T00:00:00Z"},
        ).status_code
        == 422
    )
    assert (
        requester.post(
            "/api/community/help-requests",
            json={**fx["request"], "district": "Street 12 Building 4, Dubai Marina"},
        ).status_code
        == 422
    )

    req = requester.post("/api/community/help-requests", json=fx["request"]).json()["help_request"]
    # Cannot resolve before volunteer accepts (409)
    assert requester.post(f"/api/community/help-requests/{req['id']}/resolve").status_code == 409

    requester.post(
        f"/api/community/help-requests/{req['id']}/approve-contact",
        json={"volunteer_owners": [vol_owner]},
    )
    # Unapproved volunteer cannot respond (403)
    assert (
        unapproved_c.post(
            f"/api/community/help-requests/{req['id']}/respond",
            json={"decision": "accept"},
        ).status_code
        == 403
    )

    # Expired request transitions to expired and rejects response (409)
    with store.lock:
        store.db.execute(
            "UPDATE cm_help_requests SET expires_at='2020-01-01T00:00:00Z' WHERE id=?",
            (req["id"],),
        )
        store.db.commit()
    resp_exp = vol_c.post(
        f"/api/community/help-requests/{req['id']}/respond",
        json={"decision": "accept"},
    )
    assert resp_exp.status_code == 409
    listed = requester.get("/api/community/help-requests").json()["help_requests"]
    assert next(r for r in listed if r["id"] == req["id"])["status"] == "expired"
