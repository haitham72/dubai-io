"""Job 3: pre-publish safety hold, fail-closed checks, and moderator review queue."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from app import actions
from app.actions import ActionEngine, ActionStore
from app.community import moderation
from app.community.agents import router as agents_router
from app.community.moderation import router as moderation_router
from app.community.routes import create_checked_post, router as community_router
from tests.fixtures.community.bind import install

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "majlis" / "moderation_cases.json"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("CM_SOURCE_ALLOWLIST", "gov.ae,dubai.ae,rta.ae")
    store = ActionStore(tmp_path / "majlis-mod.sqlite3")
    monkeypatch.setattr(actions, "_engine", ActionEngine(store))
    app = FastAPI()
    app.include_router(actions.router)
    app.include_router(community_router)
    app.include_router(moderation_router)
    app.include_router(agents_router)
    install(app, store, tmp_path)
    mod_client = TestClient(app)
    mod_client.get("/api/session")
    yield mod_client, store
    store.db.close()


def _new_user(base_client: TestClient, handle: str) -> tuple[TestClient, str]:
    c = TestClient(base_client.app)
    c.get("/api/session")
    r = c.put(
        "/api/community/profiles/me",
        json={"handle": handle, "display_name": handle, "age_band": "18+", "area": "Dubai Marina", "privacy": "public"},
    )
    assert r.status_code == 200, r.text
    return c, r.json()["profile"]["owner"]


def test_moderator_queue_hold_appeal_ask_release_and_uphold(client):
    cases = json.loads(FIXTURE.read_text(encoding="utf-8"))
    base, store = client
    mod_c, mod_owner = _new_user(base, "marina_mod")
    author_c, _author_owner = _new_user(base, "marina_author")
    reader_c, _reader_owner = _new_user(base, "marina_reader")

    with store.lock:
        moderation.grant_moderator(store, mod_owner, granted_by="test")
        store.db.commit()

    # Reader follows author so feed visibility is immediately testable.
    assert reader_c.post("/api/community/follows/marina_author").status_code == 200
    gid = mod_c.post(
        "/api/community/groups",
        json={"name": "Marina Neighbours", "handle": "marina-neighbours", "visibility": "public"},
    ).json()["group"]["id"]
    assert author_c.post(f"/api/community/groups/{gid}/join").status_code == 200
    assert reader_c.post(f"/api/community/groups/{gid}/join").status_code == 200

    # 1. Clean post publishes immediately
    clean = author_c.post("/api/community/posts", json={"text": cases["clean_post"]["text"], "group_id": gid})
    assert clean.status_code == 200, clean.text
    assert clean.json()["held"] is False
    clean_pid = clean.json()["post"]["id"]
    assert clean_pid in [p["id"] for p in reader_c.get("/api/community/feed").json()["posts"]]

    # 2. False-positive post is held before publish and hidden everywhere
    fp = author_c.post("/api/community/posts", json={"text": cases["false_positive_post"]["text"], "group_id": gid})
    assert fp.status_code == 200, fp.text
    fp_body = fp.json()
    assert fp_body["held"] is True
    fp_pid = fp_body["post"]["id"]
    fp_ev_id = fp_body["moderation_event"]["id"]
    assert fp_body["rule_name"] == cases["false_positive_post"]["expected_rule"]
    assert reader_c.get(f"/api/community/posts/{fp_pid}").status_code == 404
    assert fp_pid not in [p["id"] for p in reader_c.get("/api/community/feed").json()["posts"]]
    assert fp_pid not in [p["id"] for p in reader_c.get("/api/community/search", params={"q": "viewing"}).json()["posts"]]
    assert fp_pid not in [p["id"] for p in reader_c.get(f"/api/community/groups/{gid}/posts").json()["posts"]]
    assert fp_pid not in [it.get("id") for it in reader_c.get("/api/community/discovery").json()["items"]]

    # Author submits appeal
    appeal = author_c.post(
        f"/api/community/moderation/{fp_ev_id}/appeal",
        json={"appeal_text": cases["false_positive_post"]["appeal_text"]},
    )
    assert appeal.status_code == 200, appeal.text
    assert appeal.json()["event"]["appeal_text"] == cases["false_positive_post"]["appeal_text"]

    # Moderator sees appeal in queue and asks author first
    q = mod_c.get("/api/community/moderation/queue", params={"group_id": gid}).json()["events"]
    fp_item = next(e for e in q if e["id"] == fp_ev_id)
    assert fp_item["rule_name"] == "scam_pattern"
    assert fp_item["appeal_text"] == cases["false_positive_post"]["appeal_text"]

    asked = mod_c.post(
        f"/api/community/moderation/{fp_ev_id}/resolve",
        json={"decision": "ask_author", "note": "Please confirm you are not requesting payment."},
    )
    assert asked.status_code == 200, asked.text
    assert asked.json()["event"]["status"] == "needs_author_info"
    assert reader_c.get(f"/api/community/posts/{fp_pid}").status_code == 404

    # Moderator releases the held innocent post live
    released = mod_c.post(
        f"/api/community/moderation/{fp_ev_id}/resolve",
        json={"decision": "release", "note": "Newcomer safety question, safe to publish."},
    )
    assert released.status_code == 200, released.text
    assert released.json()["event"]["status"] == "released"
    assert reader_c.get(f"/api/community/posts/{fp_pid}").status_code == 200
    assert fp_pid in [p["id"] for p in reader_c.get("/api/community/feed").json()["posts"]]
    assert fp_pid in [p["id"] for p in reader_c.get(f"/api/community/groups/{gid}/posts").json()["posts"]]

    # Decision log records who and when for every decision
    decisions = mod_c.get(f"/api/community/moderation/{fp_ev_id}/decisions").json()["decisions"]
    assert [d["decision"] for d in decisions] == ["ask_author", "release"]
    assert all(d["actor"] == mod_owner and d["decided_at"] for d in decisions)

    # 3. Political / scam post upheld stays hidden; agent publish also goes through hold
    pol = author_c.post("/api/community/posts", json={"text": cases["political_post"]["text"]})
    assert pol.status_code == 200 and pol.json()["held"] is True
    pol_ev = pol.json()["moderation_event"]["id"]
    pol_pid = pol.json()["post"]["id"]
    upheld = mod_c.post(f"/api/community/moderation/{pol_ev}/resolve", json={"decision": "uphold", "note": "Rule T&C 2.5"})
    assert upheld.status_code == 200 and upheld.json()["event"]["status"] == "upheld"
    assert reader_c.get(f"/api/community/posts/{pol_pid}").status_code == 404

    draft = author_c.post(
        "/api/community/answers/draft",
        json={
            "question": "Rental transfer?",
            "text": cases["scam_post"]["text"],
            "sources": [{"title": "Dubai Land", "url": "https://dubai.ae/rent", "publisher": "Dubai", "as_of": "2026-12-14"}],
        },
    ).json()["draft"]
    approved = author_c.post(
        f"/api/community/answers/{draft['id']}/approve",
        json={"revision": draft["revision"], "snapshot_hash": draft["snapshot_hash"]},
    )
    assert approved.status_code == 200, approved.text
    assert approved.json()["held"] is True
    assert approved.json()["status"] == "held"
    assert reader_c.get(f"/api/community/posts/{approved.json()['post_id']}").status_code == 404


def test_moderation_fail_closed_model_reason_only_and_authz_failures(client):
    base, store = client
    mod_c, mod_owner = _new_user(base, "mod_fail_test")
    author_c, author_owner = _new_user(base, "author_fail_test")
    outsider_c, _outsider_owner = _new_user(base, "outsider_fail_test")

    with store.lock:
        moderation.grant_moderator(store, mod_owner, granted_by="test")
        store.db.commit()

    # 1. Fail closed when safety check raises
    def crashing_checker(_text: str):
        raise RuntimeError("safety model crashed")

    with store.lock:
        pid1, ev1, screen1 = create_checked_post(
            store, author_owner, "Normal looking post", None, safety_checker=crashing_checker
        )
        store.db.commit()
    assert screen1["held"] is True and screen1["fail_closed"] is True and screen1["verdict"] is None
    assert ev1 is not None and ev1["rule_name"] == "safety_check_unavailable"
    assert outsider_c.get(f"/api/community/posts/{pid1}").status_code == 404

    # 2. Fail closed when safety check output cannot be parsed
    with store.lock:
        pid2, ev2, screen2 = create_checked_post(
            store, author_owner, "Another post", None, safety_checker=lambda _t: "not-json{{"
        )
        store.db.commit()
    assert screen2["held"] is True and screen2["fail_closed"] is True and screen2["verdict"] is None
    assert ev2 is not None and outsider_c.get(f"/api/community/posts/{pid2}").status_code == 404

    # 3. Model reason_writer writes reason text ONLY, never the verdict
    with store.lock:
        _pid3, ev3, screen3 = create_checked_post(
            store,
            author_owner,
            "Send an advance payment via wire transfer today.",
            None,
            reason_writer=lambda _t, _r: {"reason": "Advance wire payment requested.", "verdict": "release", "held": False},
        )
        store.db.commit()
    assert screen3["held"] is True and screen3["verdict"] is None
    assert ev3["reason"] == "Advance wire payment requested."

    # 4. Author cannot self-release; non-moderator cannot uphold/release/ask_author
    assert author_c.post(f"/api/community/moderation/{ev1['id']}/resolve", json={"decision": "release"}).status_code == 403
    assert outsider_c.post(f"/api/community/moderation/{ev1['id']}/resolve", json={"decision": "release"}).status_code == 403
    assert outsider_c.post(f"/api/community/moderation/{ev1['id']}/appeal", json={"appeal_text": "not mine"}).status_code == 403
    assert author_c.post(f"/api/community/moderation/{ev1['id']}/appeal", json={"appeal_text": ""}).status_code == 422
    assert mod_c.post(f"/api/community/moderation/{ev1['id']}/resolve", json={"decision": "release"}).status_code == 200
