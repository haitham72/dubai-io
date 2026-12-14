"""Masar adapter: fleet business entry (warehouse -> vehicles -> routes) on the HAV backend, PostgreSQL.

Backend root: env MASAR_BACKEND, else <contest>/apps/masar/backend (after D28), else the HAV checkout.
DB: HAV's own get_engine() (it loads its settings itself; the URL is never printed here), or env MASAR_DB_URL
for a throwaway/test database. Every connection is read-only.
"""
import os
import re
import sys
from contextlib import contextmanager
from pathlib import Path

CONTEST_ROOT = Path(__file__).resolve().parents[5]
_HAV_BACKEND = Path(r"g:\Haitham\VsCode\HHAV - His higness agentic vehicles\backend")


def backend_root():
    env = os.environ.get("MASAR_BACKEND")
    if env:
        return Path(env)
    inrepo = CONTEST_ROOT / "apps" / "masar" / "backend"
    return inrepo if inrepo.exists() else _HAV_BACKEND


def _ensure_path():
    root = str(backend_root())
    if root not in sys.path:
        sys.path.insert(0, root)


domain_blurb = ("Masar fleet operations: warehouses (depots) -> vehicles (assets) -> routes (jobs, plans, runs). "
                "Users ask about fines, fuel, vehicles and routing in plain English or Arabic.")
dialect = "postgresql"
as_of = "2026-11-26T10:00:00+04:00"          # HAV demo clock (app/analytics/runner.py DEFAULT_DEMO_AS_OF)
code_home = str(backend_root())              # HAV today; apps/masar/backend after D28
default_reports_dir = r"G:\Haitham\lab-data\composable-sql\masar"
default_denylist = r"G:\Haitham\lab-data\composable-sql\masar\denylist.txt"

oracle_paths = [str(backend_root() / "tests" / "analytics" / "oracles")]
eval_cmds = {
    "spec_tests": 'cd "{code_home}" && uv run --no-sync python -m pytest -p no:cacheprovider -o addopts="" tests/queryspec -q',
    "db_tests": 'cd "{code_home}" && HAV_TEST_DB_SUFFIX=<unique> uv run --no-sync python -m pytest -p no:cacheprovider -o addopts="" <test path> -q',
    "oracle_dir": "tests/analytics/oracles (+ oracle_manifest.json)",
    "planner_triage": "available once the planner (question -> spec) exists",
    "lm_matrix": "available once the planner exists",
}

# table/view -> columns that carry no identity. Everything else is shown as <column>. Fail closed.
# Sampling prefers PII-masked v_* views; this list is the second layer. Names, plates, ids, area/stop labels,
# issuer, legacy depot text and every coordinate are deliberately absent.
SAFE = {
    "v_fine_attribution": {
        "category", "amount_aed", "status", "occurred_at", "issued_at", "emirate", "vehicle_class", "make", "model",
        "driver_known", "attribution_source"},
    "v_assets": {
        "make", "model", "model_year", "vehicle_class", "fuel_type", "status", "odometer_km", "in_service_on"},
    "vehicle_class_profiles": {
        "vehicle_class", "default_tier", "routing_profile", "seats", "payload_kg", "volume_m3", "pallets",
        "needs_operator", "licence_class"},
    "depots": {"kind", "emirate", "open_time", "close_time", "bays", "active"},
    "route_jobs": {
        "plan_date", "kind", "window_start", "window_end", "service_min", "demand", "required_tier", "required_class",
        "priority", "mandatory", "status", "template_position"},
    "route_plans": {
        "plan_date", "status", "solver", "order_source", "solver_version", "objective", "expires_at", "created_at"},
    "route_runs": {"plan_version", "during", "total_min", "total_km", "salik_aed_estimate"},
}

# Plates look like "A 12345", "DXB V 92000", "TST A1" (assets.plate is free text; plate_key strips separators).
_PLATE = re.compile(r"\b(?:[A-Z]{1,3}[ -][A-Z]{1,2}[ -]?\d{1,5}|[A-Z]{1,2}[ -]\d{3,5})\b")
_COORD_FALLBACK = re.compile(r"-?\d{1,3}\.\d{3,}(\s*,\s*-?\d{1,3}\.\d{3,})?")   # same as app/routing/redaction.py


def _coord():
    try:
        _ensure_path()
        from app.routing.redaction import _COORD
        return _COORD
    except Exception:
        return _COORD_FALLBACK


extra_regexes = {"<PLATE>": _PLATE, "<COORD>": _coord()}


def schema_json():
    _ensure_path()
    from app.queryspec.spec import json_schema_for_llm
    return json_schema_for_llm()


def metrics_rows():
    _ensure_path()
    from sqlalchemy import column, table
    from sqlalchemy.dialects.postgresql import dialect as pg
    from app.queryspec.metrics import REGISTRY
    rows = []
    for m in REGISTRY.values():
        try:
            t = table(m.source_view, column("fine_id"), column("amount_aed"))
            expr = str(m.sql(t).compile(dialect=pg()))
        except Exception:
            expr = m.null_handling
        rows.append({"name": m.name, "source_view": m.source_view, "clock_column": m.clock_column, "sql": expr,
                     "unit": m.unit, "decimal": m.decimal, "label_en": m.label_en, "label_ar": m.label_ar,
                     "attribution": m.attribution, "null_handling": m.null_handling})
    return rows


