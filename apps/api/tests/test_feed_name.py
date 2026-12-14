"""R3.5 / D30: one feed-name constant per runtime, no literal "Dots" in backend surfaces."""
import re
from pathlib import Path

from app.feed_name import FEED_NAME
from app.luna.graph import INSTRUCTIONS

ROOT = Path(__file__).resolve().parents[3]
TS_TOKENS = ROOT / "packages" / "design-tokens" / "src" / "index.ts"


def test_feed_name_is_nonempty_without_retired_wording():
    assert isinstance(FEED_NAME, str) and FEED_NAME.strip()
    assert not re.search(r"\bdots\b", FEED_NAME, re.IGNORECASE)


def test_luna_prompt_uses_constant():
    assert FEED_NAME in INSTRUCTIONS
    assert "{FEED_NAME}" not in INSTRUCTIONS


def test_luna_prompt_has_no_literal_dots():
    assert not re.search(r"\bDots\b", INSTRUCTIONS)


def test_backend_sources_have_no_literal_dots():
    offenders = []
    for path in sorted((ROOT / "apps" / "api" / "app").rglob("*.py")):
        if re.search(r"\bDots\b", path.read_text(encoding="utf-8")):
            offenders.append(str(path.relative_to(ROOT)))
    assert offenders == []


def test_python_and_typescript_feed_names_match():
    text = TS_TOKENS.read_text(encoding="utf-8")
    match = re.search(r'export const FEED_NAME = "([^"]+)";', text)
    assert match, "FEED_NAME missing from design-tokens"
    assert FEED_NAME == match.group(1)
