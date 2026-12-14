#!/usr/bin/env python3
"""Ask a cloud model to propose how to cover a failed question. Nothing is implemented here.

  propose.py F001 [--dry-run] [--timeout 600] [--backend claude|codex] [--model M]
                  [--i-understand-codex-reads-files]
      reads <reports>/proposals/F001/packet.md, writes proposal.json + proposal.md next to it

Backends:
  claude (default)  `claude -p` with NO tools: --tools "", empty MCP config, no slash commands/skills, no session saved,
                    cwd = an empty temp dir, packet on stdin. The model can see only the prompt text, so the packet is
                    its entire world. Default model `haiku` (flag --model or env COMPOSABLE_SQL_CLOUD_MODEL).
                    Never uses --bare (it breaks subscription login).
  codex             `codex exec`. Its read-only sandbox blocks WRITES, not READS: the model can run shell commands that
                    read any file your user can (database, .env). Needs --i-understand-codex-reads-files.
Send-time gate: leak_check (DB terms + external denylist + regexes) is recomputed on the exact final prompt string
immediately before the subprocess call; any hit exits 2 and nothing is sent. A missing denylist file refuses too.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402
import failed_queries as fq  # noqa: E402

STR, STRS = {"type": "string"}, {"type": "array", "items": {"type": "string"}}
PROPOSAL_SCHEMA = {
    "type": "object",
    "properties": {
        "interpretation": STR,
        "should_refuse": {"type": "boolean"},
        "refuse_reason": STR,
        "ambiguities": {"type": "array", "items": {"type": "object", "properties": {
            "question": STR, "options": STRS}, "required": ["question", "options"]}},
        "expressible_today": {"type": "boolean"},
        "current_spec_attempt": STR,
        "new_primitives": {"type": "array", "items": {"type": "object", "properties": {
            "kind": {"type": "string", "enum": ["metric", "group_by", "filter", "mode", "having", "compare", "other"]},
            "name": STR, "definition": STR, "compiler_sketch": STR, "files_to_change": STRS},
            "required": ["kind", "name", "definition", "compiler_sketch", "files_to_change"]}},
        "other_questions_unlocked": STRS,
        "test_cases": {"type": "array", "items": {"type": "object", "properties": {
            "question": STR, "oracle_sql": STR, "kind": {"type": "string", "enum": ["value", "rows", "rows_unordered"]}},
            "required": ["question", "oracle_sql", "kind"]}},
        "risks": STRS,
    },
    "required": ["interpretation", "should_refuse", "refuse_reason", "ambiguities", "expressible_today",
                 "current_spec_attempt", "new_primitives", "other_questions_unlocked", "test_cases", "risks"],
}

INSTRUCTIONS = """You are helping extend a question-answering system over fleet operations data (warehouses, vehicles, routes).
A planner fills a query spec (a JSON form); a compiler turns it into SQL over approved, PII-masked views. The planner never writes SQL.
One question could not be answered (see the packet). Decide how to cover it:

1. If the current spec can already express it, say so and show the spec; the fix is then a prompt rule, not new code.
2. Otherwise propose the MOST GENERAL extension: a new metric, group_by value, filter, mode, having option or comparison
   in the existing spec. Never propose a handler for this one question. List 4+ sibling questions the same change also answers.
3. If the question is ambiguous, give the clarifying question(s) with 2-3 concrete options each, written as real alternatives.
4. Give test cases (the question plus oracle_sql: plain PostgreSQL over BASE tables, half-open date ranges, Asia/Dubai dates,
   the as-of clock stated in the packet). The oracle SQL only computes the expected answer; a human will check it.
