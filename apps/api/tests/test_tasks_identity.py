"""R3.1(a): one verified identity for the personal task/action path.

Owner A creates, approves and reopens after a restart; owner B, a signed-out
session and a deleted account cannot view or execute A's tasks or actions.
Spoofed owners fail closed; stale snapshots and reused keys conflict without
duplicating tasks or dispatches.
"""
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from app import actions, tasks  # noqa: F401  (router import side effects)
from app.actions import ActionEngine, ActionStore
from app.identity import IdentityConfig, IdentityService, IdentityStore, JWTVerifier, create_identity_router
from tests.fixtures.contest_shared.identity_fixtures import (
    TEST_AUDIENCE,
    TEST_HS256_SECRET,
    TEST_ISSUER,
    default_claims,
    sign_hs256_jwt,
)

SUB_A = "550e8400-e29b-41d4-a716-446655440461"
SUB_B = "550e8400-e29b-41d4-a716-446655440462"


def login_quest(client, sub):
    jwt_tok = sign_hs256_jwt(default_claims(sub=sub))
    response = client.post("/api/identity/sessions", headers={"Authorization": f"Bearer {jwt_tok}"},
                           json={"app_id": "quest"})
    assert response.status_code == 200, response.text
    data = response.json()
    return SimpleNamespace(uid=data["user_id"], sid=data["session_id"], sess=data["session_token"], jwt=jwt_tok,
                            headers={"X-App-Session": data["session_token"]})


@pytest.fixture
def harness(tmp_path, monkeypatch):
    action_path = tmp_path / "identity_tasks.sqlite3"
    identity_path = tmp_path / "identity_r31.sqlite3"
    store = ActionStore(action_path)
    monkeypatch.setattr(actions, "_engine", ActionEngine(store))
    id_store = IdentityStore(identity_path)
    id_svc = IdentityService(id_store, JWTVerifier(issuer=TEST_ISSUER, audience=TEST_AUDIENCE, hs256_secret=TEST_HS256_SECRET),
                             config=IdentityConfig(jwt_issuer=TEST_ISSUER, jwt_audience=TEST_AUDIENCE, jwt_hs256_secret=TEST_HS256_SECRET))
    app = FastAPI()
    app.state.identity_service = id_svc
    app.include_router(create_identity_router())
    app.include_router(actions.router)
    app.include_router(tasks.router)
    raw = TestClient(app)
    env = SimpleNamespace(app=app, client=raw, store=store, id_store=id_store, id_svc=id_svc,
                           action_path=action_path, identity_path=identity_path,
                           A=login_quest(raw, SUB_A), B=login_quest(raw, SUB_B))
    yield env
    store.db.close()
    id_store.close()


def restart(env, monkeypatch):
    """Simulate a host restart: fresh store handles on the same files."""
    env.store.db.close()
    env.id_store.close()
    store = ActionStore(env.action_path)
    id_store = IdentityStore(env.identity_path)
    id_svc = IdentityService(id_store, JWTVerifier(issuer=TEST_ISSUER, audience=TEST_AUDIENCE, hs256_secret=TEST_HS256_SECRET),
                             config=IdentityConfig(jwt_issuer=TEST_ISSUER, jwt_audience=TEST_AUDIENCE, jwt_hs256_secret=TEST_HS256_SECRET))
    monkeypatch.setattr(actions, "_engine", ActionEngine(store))
    monkeypatch.setattr(env.app.state, "identity_service", id_svc)
    env.store, env.id_store, env.id_svc = store, id_store, id_svc


def order_body(**fields):
    return {"capability_id": "order.request", "fields": {"area": {"value": "JLT"}, **fields},
            "order": {"provider_id": "marinaexpress", "items": [{"name": "Shirt wash + press", "qty": 1}]}}


def create_task(client, headers, **kw):
    response = client.post("/api/tasks", json={"outcome": "Follow up on my report", "creation_key": uuid4().hex, **kw},
                           headers=headers)
    assert response.status_code == 200, response.text
    return response.json()["task"]


def run_command(client, headers, task, kind, **kw):
    return client.post(f'/api/tasks/{task["id"]}/commands',
                       json={"kind": kind, "expected_revision": task["revision"], "command_key": uuid4().hex, **kw},
                       headers=headers)


