"""Stretch 4(b): Thread Catch-Up (Job 4) + Messenger 18+ backend gate."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient
import pytest
from starlette.websockets import WebSocketDisconnect

from app.identity import IdentityConfig, IdentityService, IdentityStore, JWTVerifier
from app.messenger.business import catch_up
from app.messenger.server import app
from app.messenger.store import ChatError, ChatStore
from tests.fixtures.contest_shared.identity_fixtures import (
    TEST_AUDIENCE,
    TEST_HS256_SECRET,
    TEST_ISSUER,
    default_claims,
    sign_hs256_jwt,
)

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "majlis" / "thread_24_msgs.json"
ORIGIN = "http://testserver"


def _client(tmp_path: Path) -> tuple[TestClient, ChatStore]:
    verifier = JWTVerifier(issuer=TEST_ISSUER, audience=TEST_AUDIENCE, hs256_secret=TEST_HS256_SECRET)
    ident = IdentityStore(tmp_path / "identity.sqlite3")
    service = IdentityService(
        ident,
        verifier,
        config=IdentityConfig(jwt_issuer=TEST_ISSUER, jwt_audience=TEST_AUDIENCE, jwt_hs256_secret=TEST_HS256_SECRET),
    )
    chat = ChatStore(tmp_path / "chat.sqlite3")
    app.state.identity_service = service
    app.state.chat_store = chat
    return TestClient(app), chat


def _session(client: TestClient, sub: str, age_band: str | None = "adult_18_plus") -> tuple[str, str]:
    token = sign_hs256_jwt(default_claims(sub=sub))
    opened = client.post(
        "/api/identity/sessions",
        headers={"Authorization": f"Bearer {token}"},
        json={"app_id": "messenger"},
    )
    assert opened.status_code == 200, opened.text
    body = opened.json()
    if age_band is not None:
        aged = client.post(
            "/api/identity/age-band",
            headers={"X-App-Session": body["session_token"]},
            json={"age_band": age_band},
        )
        assert aged.status_code == 200, aged.text
    return body["session_token"], body["user_id"]


def test_thread_catchup_over_20_messages_happy_path(tmp_path: Path):
    client, chat = _client(tmp_path)
    fx = json.loads(FIXTURE.read_text(encoding="utf-8"))
    tok_l, uid_l = _session(client, "catchup-layla")
    _, uid_o = _session(client, "catchup-omar")
    _, uid_n = _session(client, "catchup-nadia")
    by_name = {"Layla": uid_l, "Omar": uid_o, "Nadia": uid_n}

    conv_id = chat.create_conversation(uid_l, [uid_o, uid_n], kind="group", title=fx["title"])
    sent_ids: set[str] = set()
    for item in fx["messages"]:
        msg = chat.send(conv_id, by_name[item["sender"]], item["client_msg_id"], item["text"])
        sent_ids.add(msg["id"])

    r = client.post(
        f"/api/messenger/conversations/{conv_id}/catch-up",
        headers={"X-App-Session": tok_l},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["eligible"] is True
    assert body["message_count"] == 24
    assert 3 <= len(body["lines"]) <= 5
    assert body["decision_written"] is False
    for line in body["lines"]:
        assert line["has_evidence"] is True
        assert line["message_id"] in sent_ids
        assert line["text"]
    chat.close()


def test_thread_catchup_failure_paths_and_minor_gate(tmp_path: Path):
    client, chat = _client(tmp_path)
    tok_a, uid_a = _session(client, "catchup-a")
    _, uid_b = _session(client, "catchup-b")
    tok_outsider, _ = _session(client, "catchup-outsider")

    # 1. Empty / all-deleted thread -> "No evidence"
    empty_conv = chat.create_conversation(uid_a, [uid_b], kind="direct", title="Empty")
    m1 = chat.send(empty_conv, uid_a, "del-1", "Temp note")
    chat.delete(empty_conv, uid_a, m1["id"])
    res_empty = catch_up(chat, uid_a, empty_conv, force=True)
    assert res_empty["eligible"] is False
    assert res_empty["lines"][0]["text"] == "No evidence"
    assert res_empty["lines"][0]["has_evidence"] is False
    assert res_empty["decision_written"] is False

    # 2. Short (<20 messages) thread does not invent summary lines
    short_conv = chat.create_conversation(uid_a, [uid_b], kind="direct", title="Short")
    chat.send(short_conv, uid_a, "s-1", "Hi")
    res_short = client.post(
        f"/api/messenger/conversations/{short_conv}/catch-up",
        headers={"X-App-Session": tok_a},
    )
    assert res_short.status_code == 200
    assert res_short.json()["eligible"] is False
    assert res_short.json()["lines"] == []

    # 3. Non-member cannot read catch-up (404)
    assert (
        client.post(
            f"/api/messenger/conversations/{short_conv}/catch-up",
            headers={"X-App-Session": tok_outsider},
        ).status_code
        == 404
    )
    with pytest.raises(ChatError) as exc:
        catch_up(chat, "usr_outsider", short_conv)
    assert exc.value.status == 404

    # 4. 18+ backend gate: minor-protected and unverified age bands are blocked (403) on HTTP & WS
    for band in ("under_13", "teen_13_17", None):
        tok_minor, _ = _session(client, f"minor-{band or 'unset'}", age_band=band)
        assert (
            client.get("/api/messenger/conversations", headers={"X-App-Session": tok_minor}).status_code
            == 403
        )
        assert (
            client.post(
                f"/api/messenger/conversations/{short_conv}/catch-up",
                headers={"X-App-Session": tok_minor},
            ).status_code
            == 403
        )
        ws_ticket = client.post(
            "/api/identity/ws-ticket",
            headers={"X-App-Session": tok_minor, "Origin": ORIGIN},
            json={"app_id": "messenger"},
        ).json()["ticket"]
        with pytest.raises((WebSocketDisconnect, Exception)):
            with client.websocket_connect(
                f"/api/messenger/ws?ticket={ws_ticket}",
                headers={"Origin": ORIGIN},
            ) as ws:
                ws.receive_json()

    chat.close()
