"""Shared helpers for the composable-sql skill: paths, sanitizing, leak check. Repo specifics come from the adapter.

Everything that may leave this machine (failed questions, sample rows, docs) goes through sanitize_text(), and the
exact text that is sent must pass leak_check() immediately before sending (propose.py does this at send time).

Fail-closed rules:
  * Arabic tokens (len >= 3) are matched as plain substrings, because the proclitics و ب ل ف ك ال attach to the word
    ("لأحمد") and a word-boundary match would miss them. Over-redaction is expected and fine.
  * leak_check reports a kind + short hash per hit, never the sensitive value itself.
  * Extra forbidden strings (government-office / royal names, personal emails) come from a denylist file OUTSIDE the
    repo (env COMPOSABLE_SQL_DENYLIST). If it is missing, sending steps refuse.
Reports (raw questions, packets, proposals) live outside the repo (env COMPOSABLE_SQL_REPORTS).
"""
import hashlib
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter  # noqa: E402

A = adapter.load()

ARABIC = re.compile(r"[؀-ۿ]")
TASHKEEL = "[ً-ٰٟـ]*"                               # optional harakat / tatweel between letters
CLITICS = "(?:وال|بال|لل|فال|كال|ال|[وبلفك])*"         # proclitics that attach to an Arabic word
_AR_CLASS = {"ا": "[اأإآٱ]", "أ": "[اأإآٱ]", "إ": "[اأإآٱ]", "آ": "[اأإآٱ]", "ى": "[ىي]", "ي": "[ىي]",
             "ة": "[ةه]", "ه": "[ةه]"}
NAME_PARTICLES = {"al", "bin", "bint", "abu", "ibn", "the", "and"}

# Generic identifier patterns (order matters: specific before loose). Repo-specific ones come from A.extra_regexes.
GENERIC_PATTERNS = {
    "<EID>": re.compile(r"784-\d{4}-\d{7}-\d"),
    "<IBAN>": re.compile(r"\bAE\d{2}[\s]?(?:\d[\s]?){19}\b"),
    "<EMAIL>": re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    "<PHONE>": re.compile(r"(?:\+|00)?971[\s-]?\d[\d\s-]{7,10}\d|\b05\d[\s-]?\d{3}[\s-]?\d{4}\b"),
}


class DenylistMissing(Exception):
    pass


# ---- paths (outside the repo) ----------------------------------------------------------------------------------
def reports_dir():
    return Path(os.environ.get("COMPOSABLE_SQL_REPORTS") or A.default_reports_dir)


def failed_log():
    return reports_dir() / "failed_queries.jsonl"


def proposals_dir():
    return reports_dir() / "proposals"


def denylist_path():
    return Path(os.environ.get("COMPOSABLE_SQL_DENYLIST") or A.default_denylist)


def load_denylist(required=True):
    """Lines of the denylist file (blank lines and #comments skipped). Missing file: raise unless not required."""
    p = denylist_path()
    if not p.is_file():
        if required:
            raise DenylistMissing(
                f"Denylist file not found: {p}\n"
                "Create it (plain text, one forbidden string per line: government-office / royal names, personal "
                "emails; an empty file is allowed) or point COMPOSABLE_SQL_DENYLIST at it. Nothing is sent without it.")
        return set()
    return {ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")}


# ---- terms -----------------------------------------------------------------------------------------------------
def _tokens(name):
    return {t for t in re.split(r"\s+", name.strip()) if len(t) >= 3 and t.lower() not in NAME_PARTICLES}


def get_terms(require_denylist=True):
    """(full_names, name_tokens, ids): adapter terms read from the DB + the external denylist."""
    deny = load_denylist(required=require_denylist)
    with A.ro_connect() as conn:
        full, tokens, ids = A.sensitive_terms(conn)
    full, tokens = set(full) | deny, set(tokens)
    for d in deny:
        tokens |= _tokens(d)
    return full, tokens, set(ids)


def terms_or_fallback():
    """Best effort for local logging: DB terms if reachable, else denylist only (never raises)."""
    try:
        return get_terms(require_denylist=False)
    except Exception:
        deny = load_denylist(required=False)
        toks = set()
        for d in deny:
            toks |= _tokens(d)
        return set(deny), toks, set()


# ---- matching --------------------------------------------------------------------------------------------------
def _patterns():
    return {**GENERIC_PATTERNS, **A.extra_regexes}


def _arabic_substring(token):
    """Any alef/ya/ta-marbuta spelling, harakat allowed between letters, and NO word boundary."""
    token = re.sub("[ً-ٰٟـ]", "", token)          # a DB term may itself carry harakat
    return re.compile(TASHKEEL.join(_AR_CLASS.get(ch, re.escape(ch)) for ch in token))


def _arabic_with_clitics(token):
    return re.compile("(?<![؀-ۿ])" + CLITICS + _arabic_substring(token).pattern)


def _word(term):
    return re.compile(r"(?<!\w)" + re.escape(term).replace(r"\ ", r"\s+") + r"(?!\w)", re.I)


def _name_regex(term):
    if ARABIC.search(term) and len(term.strip()) >= 3:
        return _arabic_substring(term)
    return _word(term)


def _id_regex(value):
    """Ids match across any separator run: 'DXB V 92000' also finds 'dxb-v-92000'; emails find themselves."""
    parts = re.findall(r"[A-Za-z0-9؀-ۿ]+", value)
    if len("".join(parts)) < 3:
        return None
    return re.compile(r"(?<![A-Za-z0-9])" + r"[^A-Za-z0-9]*".join(re.escape(p) for p in parts) + r"(?![A-Za-z0-9])", re.I)


def _label(kind, value):
    return f"{kind}#{hashlib.sha1(value.encode('utf-8')).hexdigest()[:6]}"


def sanitize_text(text, terms=None):
    """Replace names, ids and identifier-shaped strings with placeholders (best effort; leak_check is the gate)."""
    full, tokens, ids = terms if terms is not None else get_terms()
    out = str(text)
    for i in sorted(ids, key=len, reverse=True):
        rx = _id_regex(i)
        if rx:
            out = rx.sub("<ID>", out)
    for placeholder, rx in _patterns().items():
        out = rx.sub(placeholder, out)
    names = sorted(full | tokens, key=len, reverse=True)          # longest first: full name before its tokens
    for n in names:
        if ARABIC.search(n) and len(n.strip()) >= 3:
            out = _arabic_with_clitics(n).sub("<PERSON>", out)    # swallow the attached prefix too
            out = _arabic_substring(n).sub("<PERSON>", out)       # then anything left (mid-word hits)
        else:
            out = _word(n).sub("<PERSON>", out)
    return out


def leak_check(text, terms=None):
    """Return labels of what is still present in text (empty list = clean). Never returns the raw values."""
    full, tokens, ids = terms if terms is not None else get_terms()
    found = set()
    for n in full | tokens:
        if _name_regex(n).search(text):
            found.add(_label("name", n))
    for i in ids:
        rx = _id_regex(i)
        if rx and rx.search(text):
            found.add(_label("id", i))
    for placeholder, rx in _patterns().items():
        if rx.search(text):
            found.add(f"{placeholder.strip('<>').lower()}-pattern")
    return sorted(found)