def test_verified_owner_creates_approves_and_reopens_after_restart(harness, monkeypatch):
    c, A = harness.client, harness.A
    action = c.post("/api/actions/prepare", json=order_body(), headers=A.headers).json()
    assert action["status"] == "AWAITING_APPROVAL"
    approved = c.post(f'/api/actions/{action["id"]}/approve',
                      json={"snapshot_hash": action["snapshot_hash"], "revision": action["revision"]},
                      headers={"Idempotency-Key": "approve-once", **A.headers}).json()
    assert approved["status"] == "SUBMITTED" and approved["evidence"]["reference"].startswith("DIO-")
    task = c.post("/api/tasks/from-action", json={"action_id": action["id"]}, headers=A.headers).json()["task"]
    done = run_command(c, A.headers, task, "complete", result="I collected it myself").json()["task"]
    assert done["status"] == "COMPLETED"
    # The Bearer JWT fallback serves the same verified owner on the task path.
    assert c.get("/api/tasks", headers={"Authorization": f"Bearer {A.jwt}"}).json()["tasks"][0]["id"] == task["id"]

    restart(harness, monkeypatch)

    detail = c.get(f'/api/tasks/{task["id"]}', headers=A.headers)
    assert detail.status_code == 200, detail.text
    assert detail.json()["task"] == done
    reopened = run_command(c, A.headers, done, "reopen").json()["task"]
    assert reopened["status"] == "WAITING_USER" and reopened["result"] is None
    assert reopened["revision"] == done["revision"] + 1
    events = c.get(f'/api/tasks/{task["id"]}', headers=A.headers).json()["events"]
    assert [e["kind"] for e in events] == ["created", "completed", "reopened"]
    assert len(c.get("/api/tasks", headers=A.headers).json()["tasks"]) == 1
    assert harness.store.db.execute("SELECT COUNT(*) FROM approvals").fetchone()[0] == 1


def test_second_account_cannot_view_or_execute(harness):
    c, A, B = harness.client, harness.A, harness.B
    action = c.post("/api/actions/prepare", json=order_body(), headers=A.headers).json()
    task = c.post("/api/tasks/from-action", json={"action_id": action["id"]}, headers=A.headers).json()["task"]
    assert c.get("/api/tasks", headers=B.headers).json()["tasks"] == []
    assert c.get(f'/api/tasks/{task["id"]}', headers=B.headers).status_code == 404
    assert run_command(c, B.headers, task, "cancel").status_code == 404
    assert c.get(f'/api/actions/{action["id"]}', headers=B.headers).status_code == 404
    assert c.post(f'/api/actions/{action["id"]}/approve',
                  json={"snapshot_hash": action["snapshot_hash"], "revision": action["revision"]},
                  headers={"Idempotency-Key": "b-approve", **B.headers}).status_code == 404
    assert c.post("/api/tasks/from-action", json={"action_id": action["id"]}, headers=B.headers).status_code == 404
    today = c.get("/api/tasks/today", headers=B.headers).json()
    assert today["needs_you"]["tasks"] == [] and today["counts"]["on_list"] == 0
    # A's items are untouched by B's attempts.
    assert c.get(f'/api/tasks/{task["id"]}', headers=A.headers).json()["task"]["status"] == "WAITING_USER"
    assert c.get(f'/api/actions/{action["id"]}', headers=A.headers).json()["status"] == "AWAITING_APPROVAL"


def test_signed_out_session_cannot_view_or_execute(harness):
    c, A, B = harness.client, harness.A, harness.B
    task = create_task(c, A.headers)
    revoked = c.delete(f"/api/identity/sessions/{A.sid}", headers=A.headers)
    assert revoked.status_code == 200, revoked.text
    assert c.get(f'/api/tasks/{task["id"]}', headers=A.headers).status_code == 401
    assert run_command(c, A.headers, task, "cancel").status_code == 401
    assert c.post("/api/actions/prepare", json=order_body(), headers=A.headers).status_code == 401
    assert c.get("/api/tasks", headers=A.headers).status_code == 401
    # The other account is unaffected by A's sign-out.
    assert create_task(c, B.headers)["status"] == "WAITING_USER"


def test_deleted_account_cannot_view_or_execute(harness):
    c, A = harness.client, harness.A
    task = create_task(c, A.headers)
    harness.id_svc.store.delete_account_access(A.uid, deleted_at=datetime.now(timezone.utc).isoformat())
    assert c.get(f'/api/tasks/{task["id"]}', headers=A.headers).status_code == 401
    assert run_command(c, A.headers, task, "cancel").status_code == 401
    assert c.post("/api/actions/prepare", json=order_body(), headers=A.headers).status_code == 401
    assert c.get("/api/tasks", headers={"Authorization": f"Bearer {A.jwt}"}).status_code == 403
    relogin = c.post("/api/identity/sessions", headers={"Authorization": f"Bearer {A.jwt}"}, json={"app_id": "quest"})
    assert relogin.status_code == 403


