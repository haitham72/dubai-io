"""Adapter loader. Generic scripts import only this module; repo specifics live in adapters/<name>.py.

Select with env COMPOSABLE_SQL_ADAPTER (default "masar").

An adapter module provides:
  domain_blurb, dialect, as_of, code_home, oracle_paths, eval_cmds, SAFE, extra_regexes,
  default_reports_dir, default_denylist,
  schema_json(), metrics_rows(), ro_connect() (context manager), table_columns(conn, table),
  sample_rows(conn, table, n, seed) -> (cols, rows, total), sensitive_terms(conn) -> (full_names, name_tokens, ids)
"""
import importlib
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

REQUIRED = ("domain_blurb", "dialect", "as_of", "code_home", "oracle_paths", "eval_cmds", "SAFE", "extra_regexes",
            "default_reports_dir", "default_denylist", "schema_json", "metrics_rows", "ro_connect",
            "table_columns", "sample_rows", "sensitive_terms")


def load(name=None):
    name = name or os.environ.get("COMPOSABLE_SQL_ADAPTER", "masar")
    mod = importlib.import_module(f"adapters.{name}")
    missing = [r for r in REQUIRED if not hasattr(mod, r)]
    if missing:
        raise RuntimeError(f"adapter {name!r} is missing: {', '.join(missing)}")
    return mod
