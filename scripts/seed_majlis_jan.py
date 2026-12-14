#!/usr/bin/env python3
"""Seed the Majlis January demo cohort (namespace: majlis-jan-demo-v1).

Usage:
  python scripts/seed_majlis_jan.py --verify
  DEMO_SEED_ENABLED=true python scripts/seed_majlis_jan.py --apply
  DEMO_SEED_ENABLED=true python scripts/seed_majlis_jan.py --reset-demo
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "apps" / "api"
if str(API) not in sys.path:
    sys.path.insert(0, str(API))


def _store_target() -> str | Path:
    url = (os.environ.get("DATABASE_URL") or "").strip()
    if url:
        return url
    data = API / "data" / "actions.sqlite3"
    data.parent.mkdir(parents=True, exist_ok=True)
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="Write Majlis demo rows (requires DEMO_SEED_ENABLED=true)")
    mode.add_argument("--reset-demo", action="store_true", help="Delete majlis-jan-demo-v1 rows only")
    mode.add_argument("--verify", action="store_true", help="Verify seeded row counts")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    enabled = (os.environ.get("DEMO_SEED_ENABLED") or "").strip().lower() in ("1", "true", "yes")
    if (args.apply or args.reset_demo) and not enabled:
        print("Refusing: set DEMO_SEED_ENABLED=true for --apply / --reset-demo", file=sys.stderr)
        return 2

    from app.actions import ActionStore
    from app.community.demo_majlis_jan import NAMESPACE, apply_majlis_seed, reset_majlis_seed, verify_majlis_seed

    store = ActionStore(_store_target())
    try:
        if args.reset_demo:
            result = {"action": "reset-demo", "namespace": NAMESPACE, "deleted": reset_majlis_seed(store)}
        elif args.apply:
            result = {"action": "apply", **apply_majlis_seed(store)}
        else:
            result = {"action": "verify", "namespace": NAMESPACE, "verify": verify_majlis_seed(store)}

        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(json.dumps(result, default=str))
        if args.apply or args.verify:
            return 0 if result.get("verify", {}).get("ok") else 1
        return 0
    finally:
        store.db.close()


if __name__ == "__main__":
    raise SystemExit(main())