def test_spoofed_owner_overrides_are_rejected(harness):
    c, A, B = harness.client, harness.A, harness.B
    create_task(c, A.headers)
    spoofed = c.get("/api/tasks", headers={"X-User-Id": B.uid, **A.headers})
    assert spoofed.status_code == 400
    assert c.get(f"/api/tasks?owner={B.uid}", headers=A.headers).status_code == 403
    assert c.get(f"/api/tasks?user_id={B.uid}", headers=A.headers).status_code == 403
    assert c.post("/api/tasks", json={"outcome": "Forged", "creation_key": "forged-create", "owner": B.uid},
                  headers=A.headers).status_code == 422
    assert c.post("/api/actions/prepare", json={**order_body(), "owner": B.uid}, headers=A.headers).status_code == 422
    # A matching query owner is accepted (only mismatches are rejected).
    assert c.get(f"/api/tasks?owner={A.uid}", headers=A.headers).status_code == 200


def test_stale_snapshot_and_reused_keys_conflict_without_duplicates(harness):
    c, A = harness.client, harness.A
    first = c.post("/api/actions/prepare", json={**order_body(), "preparation_key": "prep-once"}, headers=A.headers).json()
    changed = c.post("/api/actions/prepare",
                     json={"capability_id": "order.request", "draft_id": first["id"], "preparation_key": "prep-twice",
                           "fields": {"area": {"value": "Deira"}},
                           "order": {"provider_id": "marinaexpress", "items": [{"name": "Shirt wash + press", "qty": 2}]}},
                     headers=A.headers).json()
    assert changed["revision"] == 2
    stale = c.post(f'/api/actions/{first["id"]}/approve',
                   json={"snapshot_hash": first["snapshot_hash"], "revision": first["revision"]},
                   headers={"Idempotency-Key": uuid4().hex, **A.headers})
    assert stale.status_code == 409
    assert harness.store.db.execute("SELECT COUNT(*) FROM approvals").fetchone()[0] == 0
    # The same preparation key with changed details conflicts instead of forking.
    assert c.post("/api/actions/prepare", json={**order_body(area={"value": "Deira"}), "preparation_key": "prep-once"},
                  headers=A.headers).status_code == 409
    sent = c.post(f'/api/actions/{first["id"]}/approve',
                  json={"snapshot_hash": changed["snapshot_hash"], "revision": changed["revision"]},
                  headers={"Idempotency-Key": "approve-fresh", **A.headers}).json()
    assert sent["status"] == "SUBMITTED"
    task = create_task(c, A.headers, creation_key="conflict-task")
    assert c.post("/api/tasks", json={"outcome": "Different", "creation_key": "conflict-task"},
                  headers=A.headers).status_code == 409
    edit = {"kind": "edit", "expected_revision": task["revision"], "command_key": "edit-once",
            "changes": {"details": "First"}}
    assert c.post(f'/api/tasks/{task["id"]}/commands', json=edit, headers=A.headers).json()["replayed"] is False
    assert c.post(f'/api/tasks/{task["id"]}/commands', json=edit, headers=A.headers).json()["replayed"] is True
    edit["changes"] = {"details": "Changed"}
    assert c.post(f'/api/tasks/{task["id"]}/commands', json=edit, headers=A.headers).status_code == 409
    assert harness.store.db.execute("SELECT COUNT(*) FROM approvals").fetchone()[0] == 1
    assert len(c.get("/api/tasks", headers=A.headers).json()["tasks"]) == 1


def test_duplicate_taps_yield_single_task_and_single_dispatch(harness):
    c, A = harness.client, harness.A
    bodies = [c.post("/api/tasks", json={"outcome": "One report", "creation_key": "tap-once"}, headers=A.headers).json()
              for _ in range(3)]
    assert {b["task"]["id"] for b in bodies} == {bodies[0]["task"]["id"]}
    assert [b["replayed"] for b in bodies] == [False, True, True]
    task = bodies[0]["task"]
    assert len(c.get("/api/tasks", headers=A.headers).json()["tasks"]) == 1
    assert len(c.get(f'/api/tasks/{task["id"]}', headers=A.headers).json()["events"]) == 1
    pause = {"kind": "pause", "expected_revision": task["revision"], "command_key": "pause-once"}
    assert c.post(f'/api/tasks/{task["id"]}/commands', json=pause, headers=A.headers).json()["replayed"] is False
    replayed = c.post(f'/api/tasks/{task["id"]}/commands', json=pause, headers=A.headers).json()
    assert replayed["replayed"] is True and replayed["task"]["revision"] == task["revision"] + 1
    action = c.post("/api/actions/prepare", json=order_body(), headers=A.headers).json()
    approval_body = {"snapshot_hash": action["snapshot_hash"], "revision": action["revision"]}
    first = c.post(f'/api/actions/{action["id"]}/approve', json=approval_body,
                   headers={"Idempotency-Key": "tap-approve", **A.headers}).json()
    second = c.post(f'/api/actions/{action["id"]}/approve', json=approval_body,
                    headers={"Idempotency-Key": "tap-approve", **A.headers}).json()
    assert first == second and first["status"] == "SUBMITTED"
    assert harness.store.db.execute("SELECT COUNT(*) FROM approvals").fetchone()[0] == 1
