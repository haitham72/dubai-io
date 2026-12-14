"""R3.1(c) tests: demo mode runs the real pipelines on an isolated synthetic owner.

Happy path: POST /api/demo/session mints a fixed-owner quest session and seeds
synthetic memory; GET /api/today then runs the real provider pipeline and flags
demo=True; the label survives refetch/reopen (cache).
Failure path: real owners never get demo=True; demo sessions can never address
real owners; demo spoof inputs are ignored or rejected; no JWT login can take
over the demo owner id.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from app import chat_memory, demo_mode, today_feed
from app.demo_mode import DEMO_DISPLAY_NAME, DEMO_OWNER_ID, DEMO_SEED_FACTS, is_demo_owner
from app.identity import IdentityConfig, IdentityService, IdentityStore, JWTVerifier, create_identity_router
from app.memory_bridge.fake_client import FakeTemporalMemoryClient
from tests.fixtures.contest_shared.identity_fixtures import (
    TEST_AUDIENCE,
    TEST_HS256_SECRET,
    TEST_ISSUER,
    default_claims,
    sign_hs256_jwt,
)


def _build_harness(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str = "identity_demo.sqlite3"):
    monkeypatch.setenv("MEMORY_BRIDGE_BACKEND", "fake")
    today_feed.clear_today_cache()
    chat_memory.set_chat_runner(None)
    today_feed.set_provider_registry(None)

    id_store = IdentityStore(tmp_path / name)
    verifier = JWTVerifier(
        issuer=TEST_ISSUER,
        audience=TEST_AUDIENCE,
        hs256_secret=TEST_HS256_SECRET,
    )
    id_svc = IdentityService(
        id_store,
        verifier,
        config=IdentityConfig(
            jwt_issuer=TEST_ISSUER,
            jwt_audience=TEST_AUDIENCE,
            jwt_hs256_secret=TEST_HS256_SECRET,
        ),
    )
    tm_client = FakeTemporalMemoryClient()

    app = FastAPI()
    app.state.identity_service = id_svc
    app.state.bridge_client = tm_client
    app.include_router(create_identity_router())
    app.include_router(chat_memory.router)
    app.include_router(demo_mode.router)
    app.include_router(today_feed.router)

    client = TestClient(app)
    return app, id_svc, tm_client, client


def _login_quest(client: TestClient, sub: str) -> tuple[str, str]:
    jwt_tok = sign_hs256_jwt(default_claims(sub=sub))
    sess = client.post(
        "/api/identity/sessions",
        headers={"Authorization": f"Bearer {jwt_tok}"},
        json={"app_id": "quest"},
    )
    assert sess.status_code == 200, sess.text
    data = sess.json()
    return data["user_id"], data["session_token"]


def _demo_session(client: TestClient) -> dict[str, Any]:
    resp = client.post("/api/demo/session")
    assert resp.status_code == 200, resp.text
    return resp.json()


def _mock_providers(provider_queries: list[tuple[str, str]]) -> today_feed.ProviderRegistry:
    def _shopping(query: str) -> list[dict[str, Any]]:
        provider_queries.append(("shopping", query))
        return [
            {
                "title": "Pour-Over Dripper Set",
                "subtitle": "AED 149 · 4.7★",
                "image_url": "https://m.media-amazon.com/images/dripper.jpg",
                "source": "Amazon.ae",
                "url": "https://www.amazon.ae/dp/B00DRIPPER",
            },
        ]

    async def _place(query: str) -> list[dict[str, Any]]:
        provider_queries.append(("place", query))
        return [
            {
                "title": "Demo Roastery",
                "subtitle": "JLT · 4.5★",
                "image_url": None,
                "source": "Google Places",
                "url": "https://maps.google.com/?cid=999",
            }
        ]

    def _web(query: str) -> list[dict[str, Any]]:
        provider_queries.append(("web", query))
        return []

    def _youtube(query: str) -> list[dict[str, Any]]:
        provider_queries.append(("youtube", query))
        return []

    return today_feed.ProviderRegistry(shopping=_shopping, place=_place, web=_web, youtube=_youtube)


# ---------------------------------------------------------------- happy path


def test_demo_session_mints_fixed_synthetic_owner_and_seeds_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _app, _id_svc, tm_client, client = _build_harness(tmp_path, monkeypatch)

    first = _demo_session(client)
    assert first["demo"] is True
    assert first["user_id"] == DEMO_OWNER_ID
    assert first["display_name"] == DEMO_DISPLAY_NAME
    assert first["app_id"] == "quest"
    assert first["session_token"]
    assert first["session_id"]
    assert first["expires_at"]
    assert "quest:chat" in first["capabilities"]
    assert first["seeded"] == len(DEMO_SEED_FACTS)
    assert first["skipped"] == 0
    assert is_demo_owner(first["user_id"]) is True
    assert is_demo_owner("someone-else") is False
    assert is_demo_owner(None) is False

    # Second call resolves the SAME owner and does not duplicate seed facts.
    second = _demo_session(client)
    assert second["user_id"] == DEMO_OWNER_ID
    assert second["seeded"] == 0
    assert second["skipped"] == len(DEMO_SEED_FACTS)

    stored = tm_client.search_facts(DEMO_OWNER_ID, "", limit=500)
    seed_ids = [row["id"] for row in stored if str(row.get("id", "")).startswith("demo_fact_")]
    assert sorted(seed_ids) == sorted(s["fact_id"] for s in DEMO_SEED_FACTS)
    assert all(row.get("provenance") == "demo_fixture" for row in stored if row["id"] in seed_ids)


def test_demo_today_runs_real_pipeline_and_labels_demo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, _id_svc, _tm_client, client = _build_harness(tmp_path, monkeypatch)
    provider_queries: list[tuple[str, str]] = []
    app.state.today_providers = _mock_providers(provider_queries)

    demo = _demo_session(client)
    resp = client.get("/api/today", headers={"X-App-Session": demo["session_token"]})
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["owner_id"] == DEMO_OWNER_ID
    assert data["demo"] is True
    assert data["provenance"] == "provider_confirmed"
    assert data["cached"] is False

    # Real computation ran: providers were queried from synthetic confirmed interests.
    assert provider_queries, "expected the real provider pipeline to run for the demo owner"
    labels = [i["label"] for i in data["interests"]]
    assert any("Specialty Coffee" in label for label in labels)
    assert data["cards"], "expected live cards from the real pipeline, not an empty feed"
    assert all(card.get("provenance") and card.get("as_of") for card in data["cards"])

    # Label survives refetch/reopen through the per-owner cache.
    again = client.get("/api/today", headers={"X-App-Session": demo["session_token"]})
    assert again.status_code == 200
    cached = again.json()
    assert cached["cached"] is True
    assert cached["demo"] is True
    assert cached["owner_id"] == DEMO_OWNER_ID
    assert cached["cards"] == data["cards"]


def test_demo_chat_turn_is_labelled_demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    app, _id_svc, _tm_client, client = _build_harness(tmp_path, monkeypatch)
    app.state.chat_runner = lambda _prompt: {
        "text": json.dumps({"reply": "Demo owner reply.", "cited_fact_ids": []}),
        "runner": "claude-cli",
        "model": "claude-haiku-4-5-20251001",
    }

    demo = _demo_session(client)
    resp = client.post(
        "/api/chat/turn",
        headers={"X-App-Session": demo["session_token"]},
        json={"text": "What do I like?"},
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["demo"] is True


# -------------------------------------------------------------- failure path


def test_real_owner_feed_never_demo_and_demo_never_sees_real_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, _id_svc, tm_client, client = _build_harness(tmp_path, monkeypatch)
    provider_queries: list[tuple[str, str]] = []
    app.state.today_providers = _mock_providers(provider_queries)

    real_sub = "550e8400-e29b-41d4-a716-446655440301"
    uid_real, sess_real = _login_quest(client, real_sub)
    assert uid_real != DEMO_OWNER_ID
    real_marker = "REAL-OWNER-ONLY saxophone repair ZEBRA-9917"
    tm_client.upsert_record_and_enqueue(
        uid_real,
        record_id="rec:real1",
        source="quest:chat",
        at="2026-11-24T07:00:00Z",
        author=uid_real,
        text="I need REAL-OWNER-ONLY saxophone repair ZEBRA-9917 in December",
        enqueue="none",
        direct_fact={
            "id": "f_real_only",
            "text": real_marker,
            "subject_path": "hobbies/saxophone",
            "valid_from": "2026-11-24T07:00:00Z",
            "provenance": "user_supplied",
            "status": "active",
            "evidence": ["rec:real1"],
        },
    )

    demo = _demo_session(client)

    real_feed = client.get("/api/today", headers={"X-App-Session": sess_real})
    assert real_feed.status_code == 200, real_feed.text
    real_data = real_feed.json()
    assert real_data["owner_id"] == uid_real
    assert real_data["demo"] is False

    demo_feed = client.get("/api/today?refresh=1", headers={"X-App-Session": demo["session_token"]})
    assert demo_feed.status_code == 200, demo_feed.text
    demo_data = demo_feed.json()
    assert demo_data["owner_id"] == DEMO_OWNER_ID
    assert demo_data["demo"] is True
    assert real_marker not in json.dumps(demo_data)
    assert "ZEBRA-9917" not in json.dumps(demo_data)

    # Real owner's chat turn stays unlabelled too.
    app.state.chat_runner = lambda _prompt: {
        "text": json.dumps({"reply": "Real reply.", "cited_fact_ids": []}),
        "runner": "claude-cli",
        "model": "claude-haiku-4-5-20251001",
    }
    chat = client.post(
        "/api/chat/turn",
        headers={"X-App-Session": sess_real},
        json={"text": "hello"},
    )
    assert chat.status_code == 200, chat.text
    assert chat.json()["demo"] is False


def test_jwt_login_cannot_take_over_demo_owner_id(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _app, _id_svc, _tm_client, client = _build_harness(tmp_path, monkeypatch)

    demo = _demo_session(client)
    assert demo["user_id"] == DEMO_OWNER_ID

    # A JWT whose subject equals the demo UUID must NOT resolve the demo user:
    # the store falls back to a fresh usr_ user because the id is taken.
    jwt_tok = sign_hs256_jwt(default_claims(sub=DEMO_OWNER_ID))
    sess = client.post(
        "/api/identity/sessions",
        headers={"Authorization": f"Bearer {jwt_tok}"},
        json={"app_id": "quest"},
    )
    assert sess.status_code == 200, sess.text
    assert sess.json()["user_id"] != DEMO_OWNER_ID

    # And the demo endpoint still resolves the fixed synthetic owner afterwards.
    again = _demo_session(client)
    assert again["user_id"] == DEMO_OWNER_ID


def test_demo_spoof_inputs_ignored_or_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _app, _id_svc, _tm_client, client = _build_harness(tmp_path, monkeypatch)

    # Unauthenticated feed stays 401: demo mode never opens an anonymous path.
    assert client.get("/api/today").status_code == 401

    _uid_real, sess_real = _login_quest(client, "550e8400-e29b-41d4-a716-446655440302")

    # A demo query flag is ignored: the flag comes only from the verified owner.
    resp = client.get("/api/today?refresh=1&demo=true", headers={"X-App-Session": sess_real})
    assert resp.status_code == 200, resp.text
    assert resp.json()["demo"] is False

    # A caller-supplied owner on the demo endpoint is ignored: fixed owner only.
    forced = client.post("/api/demo/session", json={"owner": "someone-else", "user_id": "someone-else"})
    assert forced.status_code == 200, forced.text
    assert forced.json()["user_id"] == DEMO_OWNER_ID
    assert forced.json()["demo"] is True

    # Spoofed identity headers on the feed are rejected, not honored.
    spoof = client.get(
        "/api/today",
        headers={"X-App-Session": sess_real, "X-User-Id": DEMO_OWNER_ID},
    )
    assert spoof.status_code == 400, spoof.text
