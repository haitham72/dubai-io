"""R3.2: lost item in a taxi, traced by the agent (January demo case C6).

Happy path: the synthetic mailbox holds two ride receipts from one evening; the
agent shows time/pickup/drop-off/plate each with source and date, takes one
use-once correction, asks only for the missing roof colour, shows the exact
report preview, and offers ONE approved action (draft + official handoff: no
RTA adapter exists). The task waits for RTA with a user-scheduled check-back
from the consented outbox; a synthetic RTA reply arrives labelled Demo trigger,
is attached as evidence, and reports Found only when RTA's message says so.

Failure paths: approve on the adapter-less report is blocked; RTA's real
address and any non-synthetic recipient are refused in demo mode; a pending
reply never reports Found; closing reports Not recovered as user evidence.
"""
from datetime import datetime, timezone
from uuid import uuid4
import json
import re

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from app import actions, proactive, tasks, taxi_lost
from app.actions import COOKIE, ActionEngine, ActionStore, fingerprint
from app.identity import IdentityConfig, IdentityService, IdentityStore, JWTVerifier, create_identity_router
from app.lab.parse_email import parse_mailbox
from tests.fixtures.contest_shared.identity_fixtures import (
    TEST_AUDIENCE,
    TEST_HS256_SECRET,
    TEST_ISSUER,
    default_claims,
    sign_hs256_jwt,
)

SUB_A = "550e8400-e29b-41d4-a716-446655440471"
FIXED_UTC = datetime(2026, 12, 14, 6, 0, tzinfo=timezone.utc)  # 10:00 Dubai, outside quiet hours

FOUND_TEXT = "Good news: an item matching your phone was found in the back seat of the taxi and is held at the company's lost property desk."
PENDING_TEXT = "Your report details were received for checking. We will message you within 7 working days."
RTA_DEMO_SENDER = "lost-found@rta-demo.invalid"
PAYMENT_RE = re.compile(r"\b(AED|pay|payment|card|charge|invoice)\b", re.I)


class AuthedClient:
    def __init__(self, client, headers):
        self._client = client
        self._headers = dict(headers)

    def _send(self, method, url, **kw):
        headers = dict(self._headers)
        headers.update(kw.pop("headers", {}) or {})
        return getattr(self._client, method)(url, headers=headers, **kw)

    def get(self, url, **kw):
        return self._send("get", url, **kw)

    def post(self, url, **kw):
        return self._send("post", url, **kw)


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(tasks, "clock", lambda: FIXED_UTC)
    monkeypatch.setattr(proactive, "clock", lambda: FIXED_UTC.astimezone(proactive.DUBAI))
    store = ActionStore(tmp_path / "taxi.sqlite3")
    monkeypatch.setattr(actions, "_engine", ActionEngine(store))
    id_store = IdentityStore(tmp_path / "identity_taxi.sqlite3")
    id_svc = IdentityService(id_store, JWTVerifier(issuer=TEST_ISSUER, audience=TEST_AUDIENCE, hs256_secret=TEST_HS256_SECRET),
                             config=IdentityConfig(jwt_issuer=TEST_ISSUER, jwt_audience=TEST_AUDIENCE, jwt_hs256_secret=TEST_HS256_SECRET))
    app = FastAPI()
    app.state.identity_service = id_svc
    app.include_router(create_identity_router())
    app.include_router(actions.router)
    app.include_router(tasks.router)
    app.include_router(taxi_lost.router)
    raw = TestClient(app)
    jwt_tok = sign_hs256_jwt(default_claims(sub=SUB_A))
    login = raw.post("/api/identity/sessions", headers={"Authorization": f"Bearer {jwt_tok}"}, json={"app_id": "quest"})
    assert login.status_code == 200, login.text
    owner, sess = login.json()["user_id"], login.json()["session_token"]
    store.db.execute("INSERT INTO sessions VALUES (?,?)", (fingerprint("taxi-cookie"), owner))
    store.db.commit()
    yield AuthedClient(raw, {"X-App-Session": sess, "Cookie": f"{COOKIE}=taxi-cookie"}), store, owner
    store.db.close()
    id_store.close()


def command(c, task, kind, **kw):
    return c.post(f'/api/tasks/{task["id"]}/commands',
                  json={"kind": kind, "expected_revision": task["revision"], "command_key": uuid4().hex, **kw})


def report_body(description="Black phone"):
    trips = taxi_lost.find_trips()
    ride = trips[1]  # the later ride that evening
    return {"fields": {key: {"value": value} for key, value in {
        "description": description, "when": ride["when"]["value"],
        "from": ride["from"]["value"], "to": ride["to"]["value"],
        "plate": ride["plate"]["value"], "roof": "Yellow"}.items()}}


