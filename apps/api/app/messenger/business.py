"""Chat-to-action chain. The model proposes. A tap is the only side effect, and it stays blocked without an adapter."""

from __future__ import annotations

from datetime import datetime, timezone

from app.actions import ActionEngine, InputValue, PrepareIn
from app.messenger.capabilities import TASK
from app.messenger.store import ChatStore

_JOKE = ("haha", "lol", "good one")


def summarise(store: ChatStore, user_id: str, conversation_id: str) -> dict:
    messages = store.since(conversation_id, user_id, 0)
    return {
        "scope": conversation_id,
        "citations": [item["id"] for item in messages if not item["deleted"]],
        "decision_written": False,
    }


def _select_catchup_indices(total: int, max_lines: int = 5) -> list[int]:
    if total <= 0:
        return []
    if total <= max_lines:
        return list(range(total))
    # Pick 5 spread-out indices: start, ~25%, ~50%, ~75%, latest.
    raw = [0, total // 4, total // 2, (3 * total) // 4, total - 1]
    seen: set[int] = set()
    out: list[int] = []
    for idx in raw:
        if 0 <= idx < total and idx not in seen:
            seen.add(idx)
            out.append(idx)
    return out


def catch_up(
    store: ChatStore,
    user_id: str,
    conversation_id: str,
    *,
    min_messages: int = 20,
    force: bool = False,
) -> dict:
    """Return 3-5 catch-up lines, each linked to a real message ID, or 'No evidence'.

    Decision detection stays cut (``decision_written`` is always ``False``).
    """
    messages = store.since(conversation_id, user_id, 0)
    usable = [
        item
        for item in messages
        if not item.get("deleted") and str(item.get("body") or "").strip()
    ]
    as_of = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if not usable:
        return {
            "conversation_id": conversation_id,
            "message_count": 0,
            "min_messages": min_messages,
            "eligible": False,
            "lines": [
                {
                    "text": "No evidence",
                    "message_id": None,
                    "sender_id": None,
                    "seq": None,
                    "created_at": None,
                    "has_evidence": False,
                }
            ],
            "notice": "No evidence in this thread yet.",
            "decision_written": False,
            "as_of": as_of,
        }

    if len(usable) < min_messages and not force:
        return {
            "conversation_id": conversation_id,
            "message_count": len(usable),
            "min_messages": min_messages,
            "eligible": False,
            "lines": [],
            "notice": f"Thread has {len(usable)} messages; Catch me up activates over {min_messages} messages.",
            "decision_written": False,
            "as_of": as_of,
        }

    usable_by_id = {item["id"]: item for item in usable}
    indices = _select_catchup_indices(len(usable), max_lines=5)
    lines: list[dict] = []
    for idx in indices:
        msg = usable[idx]
        mid = msg.get("id")
        if not mid or mid not in usable_by_id:
            lines.append(
                {
                    "text": "No evidence",
                    "message_id": None,
                    "sender_id": None,
                    "seq": None,
                    "created_at": None,
                    "has_evidence": False,
                }
            )
            continue
        snippet = " ".join(str(msg["body"]).strip().split())
        if len(snippet) > 180:
            snippet = snippet[:177] + "..."
        lines.append(
            {
                "text": snippet,
                "message_id": mid,
                "sender_id": msg.get("sender_id"),
                "seq": msg.get("seq"),
                "created_at": msg.get("created_at"),
                "has_evidence": True,
            }
        )

    return {
        "conversation_id": conversation_id,
        "message_count": len(usable),
        "min_messages": min_messages,
        "eligible": True,
        "lines": lines,
        "notice": None,
        "decision_written": False,
        "as_of": as_of,
    }


def decision_from_messages(messages: list[dict]) -> dict | None:
    usable = [item for item in messages if not item["deleted"]]
    if len(usable) < 2:
        return None
    blob = " ".join(item["body"].lower() for item in usable)
    if any(token in blob for token in _JOKE) and "deadline" not in blob and "agree" not in blob:
        return None
    if "agree" not in blob and "deadline" not in blob:
        return None
    return {
        "text": usable[-1]["body"],
        "evidence_ids": [item["id"] for item in usable],
        "status": "candidate",
    }


def propose_decision(store: ChatStore, user_id: str, conversation_id: str) -> dict | None:
    found = decision_from_messages(store.since(conversation_id, user_id, 0))
    if found is None:
        return None
    return store.save_decision(conversation_id, user_id, found["text"], found["evidence_ids"], recorded=False)


def note_model_text(text: str) -> dict:
    return {"text": text, "status": None}


def reminder_for(caller_id: str, target_id: str) -> None:
    if caller_id != target_id:
        raise PermissionError("no_reminder_for_another_member")


def prepare_task(engine: ActionEngine, owner: str, *, title: str, assignee: str, due: str, evidence_ids: list[str], key: str) -> dict:
    body = PrepareIn(
        capability_id=TASK,
        fields={
            "title": InputValue(value=title),
            "assignee": InputValue(value=assignee),
            "due": InputValue(value=due),
            "evidence_message_ids": InputValue(value=",".join(evidence_ids)),
        },
        preparation_key=key,
    )
    return engine.prepare(owner, body)