@contextmanager
def ro_connect():
    """Read-only connection (BEGIN READ ONLY via the driver). Never writes, never migrates."""
    _ensure_path()
    from sqlalchemy import create_engine
    url = os.environ.get("MASAR_DB_URL")
    if url:
        engine = create_engine(url, connect_args={"connect_timeout": 5})
    else:
        from app.db.session import get_engine
        # same database as HAV's engine (URL never printed), but our own short-lived engine with a connect timeout
        engine = create_engine(get_engine().url, connect_args={"connect_timeout": 5})
        url = "own-engine"
    conn = engine.connect().execution_options(postgresql_readonly=True)
    try:
        yield conn
    finally:
        try:
            conn.rollback()
        finally:
            conn.close()
        if url:
            engine.dispose()


def _check(table):
    if table not in SAFE:
        raise ValueError(f"{table} is not on the SAFE allowlist")


def table_columns(conn, table):
    """[(column, type)] from information_schema; [] when the table/view does not exist."""
    from sqlalchemy import text
    _check(table)
    rows = conn.execute(text("SELECT column_name, data_type FROM information_schema.columns "
                             "WHERE table_schema = current_schema() AND table_name = :t ORDER BY ordinal_position"),
                        {"t": table}).fetchall()
    return [(r[0], r[1]) for r in rows]


def _round(v):
    if isinstance(v, float):
        return round(v, 2)
    if hasattr(v, "quantize"):          # Decimal
        return round(v, 2)
    return v


def sample_rows(conn, table, n, seed):
    """(cols, rows, total). Deterministic for a given seed: ORDER BY md5(whole-row text || seed)."""
    from sqlalchemy import text
    _check(table)
    total = conn.execute(text(f"SELECT count(*) FROM {table}")).scalar()          # table is from SAFE, not input
    res = conn.execute(text(f"SELECT t.* FROM {table} AS t ORDER BY md5(t::text || :seed) LIMIT :n"),
                       {"seed": str(seed), "n": int(n)})
    cols = list(res.keys())
    rows = [[_round(v) for v in r] for r in res.fetchall()]
    return cols, rows, total


_NAME_PARTICLES = {"al", "bin", "bint", "abu", "ibn", "the", "and"}


def _tokens(name):
    return {t for t in re.split(r"\s+", name.strip()) if len(t) >= 3 and t.lower() not in _NAME_PARTICLES}


def _fetch(conn, sql):
    """Rows of one read-only query; [] if the table/column is absent in this build (then reset the transaction)."""
    from sqlalchemy import text
    try:
        return conn.execute(text(sql)).fetchall()
    except Exception:
        conn.rollback()
        return []


def sensitive_terms(conn):
    """(full_names, name_tokens, ids) read from the DB. Covers driver names EN/AR + aliases, employee_no,
    beneficiary refs/licence/emails, plates/VINs/asset refs, owner-org names and contact emails, manager names,
    insurance policy numbers, fine reference numbers, depot codes/names, and names of places used by depots or
    route jobs (private stops). Passenger refs are beneficiary ids, so beneficiary ids are included."""
    full, ids = set(), set()
    queries = [
        ("SELECT name_en, name_ar FROM beneficiaries", "names"),
        ("SELECT unnest(aliases), NULL FROM beneficiaries", "names"),
        ("SELECT internal_id, ref FROM beneficiaries", "ids"),                       # internal_id = employee_no
        ("SELECT licence_number, contact_email FROM beneficiaries", "ids"),
        ("SELECT id::text, NULL FROM beneficiaries", "ids"),                         # route_jobs.passenger_ref
        ("SELECT plate, vin FROM assets", "ids"),
        ("SELECT ref, NULL FROM assets", "ids"),
        ("SELECT name_en, name_ar FROM owner_orgs", "names"),
        ("SELECT contact_email, ref FROM owner_orgs", "ids"),
        ("SELECT name_en, name_ar FROM managers", "names"),
        ("SELECT policy_no, NULL FROM insurances", "ids"),
        ("SELECT ref, reference_no FROM fines", "ids"),
        ("SELECT name_en, name_ar FROM depots", "names"),
        ("SELECT code, NULL FROM depots", "ids"),
        ("SELECT DISTINCT p.name_en, p.name_ar FROM geo_places p WHERE p.id IN "
         "(SELECT place_id FROM depots UNION SELECT place_id FROM route_jobs)", "names"),
    ]
    for sql, kind in queries:
        for row in _fetch(conn, sql):
            for v in row:
                if v is None or not str(v).strip():
                    continue
                (full if kind == "names" else ids).add(str(v).strip())
                if kind == "ids":                      # plates also appear without separators (plate_key)
                    squashed = re.sub(r"[\s-]+", "", str(v))
                    if squashed != str(v).strip():
                        ids.add(squashed)
    tokens = set()
    for name in full:
        tokens |= _tokens(name)
    return full, tokens, ids