def test_demo_mailbox_finds_two_rides_with_source_and_date(client):
    c, *_ = client
    response = c.get("/api/taxi/trips")
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["mailbox"] == "synthetic demo mailbox" and data["demo_fixture"] is True
    trips = data["trips"]
    assert len(trips) == 2
    assert {trip["when"]["date"][:10] for trip in trips} == {"2026-12-10"}  # one evening
    assert trips[0]["trip_id"] != trips[1]["trip_id"]
    for trip in trips:
        for key in ("when", "from", "to", "plate"):
            field = trip[key]
            assert field["value"] and field["source"] and field["date"], key
            assert field["provenance"] == "merchant_submitted", key
            assert field["demo_fixture"] is True, key


def test_use_once_correction_updates_fields_and_asks_only_roof(client):
    c, *_ = client
    trips = c.get("/api/taxi/trips").json()["trips"]
    state, selected = {"selected_id": trips[0]["trip_id"], "corrections_used": 0}, trips[0]
    assert taxi_lost.missing_fields(selected) == ["roof"]  # receipts never carry it
    state, corrected = taxi_lost.apply_correction(state, trips, trips[1]["trip_id"])
    assert corrected["plate"]["value"] != selected["plate"]["value"]
    assert corrected["plate"]["value"] == trips[1]["plate"]["value"]
    assert state["corrections_used"] == 1
    with pytest.raises(taxi_lost.CorrectionSpentError):
        taxi_lost.apply_correction(state, trips, trips[0]["trip_id"])  # single use spent
    preview = c.post("/api/taxi/report-preview", json={
        "trip_id": corrected["trip_id"], "description": "Black phone"}).json()
    assert preview["missing"] == ["roof"]
    assert "Black phone" in preview["body"] and corrected["plate"]["value"] in preview["body"]
    assert corrected["from"]["value"] in preview["body"] and corrected["to"]["value"] in preview["body"]
    assert PAYMENT_RE.search(preview["body"]) is None  # Dubai-io never pays
    answered = c.post("/api/taxi/report-preview", json={
        "trip_id": corrected["trip_id"], "description": "Black phone", "roof": "Yellow"}).json()
    assert answered["missing"] == [] and "Taxi roof colour: Yellow" in answered["body"]


def test_preview_hash_binds_one_handoff_without_filing(client):
    c, *_ = client
    trips = c.get("/api/taxi/trips").json()["trips"]
    preview = c.post("/api/taxi/report-preview", json={
        "trip_id": trips[1]["trip_id"], "description": "Black phone", "roof": "Yellow"}).json()
    handoff = c.post("/api/taxi/handoff", json={
        "subject": preview["subject"], "body": preview["body"],
        "preview_hash": preview["preview_hash"], "channel": "official_channel"})
    assert handoff.status_code == 200, handoff.text
    data = handoff.json()
    assert data["sent"] is False and data["status"] == "draft"
    assert data["body_ready_to_paste"] == preview["body"]
    assert data["recipient_to_fill_by_user"] is True
    assert any("UNVERIFIED" in channel for channel in data["channels"])
    dumped = json.dumps(data)
    assert "Reported to RTA" not in dumped and "\u2713" not in dumped  # never a filed checkmark
    assert PAYMENT_RE.search(dumped) is None
    tampered = c.post("/api/taxi/handoff", json={
        "subject": preview["subject"], "body": preview["body"] + " (edited)",
        "preview_hash": preview["preview_hash"], "channel": "official_channel"})
    assert tampered.status_code == 409  # exact preview only
    real_rta = c.post("/api/taxi/handoff", json={
        "subject": preview["subject"], "body": preview["body"],
        "preview_hash": preview["preview_hash"], "channel": "owner_mail", "recipient": "ask@rta.ae"})
    assert real_rta.status_code == 403  # rehearsal can never mail RTA's real address


def test_waiting_thread_checkback_then_found_reply(client):
    c, store, owner = client
    tracked = c.post("/api/tasks/from-report", json=report_body()).json()
    task = tracked["task"]
    assert task["status"] == "WAITING_USER"  # Waiting for RTA
    detail = c.get(f'/api/tasks/{task["id"]}').json()
    assert detail["linked_item"]["status"] == "BLOCKED"  # no RTA adapter (rule 4)
    assert detail["linked_item"]["capability_id"] == "recovery.rta"
    check_at = "2026-12-16T10:00:00+04:00"  # user-chosen schedule
    task = command(c, task, "check_back", at=check_at).json()["task"]
    assert task["check_back_at"] == "2026-12-16T06:00:00+00:00"
    outbox = store.db.execute("SELECT dedupe_key, trigger_source FROM outbox WHERE owner=?", (owner,)).fetchall()
    assert [(key, source) for key, source in outbox if key.startswith("checkback:")] == \
        [(f"checkback:{task['id']}:{task['check_back_at']}", "user_reminder")]  # rule 8: dedupe key
    assert store.db.execute("SELECT 1 FROM consent WHERE owner=?", (owner,)).fetchone()  # consented
    reply = command(c, task, "rta_reply", reply_sender=RTA_DEMO_SENDER,
                    reply_text=FOUND_TEXT, demo=True).json()
    assert reply["notified"] is True
    task = reply["task"]
    assert task["status"] == "WAITING_USER" and task["recovery"] == "found"
    assert task["rta_reply"]["label"] == "Demo trigger"
    assert task["rta_reply"]["trigger_source"] == "demo"
    assert task["rta_reply"]["provenance"] == "demo_fixture"
    assert "found in the back seat" in task["next_step"]  # quotes RTA's instructions
    events = c.get(f'/api/tasks/{task["id"]}').json()["events"]
    assert events[-1]["kind"] == "rta_reply" and events[-1]["label"] == "Demo trigger"
    delivered = proactive.deliver_due(store, owner)  # stored as a normal chat message
    demo_msgs = [m for m in delivered if m["kind"] == "rta_reply"]
    assert len(demo_msgs) == 1 and demo_msgs[0]["trigger_source"] == "demo"
    assert demo_msgs[0]["text"].startswith("Demo trigger")


