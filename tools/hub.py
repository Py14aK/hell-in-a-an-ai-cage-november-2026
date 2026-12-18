#!/usr/bin/env python3
"""hub.py: the shared session log for every agent in this repository.

Run from the repository root:

    python3 tools/hub.py log --agent GROK --task "#5 batch 1" --result failed \
        --what "posting page did not load" --evidence "HTTP 999" --next "try the employer page"
    python3 tools/hub.py status            last entries, open failures first
    python3 tools/hub.py render            rewrite SESSION.md from the logs
    python3 tools/hub.py render --check    exit 1 if SESSION.md is out of date
    python3 tools/hub.py check             refuse personal data and document files
    python3 tools/hub.py check --staged    the same, for files staged for commit

Standard library only. Exit codes: 0 ok, 1 check failed, 2 bad input.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

AGENTS = ("CLAUDE", "CHATGPT", "GROK", "GEMINI", "COPILOT", "ME")
RESULTS = ("ok", "failed", "blocked", "partial")
OPEN = ("failed", "blocked", "partial")
REQUIRED = ("ts", "agent", "task", "result", "what")
TEXT_FIELDS = ("task", "what", "evidence", "next")
MAX_FIELD = 300
TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"

# Files that carry personal data by their nature. Images are allowed under assets/ only,
# because a screenshot of an application form is a document in disguise.
DOC_EXT = {".doc", ".docx", ".odt", ".rtf", ".pdf", ".pages", ".xls", ".xlsx", ".msg", ".eml"}
IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic", ".bmp"}
IMG_OK_DIR = "assets/"
SKIP_DIRS = {".git", "private", "__pycache__"}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
EMAIL_OK = ("users.noreply.github.com", "noreply@anthropic.com", "git@github.com")
# Bulgarian numbers: +359 with any spacing, or a ten-digit mobile starting 087, 088, 089, 098, 099.
PHONE = re.compile(
    r"(?<![\w/.-])(?:\+359[ -]?\d{2,3}(?:[ -]?\d{2,4}){2,3}|0(?:87|88|89|98|99)\d(?:[ -]?\d{3}){2})(?!\d)"
)
IBAN = re.compile(r"\b[A-Z]{2}\d{2}[A-Z]{4}[A-Z0-9]{10,18}\b")


def root_dir(arg_root=None):
    """Repository root: --root, then CAGE_ROOT, then the parent of tools/."""
    if arg_root:
        return Path(arg_root).resolve()
    env = os.environ.get("CAGE_ROOT")
    if env:
        return Path(env).resolve()
    return Path(__file__).resolve().parent.parent


def now_utc():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def mask(s):
    """Show enough to find the spot, never the whole value: check output is public."""
    return s[:3] + "*" * max(0, len(s) - 3)


def personal_hits(text):
    """Return (kind, value) pairs for contact details and account numbers found in text."""
    hits = []
    for m in EMAIL.finditer(text):
        if not any(ok in m.group(0) for ok in EMAIL_OK):
            hits.append(("email", m.group(0)))
    for m in PHONE.finditer(text):
        hits.append(("phone", m.group(0)))
    for m in IBAN.finditer(text):
        hits.append(("iban", m.group(0)))
    return hits


def clean(value):
    """One line, single spaces, no table-breaking pipes."""
    return " ".join(str(value or "").replace("|", "/").split())


def validate_entry(entry, expect_agent=None):
    """Return a list of problems with one log entry. Empty list means valid."""
    problems = []
    if not isinstance(entry, dict):
        return ["not a JSON object"]
    for key in REQUIRED:
        if not clean(entry.get(key)):
            problems.append(f"missing {key}")
    if entry.get("agent") not in AGENTS:
        problems.append(f"agent must be one of {', '.join(AGENTS)}")
    elif expect_agent and entry["agent"] != expect_agent:
        problems.append(f"agent {entry['agent']} written in the {expect_agent} log")
    if entry.get("result") not in RESULTS:
        problems.append(f"result must be one of {', '.join(RESULTS)}")
    if entry.get("result") == "ok" and not clean(entry.get("evidence")):
        problems.append("result ok needs evidence: a link, a hash or a command with its output")
    try:
        dt.datetime.strptime(str(entry.get("ts")), TS_FORMAT)
    except ValueError:
        problems.append("ts must look like 2026-11-29T19:05:12Z")
    for key in TEXT_FIELDS:
        value = clean(entry.get(key))
        if len(value) > MAX_FIELD:
            problems.append(f"{key} is longer than {MAX_FIELD} characters")
        for kind, hit in personal_hits(value):
            problems.append(f"{key} holds a {kind} ({mask(hit)})")
    return problems


def read_entries(root):
    """Read every log line. Returns (entries, problems); invalid lines go to problems."""
    entries, problems = [], []
    base = root / "sessions"
    if not base.is_dir():
        return entries, problems
    for path in sorted(base.glob("*/*.jsonl")):
        agent_dir = path.parent.name
        rel = path.relative_to(root).as_posix()
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError) as exc:
            problems.append(f"{rel}: unreadable ({exc.__class__.__name__})")
            continue
        for number, line in enumerate(lines, 1):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                problems.append(f"{rel}:{number}: not valid JSON")
                continue
            found = validate_entry(entry, expect_agent=agent_dir)
            if found:
                problems.append(f"{rel}:{number}: " + "; ".join(found))
                continue
            entries.append(entry)
    entries.sort(key=lambda e: (e["ts"], e["agent"], e["task"]))
    return entries, problems


def open_items(entries):
    """Latest entry per (agent, task) whose result is not ok."""
    latest = {}
    for entry in entries:
        latest[(entry["agent"], entry["task"])] = entry
    items = [e for e in latest.values() if e["result"] in OPEN]
    items.sort(key=lambda e: (e["ts"], e["agent"], e["task"]), reverse=True)
    return items


def when(entry):
    return entry["ts"][:16].replace("T", " ")


def cmd_log(args, root):
    stamp = now_utc()
    entry = {
        "ts": stamp.strftime(TS_FORMAT),
        "agent": args.agent.upper(),
        "task": clean(args.task),
        "result": args.result,
        "what": clean(args.what),
    }
    if clean(args.evidence):
        entry["evidence"] = clean(args.evidence)
    if clean(args.next):
        entry["next"] = clean(args.next)
    problems = validate_entry(entry)
    if problems:
        print("NOT LOGGED: " + "; ".join(problems), file=sys.stderr)
        return 2
    path = root / "sessions" / entry["agent"] / (stamp.strftime("%Y-%m-%d") + ".jsonl")
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(entry, ensure_ascii=False, sort_keys=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")
    print(line)
    print("logged to " + path.relative_to(root).as_posix())
    return 0


def cmd_status(args, root):
    entries, problems = read_entries(root)
    items = open_items(entries)
    print(f"entries {len(entries)} | open {len(items)} | invalid lines {len(problems)}")
    if items:
        print("OPEN (failed, blocked or partial, not yet followed by an ok):")
        for e in items:
            print(f"  {when(e)} {e['agent']:8} {e['result']:8} {e['task']}: {e['what']}")
            if e.get("next"):
                print(f"           next: {e['next']}")
    print(f"LAST {args.n}:")
    for e in entries[-args.n:][::-1]:
        print(f"  {when(e)} {e['agent']:8} {e['result']:8} {e['task']}: {e['what']}")
    for problem in problems:
        print("INVALID " + problem)
    return 0


def render_text(entries):
    items = open_items(entries)
    last = entries[-1]["ts"] if entries else "none"
    out = [
        "# SESSION",
        "",
        "The shared session of this repository: what each agent did last, open failures first.",
        "Generated from sessions/ by `python3 tools/hub.py render`. Do not edit by hand.",
        "",
        f"Last entry: {last}. Entries: {len(entries)}. Open: {len(items)}.",
        "",
        "## Open: failed, blocked or partial, not yet followed by an ok",
        "",
    ]
    if items:
        out += ["| When (UTC) | Agent | Task | Result | What | Next |", "|---|---|---|---|---|---|"]
        for e in items:
            out.append(
                f"| {when(e)} | {e['agent']} | {e['task']} | {e['result']} | {e['what']} | {e.get('next', '')} |"
            )
    else:
        out.append("Nothing open.")
    out += ["", "## Last three entries per agent", ""]
    for agent in AGENTS:
        mine = [e for e in entries if e["agent"] == agent][-3:][::-1]
        if not mine:
            continue
        out.append(f"### {agent}")
        for e in mine:
            tail = f" Evidence: {e['evidence']}" if e.get("evidence") else ""
            out.append(f"- {when(e)} {e['result']}: {e['task']}. {e['what']}.{tail}")
        out.append("")
    out += [
        "## Where things are",
        "",
        "- Rules for every agent: AGENTS.md",
        "- Job board: issues #2 to #5, protocol in skills/cross-comm/SKILL.md",
        "- Raw log: sessions/<AGENT>/<date>.jsonl",
        "- Referee reports: claude/",
        "",
    ]
    return "\n".join(out)


def cmd_render(args, root):
    entries, problems = read_entries(root)
    text = render_text(entries)
    path = root / "SESSION.md"
    current = path.read_text(encoding="utf-8") if path.exists() else None
    if args.check:
        if current == text:
            print("SESSION.md is current")
            return 0
        print("SESSION.md is out of date: run python3 tools/hub.py render")
        return 1
    path.write_text(text, encoding="utf-8")
    print(f"SESSION.md written: {len(entries)} entries, {len(open_items(entries))} open, {len(problems)} invalid lines")
    return 0


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True)


def files_to_check(root, staged):
    """Yield (relative path, bytes). Uses git when it can, a plain walk otherwise."""
    try:
        if staged:
            names = git(root, "diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR").stdout
        else:
            names = git(root, "ls-files", "-z").stdout
        rels = [n.decode("utf-8", "replace") for n in names.split(b"\0") if n]
        for rel in rels:
            if staged:
                data = git(root, "show", ":" + rel).stdout
            else:
                path = root / rel
                if not path.is_file():
                    continue
                data = path.read_bytes()
            yield rel, data
        return
    except (subprocess.CalledProcessError, FileNotFoundError):
        if staged:
            raise SystemExit("check --staged needs a git repository")
    for path in sorted(root.rglob("*")):
        if not path.is_file() or SKIP_DIRS.intersection(path.relative_to(root).parts):
            continue
        yield path.relative_to(root).as_posix(), path.read_bytes()


def cmd_check(args, root):
    problems, count = [], 0
    for rel, data in files_to_check(root, args.staged):
        count += 1
        ext = Path(rel).suffix.lower()
        if ext in DOC_EXT:
            problems.append(f"{rel}: document files do not belong in this repository")
            continue
        if ext in IMG_EXT:
            if not rel.startswith(IMG_OK_DIR):
                problems.append(f"{rel}: images are allowed under {IMG_OK_DIR} only")
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for kind, hit in personal_hits(line):
                problems.append(f"{rel}:{number}: {kind} ({mask(hit)})")
    _, log_problems = read_entries(root)
    problems += log_problems
    if problems:
        print(f"CHECK FAILED: {len(problems)} problem(s) in {count} file(s)")
        for problem in problems:
            print("  " + problem)
        return 1
    print(f"CHECK OK: {count} file(s), no documents, no contact details, log lines valid")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="hub.py", description="Shared session log for every agent.")
    parser.add_argument("--root", help="repository root (default: the parent of tools/)")
    sub = parser.add_subparsers(dest="command", required=True)
    log = sub.add_parser("log", help="append one attempt to your log")
    log.add_argument("--agent", required=True, help="one of " + ", ".join(AGENTS))
    log.add_argument("--task", required=True, help='what the attempt belongs to, e.g. "#5 batch 1"')
    log.add_argument("--result", required=True, choices=RESULTS)
    log.add_argument("--what", required=True, help="one line: what happened")
    log.add_argument("--evidence", default="", help="link, hash, or command with the tail of its output")
    log.add_argument("--next", default="", help="one next action")
    status = sub.add_parser("status", help="print open failures and the last entries")
    status.add_argument("-n", type=int, default=10)
    render = sub.add_parser("render", help="rewrite SESSION.md from the logs")
    render.add_argument("--check", action="store_true", help="exit 1 if SESSION.md is out of date")
    check = sub.add_parser("check", help="refuse personal data and document files")
    check.add_argument("--staged", action="store_true", help="check staged files only")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    root = root_dir(args.root)
    if not root.is_dir():
        print(f"no such directory: {root}", file=sys.stderr)
        return 2
    handler = {"log": cmd_log, "status": cmd_status, "render": cmd_render, "check": cmd_check}[args.command]
    return handler(args, root)


if __name__ == "__main__":
    sys.exit(main())
