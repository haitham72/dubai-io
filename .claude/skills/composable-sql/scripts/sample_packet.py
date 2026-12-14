#!/usr/bin/env python3
"""Build the sanitized packet a cloud model may see for one failed question.

  sample_packet.py F001 [--seed 7] [--rows 3]  ->  <reports>/proposals/F001/packet.md

Contents: the sanitized question and how the agent failed, what the form can express today (query schema + metric
registry), the data columns, and N sample rows per table with every identifying column replaced by <column>. Only
columns on the adapter's SAFE allowlist are ever shown. Tables missing in this DB are reported as "unavailable".
The packet is sanitized as a whole and must pass leak_check() (DB terms + external denylist + regexes) or nothing
is written (exit 2). A missing denylist file also refuses (exit 2).
"""
import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402
import failed_queries as fq  # noqa: E402

A = C.A


def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join("" if v is None else str(v).replace("|", "/") for v in r) + " |" for r in rows]
    return "\n".join(out)


def build(entry, seed, n, terms):
    """Returns (sanitized packet text, sampled table names, unavailable table names)."""
    sampled, unavailable = [], []
    parts = [f"# Packet (sample seed {seed}, {n} rows per table)",
             "## Domain", A.domain_blurb + f"\nSQL dialect: {A.dialect}. As-of clock: {A.as_of}.",
             "## Failed question (sanitized)", entry["question_sanitized"],
             "## How the agent failed", f"status: {entry['status']}\nreason: {entry['reason'] or '(none)'}\n"
             f"seen {entry.get('count', 1)} time(s)"
             + (f"\nspec the local model produced: {entry['spec']}" if entry.get("spec") else ""),
             "## What the agent can express today: the query-spec JSON schema",
             "A planner fills this form; a compiler turns it into SQL. It never writes SQL.",
             "```json\n" + json.dumps(A.schema_json(), separators=(",", ":")) + "\n```",
             "## Metric registry"]
    mrows = A.metrics_rows()
    keys = list(mrows[0]) if mrows else []
    parts.append(md_table(keys, [[m[k] for k in keys] for m in mrows]))
    parts.append(f"## Sample rows: {n} per table. Identifying columns appear as <column>; rows are independent, "
                 "so ids do not line up across tables.")
    with A.ro_connect() as conn:
        for table in A.SAFE:
            try:
                if not A.table_columns(conn, table):
                    raise LookupError(table)
                cols, rows, total = A.sample_rows(conn, table, n, seed)
            except Exception:                           # table missing in this build: say so, keep going
                try:
                    conn.rollback()
                except Exception:
                    pass
                unavailable.append(table)
                parts.append(f"### {table}\n(unavailable)")
                continue
            shown = [[(v if c in A.SAFE[table] else f"<{c}>") for c, v in zip(cols, r)] for r in rows]
            sampled.append(table)
            parts.append(f"### {table} ({total} rows)\ncolumns: " + ", ".join(cols) + "\n" + md_table(cols, shown))
    return C.sanitize_text("\n\n".join(parts), terms), sampled, unavailable


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--rows", type=int, default=3)
    args = ap.parse_args()
    try:
        terms = C.get_terms()                           # DB terms + denylist; refuses if the denylist is missing
    except C.DenylistMissing as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:                          # DB down: cannot know the sensitive terms, so fail closed
        print(f"REFUSED: cannot read sensitive terms from the database ({type(e).__name__}).", file=sys.stderr)
        sys.exit(2)
    entry = fq.get(args.id)
    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(10**6)
    text, sampled, unavailable = build(entry, seed, args.rows, terms)
    leaks = C.leak_check(text, terms)
    if leaks:
        print(f"LEAK CHECK FAILED, packet not written. Still present: {leaks}", file=sys.stderr)
        sys.exit(2)
    out = C.proposals_dir() / args.id
    out.mkdir(parents=True, exist_ok=True)
    (out / "packet.md").write_text(text, encoding="utf-8")
    fq.set_state(args.id, "packet")
    print(f"packet written: {out / 'packet.md'}  ({len(text)} chars, leak check clean, seed {seed})\n"
          f"sampled: {', '.join(sampled) or '-'}; unavailable: {', '.join(unavailable) or '-'}")


if __name__ == "__main__":
    main()