def test_approve_blocked_and_recipients_refused(client):
    c, *_ = client
    prepared = c.post("/api/actions/prepare", json={
        "capability_id": "recovery.rta", "preparation_key": uuid4().hex,
        "fields": report_body()["fields"]}).json()
    assert prepared["status"] == "BLOCKED" and prepared["execution_available"] is False
    approved = c.post(f'/api/actions/{prepared["id"]}/approve',
                      headers={"Idempotency-Key": uuid4().hex},
                      json={"snapshot_hash": prepared["snapshot_hash"], "revision": prepared["revision"]})
    assert approved.status_code == 409  # blocked-send: nothing dispatches without an adapter
    with pytest.raises(taxi_lost.RecipientRefusedError):
        taxi_lost.guard_recipient("ask@rta.ae", demo=True)
    with pytest.raises(taxi_lost.RecipientRefusedError):
        taxi_lost.guard_recipient("someone@gmail.com", demo=True)  # outside the synthetic allowlist
    assert taxi_lost.guard_recipient("synthetic.owner@demo.invalid", demo=True)
    with pytest.raises(taxi_lost.RecipientRefusedError):
        taxi_lost.send_from_owner_mail(recipient="ask@rta.ae", subject="x", body="y", demo=True)
    with pytest.raises(taxi_lost.NoAdapterError):  # even the test mailbox: draft only, never a fake Send
        taxi_lost.send_from_owner_mail(recipient="synthetic.owner@demo.invalid",
                                       subject="x", body="y", demo=True)


def test_found_gating_pending_reply_and_non_demo_refused(client):
    c, *_ = client
    assert taxi_lost.reply_says_found(FOUND_TEXT) is True
    assert taxi_lost.reply_says_found(PENDING_TEXT) is False
    assert taxi_lost.reply_says_found("We have not found your item yet.") is False  # negation fails closed
    assert taxi_lost.is_rta_sender("lost-found@rta-demo.invalid") is True
    assert taxi_lost.is_rta_sender("stranger@example.invalid") is False
    task = c.post("/api/tasks/from-report", json=report_body()).json()["task"]
    task = command(c, task, "rta_reply", reply_sender=RTA_DEMO_SENDER,
                   reply_text=PENDING_TEXT, demo=True).json()["task"]
    assert task["status"] == "WAITING_USER" and task["recovery"] == "waiting"  # pending never reports Found
    assert "Keep this task open" in task["next_step"]
    impostor = command(c, task, "rta_reply", reply_sender="stranger@example.invalid",
                       reply_text=FOUND_TEXT, demo=True).json()["task"]
    assert impostor["recovery"] == "waiting"  # Found only from RTA's own message
    refused = command(c, task, "rta_reply", reply_sender=RTA_DEMO_SENDER, reply_text=FOUND_TEXT)
    assert refused.status_code == 422  # demo=False: no real RTA mailbox connector exists
    manual = c.post("/api/tasks", json={"outcome": "Unrelated note", "creation_key": uuid4().hex}).json()["task"]
    assert command(c, manual, "rta_reply", reply_sender=RTA_DEMO_SENDER,
                   reply_text=FOUND_TEXT, demo=True).status_code == 409


def test_close_reports_not_recovered_without_provider_evidence(client):
    c, *_ = client
    task = c.post("/api/tasks/from-report", json=report_body()).json()["task"]
    done = command(c, task, "complete", result="Not recovered: closed after 7 working days").json()["task"]
    assert done["status"] == "COMPLETED"
    assert done["result"]["provenance"] == "user_supplied"  # the user's report, never provider evidence
    assert done.get("recovery") in (None, "waiting")  # closing never reports Found
    mailbox = parse_mailbox(taxi_lost.FIXTURE_MAILBOX)
    assert len(mailbox) == 4  # two receipts plus two rehearsal replies, all synthetic
    assert {m.meta["from_addr"] for m in mailbox} <= {
        "receipts@harbor-cabs-demo.invalid", "lost-found@rta-demo.invalid"}