5. If it cannot be answered correctly from this data, set should_refuse true and say why. A refusal is better than a wrong number.
Be concrete about files: the spec module (the form), the metric registry, the compiler, the planner prompt.
The packet contains sample rows only; do not assume values beyond them. Reply with ONE JSON object only (no prose, no code fence)
that matches this JSON Schema:
"""


def full_instructions():
    return INSTRUCTIONS + json.dumps(PROPOSAL_SCHEMA, separators=(",", ":"))


# ---- validation / parsing --------------------------------------------------------------------------------------
_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool}


def validate(obj, schema, path="$"):
    """Tiny JSON-schema subset validator (type, properties, required, items, enum). Returns a list of errors."""
    errs = []
    t = schema.get("type")
    if t and not isinstance(obj, _TYPES[t]):
        return [f"{path}: expected {t}"]
    if "enum" in schema and obj not in schema["enum"]:
        errs.append(f"{path}: not one of {schema['enum']}")
    if t == "object":
        for k in schema.get("required", []):
            if k not in obj:
                errs.append(f"{path}: missing {k}")
        for k, sub in schema.get("properties", {}).items():
            if k in obj:
                errs += validate(obj[k], sub, f"{path}.{k}")
    if t == "array" and "items" in schema:
        for i, v in enumerate(obj):
            errs += validate(v, schema["items"], f"{path}[{i}]")
    return errs


def extract_json(text):
    """First JSON object found in text (tolerates code fences and surrounding prose)."""
    dec = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                obj, _ = dec.raw_decode(text[i:])
            except ValueError:
                continue
            if isinstance(obj, dict):
                return obj
    raise ValueError("no JSON object in the model reply")


def parse_envelope(stdout):
    """Structured output from `claude --json-schema`; our own validator is a second check."""
    env = json.loads(stdout)
    if env.get("is_error"):
        raise RuntimeError(f"claude reported an error: {str(env.get('result'))[:300]}")
    proposal = env.get("structured_output")
    if not proposal:
        raise ValueError("claude returned no structured_output")
    errs = validate(proposal, PROPOSAL_SCHEMA)
    if errs:
        raise ValueError("proposal does not match PROPOSAL_SCHEMA: " + "; ".join(errs[:6]))
    return proposal


# ---- backends --------------------------------------------------------------------------------------------------
def claude_cmd(model, system_prompt, mcp_path):
    exe = shutil.which("claude") or "claude"
    return [exe, "-p", "--model", model, "--effort", "medium", "--output-format", "json", "--strict-mcp-config",
            "--mcp-config", mcp_path, "--tools", "", "--disable-slash-commands", "--no-session-persistence",
            "--json-schema", json.dumps(PROPOSAL_SCHEMA, separators=(",", ":")), "--system-prompt", system_prompt]


def run_claude(packet, timeout, model):
    with tempfile.TemporaryDirectory() as tmp:                      # empty cwd: nothing to read even if a tool leaked
        mcp = os.path.join(tmp, "mcp.json")
        Path(mcp).write_text('{"mcpServers":{}}', encoding="utf-8")
        work = os.path.join(tmp, "cwd")
        os.mkdir(work)
        r = subprocess.run(claude_cmd(model, full_instructions(), mcp), input=packet, capture_output=True, text=True,
                           encoding="utf-8", timeout=timeout, cwd=work)
    if r.returncode != 0 and not r.stdout.strip():
        sys.exit(f"claude failed: {(r.stderr)[-400:]}")
    try:
        return parse_envelope(r.stdout)
    except (ValueError, RuntimeError) as e:
        sys.exit(f"claude reply unusable: {e}")


def _strict(schema):
    """Codex structured output wants additionalProperties:false and every property required."""
    s = dict(schema)
    if s.get("type") == "object":
        props = {k: _strict(v) for k, v in s.get("properties", {}).items()}
        s.update(properties=props, required=list(props), additionalProperties=False)
    if s.get("type") == "array":
        s["items"] = _strict(s["items"])
    return s


def run_codex(prompt, timeout, model):
    print("WARNING: codex can READ local files (its sandbox only blocks writes): the model may run shell commands "
          "that read the database or .env. Prefer the default claude backend.", file=sys.stderr)
    with tempfile.TemporaryDirectory() as tmp:
        sp, op = os.path.join(tmp, "schema.json"), os.path.join(tmp, "out.json")
        Path(sp).write_text(json.dumps(_strict(PROPOSAL_SCHEMA)), encoding="utf-8")
        cmd = [shutil.which("codex") or "codex", "exec", "--skip-git-repo-check", "--sandbox", "read-only",
               "--ephemeral", "--output-schema", sp, "-o", op, "-"]
        if model:
            cmd[2:2] = ["-m", model]
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8", timeout=timeout, cwd=tmp)
        if r.returncode != 0 or not os.path.exists(op):
            sys.exit(f"codex failed: {(r.stdout + r.stderr)[-400:]}")
        proposal = json.loads(Path(op).read_text(encoding="utf-8"))
    errs = validate(proposal, PROPOSAL_SCHEMA)
    if errs:
        sys.exit("codex proposal does not match PROPOSAL_SCHEMA: " + "; ".join(errs[:6]))
    return proposal


# ---- output ----------------------------------------------------------------------------------------------------
def render_md(p):
    L = [f"# Proposal\n\n**Interpretation:** {p['interpretation']}\n"]
    if p["should_refuse"]:
        L.append(f"**The model recommends refusing:** {p['refuse_reason']}\n")
    if p["expressible_today"]:
        L.append(f"**Already expressible** with the current spec: `{p['current_spec_attempt']}`. The fix is a prompt rule.\n")
    if p["ambiguities"]:
        L.append("## Clarifying questions")
        for a in p["ambiguities"]:
            L.append(f"- {a['question']}\n" + "\n".join(f"  - ({chr(97 + i)}) {o}" for i, o in enumerate(a["options"])))
    if p["new_primitives"]:
        L.append("\n## New primitives")
        for n in p["new_primitives"]:
            L.append(f"### {n['kind']}: {n['name']}\n{n['definition']}\n\nSketch: {n['compiler_sketch']}\n\n"
                     f"Files: {', '.join(n['files_to_change'])}")
    L.append("\n## Other questions this unlocks\n" + "\n".join(f"- {q}" for q in p["other_questions_unlocked"]))
    L.append("\n## Test cases (oracle SQL needs human review)")
    for t in p["test_cases"]:
        L.append(f"- **{t['question']}** ({t['kind']})\n  ```sql\n  {t['oracle_sql'].strip()}\n  ```")
    L.append("\n## Risks\n" + "\n".join(f"- {r}" for r in p["risks"]))
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--backend", choices=("claude", "codex"), default="claude")
    ap.add_argument("--model", default=os.environ.get("COMPOSABLE_SQL_CLOUD_MODEL") or "haiku")
    ap.add_argument("--i-understand-codex-reads-files", action="store_true", dest="codex_ok")
    args = ap.parse_args(argv)
    if args.backend == "codex" and not args.codex_ok:
        print("REFUSED: codex can read local files (database, .env) even in its read-only sandbox. "
              "Pass --i-understand-codex-reads-files to use it anyway.", file=sys.stderr)
        sys.exit(2)
    try:
        terms = C.get_terms()                       # DB terms + denylist; refuses when the denylist file is missing
    except C.DenylistMissing as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:                          # DB down: cannot know the sensitive terms, so fail closed
        print(f"REFUSED: cannot read sensitive terms from the database ({type(e).__name__}).", file=sys.stderr)
        sys.exit(2)
    d = C.proposals_dir() / args.id
    packet = (d / "packet.md").read_text(encoding="utf-8")         # missing file = packet step not done yet
    prompt = full_instructions() + "\n\n" + packet                  # the exact string that leaves the machine
    # Send-time gate: recompute on the final prompt, right before the subprocess call, so edits after the packet
    # step (or a changed database / denylist) cannot slip through.
    leaks = C.leak_check(prompt, terms)
    if leaks:
        print(f"LEAK CHECK FAILED on the final prompt, nothing sent. Still present: {leaks}", file=sys.stderr)
        sys.exit(2)
    if args.dry_run:
        print(prompt)
        print(f"[dry-run] prompt length {len(prompt)} chars; send-time gate passed", file=sys.stderr)
        return
    try:
        if args.backend == "claude":
            proposal = run_claude(packet, args.timeout, args.model)
        else:
            proposal = run_codex(prompt, args.timeout, args.model if args.model != "haiku" else None)
    except FileNotFoundError:
        sys.exit(f"{args.backend} CLI not found: propose from the packet yourself (same fields); do not query real rows.")
    except subprocess.TimeoutExpired:
        sys.exit(f"{args.backend} timed out after {args.timeout}s")
    (d / "proposal.json").write_text(json.dumps(proposal, ensure_ascii=False, indent=2), encoding="utf-8")
    (d / "proposal.md").write_text(render_md(proposal), encoding="utf-8")
    fq.set_state(args.id, "proposed")
    print(f"proposal written: {d / 'proposal.md'}")


if __name__ == "__main__":
    main()
