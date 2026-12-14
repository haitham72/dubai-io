"""Guardrail tests for composable-sql. No database needed: terms are passed explicitly or monkeypatched.

All names, emails, phones, ids and plates below are obviously synthetic.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import _common as C  # noqa: E402
import failed_queries as fq  # noqa: E402
import propose  # noqa: E402
import sample_packet  # noqa: E402

EN = "Zorvan Quimby"
AR = "زيرفان كوبي"
AR_CLITIC = "لزيرفان"                        # ل + name, attached prefix
EMAIL = "zorvan.q@example.test"
PHONE = "+971 50 000 0000"
EID = "784-1999-0000000-0"
COORD = "25.204800, 55.270800"
PLATE = "ZZZ Q 99999"

TERMS = ({EN, AR}, {"Zorvan", "Quimby", "زيرفان", "كوبي"}, {PLATE})

SAMPLES = {
    "en_name": EN, "ar_clitic": AR_CLITIC, "ar_name": AR, "email": EMAIL, "phone": PHONE, "eid": EID,
    "coord": COORD, "plate": PLATE,
}


@pytest.fixture(autouse=True)
def env(tmp_path, monkeypatch):
    deny = tmp_path / "denylist.txt"
    deny.write_text("# synthetic\nForbiddenOfficeName\n", encoding="utf-8")
    monkeypatch.setenv("COMPOSABLE_SQL_REPORTS", str(tmp_path / "reports"))
    monkeypatch.setenv("COMPOSABLE_SQL_DENYLIST", str(deny))
    return tmp_path


# ---- happy path: sanitize then leak_check is clean -------------------------------------------------------------
def test_sanitize_then_clean():
    text = (f"Fines for {EN} and {AR_CLITIC} {AR}, mail {EMAIL}, call {PHONE}, id {EID}, "
            f"at {COORD}, vehicle {PLATE}.")
    out = C.sanitize_text(text, TERMS)
    for raw in SAMPLES.values():
        assert raw not in out
    assert C.leak_check(out, TERMS) == []


@pytest.mark.parametrize("prefix", ["و", "ب", "ل", "ف", "ك", "ال", "وال", "بال"])
def test_arabic_clitics_are_replaced(prefix):
    out = C.sanitize_text(f"سيارة {prefix}زيرفان", TERMS)
    assert "زيرفان" not in out
    assert C.leak_check(out, TERMS) == []


def test_clean_text_passes():
    assert C.leak_check("How many open fines did the fleet have last month? AED 500, 12.5 km", TERMS) == []


# ---- failure path: unsanitized text is flagged -----------------------------------------------------------------
@pytest.mark.parametrize("kind", sorted(SAMPLES))
def test_leak_check_flags_unsanitized(kind):
    leaks = C.leak_check(f"question mentions {SAMPLES[kind]} here", TERMS)
    assert leaks, kind
    assert all(EN not in x and PLATE not in x for x in leaks)      # labels, never raw values


def test_regexes_flag_without_any_terms():
    empty = (set(), set(), set())
    for kind in ("email", "phone", "eid", "coord", "plate"):
        assert C.leak_check(SAMPLES[kind], empty), kind
    assert C.leak_check("AE070331234567890123456", empty)          # IBAN


# ---- send-time gate in propose.py ------------------------------------------------------------------------------
def _packet(env, text):
    d = Path(env) / "reports" / "proposals" / "F001"
    d.mkdir(parents=True)
    (d / "packet.md").write_text(text, encoding="utf-8")


def _never(*a, **k):
    raise AssertionError("subprocess.run must not be called")


def test_send_gate_blocks_dirty_prompt(env, monkeypatch):
    _packet(env, f"# Packet\nquestion about {EN} {PHONE}")
    monkeypatch.setattr(C, "get_terms", lambda **k: TERMS)
    monkeypatch.setattr(subprocess, "run", _never)
    with pytest.raises(SystemExit) as e:
        propose.main(["F001"])
    assert e.value.code == 2


def test_send_gate_uses_denylist_terms(env, monkeypatch):
    _packet(env, "# Packet\nmentions ForbiddenOfficeName")
    monkeypatch.setattr(C.A, "ro_connect", _fake_conn)
    monkeypatch.setattr(C.A, "sensitive_terms", lambda conn: (set(), set(), set()))
    monkeypatch.setattr(subprocess, "run", _never)
    with pytest.raises(SystemExit) as e:
        propose.main(["F001"])
    assert e.value.code == 2


def test_clean_prompt_passes_dry_run(env, monkeypatch, capsys):
    _packet(env, "# Packet\nHow many vehicles per depot kind?")
    monkeypatch.setattr(C, "get_terms", lambda **k: TERMS)
    monkeypatch.setattr(subprocess, "run", _never)
    propose.main(["F001", "--dry-run"])
    assert "send-time gate passed" in capsys.readouterr().err


def test_missing_denylist_refuses(env, monkeypatch):
    _packet(env, "# Packet\nclean")
    monkeypatch.setenv("COMPOSABLE_SQL_DENYLIST", str(env / "nope.txt"))
    monkeypatch.setattr(subprocess, "run", _never)
    with pytest.raises(SystemExit) as e:
        propose.main(["F001"])
    assert e.value.code == 2
    with pytest.raises(SystemExit) as e:
        _run_sample_packet(monkeypatch)
    assert e.value.code == 2


def _run_sample_packet(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["sample_packet.py", "F001"])
    sample_packet.main()


def test_codex_needs_explicit_flag(env, monkeypatch):
    _packet(env, "# Packet\nclean")
    monkeypatch.setattr(subprocess, "run", _never)
    with pytest.raises(SystemExit) as e:
        propose.main(["F001", "--backend", "codex"])
    assert e.value.code == 2


class _fake_conn:
    def __enter__(self):
        return object()

    def __exit__(self, *a):
        return False


# ---- claude backend plumbing -----------------------------------------------------------------------------------
def test_claude_cmd_is_toolless():
    cmd = propose.claude_cmd("haiku", "sys", "mcp.json")
    assert "--bare" not in cmd
    assert cmd[cmd.index("--tools") + 1] == ""
    for flag in ("--strict-mcp-config", "--disable-slash-commands", "--output-format", "--effort", "--system-prompt"):
        assert flag in cmd
    assert cmd[cmd.index("--model") + 1] == "haiku"
    assert json.loads(cmd[cmd.index("--json-schema") + 1]) == propose.PROPOSAL_SCHEMA


def test_envelope_parse_and_validate():
    good = {k: ([] if v["type"] == "array" else False if v["type"] == "boolean" else "x")
            for k, v in propose.PROPOSAL_SCHEMA["properties"].items()}
    env = json.dumps({"is_error": False, "structured_output": good})
    assert propose.parse_envelope(env)["interpretation"] == "x"
    bad = dict(good)
    del bad["risks"]
    with pytest.raises(ValueError):
        propose.parse_envelope(json.dumps({"structured_output": bad}))
    with pytest.raises(ValueError):
        propose.parse_envelope(json.dumps({"is_error": False, "result": json.dumps(good)}))
    with pytest.raises(RuntimeError):
        propose.parse_envelope(json.dumps({"is_error": True, "result": "boom"}))


# ---- failed_queries dedupe -------------------------------------------------------------------------------------
def test_dedupe_bumps_count_and_keeps_variants():
    a = fq.log_failure("How many fines did the fleet get?", "unsupported", "t", terms=TERMS)
    b = fq.log_failure("how many  FINES did the fleet get?", "unsupported", "t", terms=TERMS)
    c = fq.log_failure("how many fines did the fleet get?  ", "unsupported", "t", terms=TERMS)
    assert a["id"] == b["id"] == c["id"] == "F001"
    row = fq.get("F001")
    assert row["count"] == 3
    assert "how many  FINES did the fleet get?" in row["variants"]
    assert len(fq._read()) == 1


def test_failed_log_lives_outside_repo(env):
    fq.log_failure(f"fines of {EN}", "unsupported", terms=TERMS)
    assert Path(C.failed_log()).is_relative_to(env)
    assert EN not in fq.get("F001")["question_sanitized"]


# ---- Arabic spelling variants ----------------------------------------------------------------------------------
AR_TERMS = ({"أحمد"}, {"أحمد"}, set())


@pytest.mark.parametrize("text", ["احمد", "لاحمد", "أَحْمَد", "بأحمد", "والاحمد", "إحمد", "أحـمد"])
def test_arabic_spelling_variants(text):
    assert C.leak_check(f"سائق {text} غادر", AR_TERMS), text
    out = C.sanitize_text(f"سائق {text} غادر", AR_TERMS)
    assert C.leak_check(out, AR_TERMS) == [], out
