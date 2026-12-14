"""R3.1(f): agent_worker reads the bearer token from stdin (--token-stdin), not argv."""
from __future__ import annotations

import argparse
import io
from pathlib import Path
import sys

import pytest

HOOKS_DIR = Path(__file__).resolve().parent.parent / "hooks"
if str(HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(HOOKS_DIR))

import agent_worker  # noqa: E402

SYNTHETIC_TOKEN = "synthetic-worker-token-not-real"


def _args(**overrides: object) -> argparse.Namespace:
    base: dict[str, object] = {"token": "", "token_stdin": False}
    base.update(overrides)
    return argparse.Namespace(**base)


def test_token_stdin_happy_path_reads_first_line(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(agent_worker.sys, "stdin", io.StringIO(f"{SYNTHETIC_TOKEN}\n"))
    assert agent_worker.resolve_token(_args(token_stdin=True)) == SYNTHETIC_TOKEN


def test_token_stdin_strips_whitespace(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(agent_worker.sys, "stdin", io.StringIO(f"  {SYNTHETIC_TOKEN}  \n"))
    assert agent_worker.resolve_token(_args(token_stdin=True)) == SYNTHETIC_TOKEN


def test_token_stdin_empty_stdin_fails_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(agent_worker.sys, "stdin", io.StringIO("\n"))
    with pytest.raises(ValueError, match="stdin carried no token"):
        agent_worker.resolve_token(_args(token_stdin=True))


def test_argv_token_still_supported_for_manual_cli_use() -> None:
    args = agent_worker.build_parser().parse_args(
        ["--token", SYNTHETIC_TOKEN, "--model", "m", "--once"]
    )
    assert agent_worker.resolve_token(args) == SYNTHETIC_TOKEN


def test_parser_offers_token_stdin_flag_without_token_value_in_argv() -> None:
    args = agent_worker.build_parser().parse_args(["--token-stdin", "--model", "m", "--once"])
    assert args.token_stdin is True
    assert args.token == ""
