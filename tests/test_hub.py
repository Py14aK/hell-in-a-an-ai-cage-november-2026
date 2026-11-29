"""Tests for tools/hub.py. Run from the repository root: python3 -m unittest discover -s tests -v

Contact details used as test data are built at run time, so this file holds none.
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent / "tools" / "hub.py"
_spec = importlib.util.spec_from_file_location("hub", HUB)
hub = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hub)

MAIL = "someone" + "@" + "mailhost" + ".bg"
MOBILE = "0888" + " 123" + " 456"
INTL = "+359" + " 88" + " 123" + " 4567"
ACCOUNT = "BG" + "80" + "BNBG" + "96611020345678"


def run(root, *args):
    return subprocess.run(
        [sys.executable, "-I", str(HUB), "--root", str(root), *args], capture_output=True, text=True
    )


def log(root, agent="GROK", task="#5 batch 1", result="failed", what="posting page did not load", **extra):
    args = ["log", "--agent", agent, "--task", task, "--result", result, "--what", what]
    for key, value in extra.items():
        args += ["--" + key, value]
    return run(root, *args)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def lines(self, agent):
        files = sorted((self.root / "sessions" / agent).glob("*.jsonl"))
        return [json.loads(x) for f in files for x in f.read_text(encoding="utf-8").splitlines()]


class LogTests(Base):
    def test_log_writes_one_valid_line(self):
        done = log(self.root)
        self.assertEqual(done.returncode, 0, done.stderr)
        entries = self.lines("GROK")
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["result"], "failed")
        self.assertTrue(entries[0]["ts"].endswith("Z"))
        self.assertEqual(hub.validate_entry(entries[0], expect_agent="GROK"), [])

    def test_agent_name_is_case_insensitive_and_checked(self):
        self.assertEqual(log(self.root, agent="grok").returncode, 0)
        self.assertEqual(log(self.root, agent="SIRI").returncode, 2)
        self.assertFalse((self.root / "sessions" / "SIRI").exists())

    def test_ok_needs_evidence(self):
        self.assertEqual(log(self.root, result="ok", what="posted status").returncode, 2)
        self.assertEqual(log(self.root, result="ok", what="posted status", evidence="commit abc1234").returncode, 0)

    def test_log_refuses_contact_details_and_masks_them(self):
        for secret in (MAIL, MOBILE, INTL, ACCOUNT):
            done = log(self.root, what="sent the CV to " + secret)
            self.assertEqual(done.returncode, 2, secret)
            self.assertNotIn(secret, done.stdout + done.stderr)
        self.assertFalse((self.root / "sessions").exists())

    def test_fields_are_single_line(self):
        self.assertEqual(log(self.root, what="first line\nsecond | line").returncode, 0)
        self.assertEqual(self.lines("GROK")[0]["what"], "first line second / line")


class PatternTests(unittest.TestCase):
    def test_ids_dates_and_urls_are_not_phones(self):
        for text in (
            "https://www.linkedin.com/jobs/view/4487789528/",
            "2026-11-29T19:05:12Z",
            "commit bf65fd84dec67458e2a5875c7f2983d2ba13f5b5",
            "issue #5, batch 1, 57,600 checks",
        ):
            self.assertEqual(hub.personal_hits(text), [], text)

    def test_allowed_addresses(self):
        self.assertEqual(hub.personal_hits("97693014+Py14aK@users.noreply.github.com"), [])
        self.assertEqual(hub.personal_hits("uses: actions/checkout@v4"), [])
        self.assertEqual(hub.personal_hits("@AGENTS.md"), [])

    def test_contact_details_are_found(self):
        kinds = [k for k, _ in hub.personal_hits(f"{MAIL} {MOBILE} {INTL} {ACCOUNT}")]
        self.assertEqual(kinds, ["email", "phone", "phone", "iban"])


class SessionTests(Base):
    def write(self, agent, entries):
        path = self.root / "sessions" / agent / "2026-11-29.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")

    def entry(self, ts, agent, task, result, **extra):
        base = {"ts": ts, "agent": agent, "task": task, "result": result, "what": "x"}
        base.update(extra)
        return base

    def test_a_failure_stays_open_until_an_ok_follows(self):
        self.write("GROK", [
            self.entry("2026-11-29T10:00:00Z", "GROK", "A", "failed"),
            self.entry("2026-11-29T11:00:00Z", "GROK", "A", "ok", evidence="link"),
            self.entry("2026-11-29T12:00:00Z", "GROK", "B", "blocked"),
        ])
        entries, problems = hub.read_entries(self.root)
        self.assertEqual(problems, [])
        self.assertEqual([e["task"] for e in hub.open_items(entries)], ["B"])

    def test_render_is_deterministic_and_check_mode_detects_drift(self):
        self.write("GROK", [self.entry("2026-11-29T10:00:00Z", "GROK", "A", "failed", next="retry")])
        self.assertEqual(run(self.root, "render").returncode, 0)
        first = (self.root / "SESSION.md").read_text(encoding="utf-8")
        self.assertEqual(run(self.root, "render").returncode, 0)
        self.assertEqual(first, (self.root / "SESSION.md").read_text(encoding="utf-8"))
        self.assertIn("| 2026-11-29 10:00 | GROK | A | failed | x | retry |", first)
        self.assertEqual(run(self.root, "render", "--check").returncode, 0)
        self.assertEqual(log(self.root, agent="CLAUDE", task="B").returncode, 0)
        self.assertEqual(run(self.root, "render", "--check").returncode, 1)

    def test_status_lists_open_items(self):
        self.write("GROK", [self.entry("2026-11-29T10:00:00Z", "GROK", "A", "failed")])
        out = run(self.root, "status").stdout
        self.assertIn("entries 1 | open 1 | invalid lines 0", out)


class CheckTests(Base):
    def test_clean_tree_passes(self):
        (self.root / "grok").mkdir()
        (self.root / "grok" / "note_2026-11-29.md").write_text("status only\n", encoding="utf-8")
        done = run(self.root, "check")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("CHECK OK", done.stdout)

    def test_documents_images_and_contact_details_fail(self):
        (self.root / "grok").mkdir()
        (self.root / "assets").mkdir()
        (self.root / "grok" / "cv.docx").write_bytes(b"PK\x03\x04")
        (self.root / "grok" / "form.png").write_bytes(b"\x89PNG")
        (self.root / "assets" / "diagram.png").write_bytes(b"\x89PNG")
        (self.root / "grok" / "note_2026-11-29.md").write_text("line one\ncall " + MOBILE + "\n", encoding="utf-8")
        done = run(self.root, "check")
        self.assertEqual(done.returncode, 1)
        self.assertIn("grok/cv.docx", done.stdout)
        self.assertIn("grok/form.png", done.stdout)
        self.assertNotIn("assets/diagram.png", done.stdout)
        self.assertIn("grok/note_2026-11-29.md:2: phone", done.stdout)
        self.assertNotIn(MOBILE, done.stdout)

    def test_private_folder_is_not_scanned_outside_git(self):
        (self.root / "private" / "grok").mkdir(parents=True)
        (self.root / "private" / "grok" / "cv.docx").write_bytes(b"PK\x03\x04")
        self.assertEqual(run(self.root, "check").returncode, 0)

    def test_bad_log_lines_fail(self):
        path = self.root / "sessions" / "GROK" / "2026-11-29.jsonl"
        path.parent.mkdir(parents=True)
        path.write_text(
            '{"ts": "2026-11-29T10:00:00Z", "agent": "CLAUDE", "task": "A", "result": "failed", "what": "x"}\n'
            "not json\n",
            encoding="utf-8",
        )
        done = run(self.root, "check")
        self.assertEqual(done.returncode, 1)
        self.assertIn("agent CLAUDE written in the GROK log", done.stdout)
        self.assertIn("2026-11-29.jsonl:2: not valid JSON", done.stdout)

    def test_staged_mode_reads_the_index(self):
        def git(*args):
            subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

        git("init", "-q")
        (self.root / "ok_2026-11-29.md").write_text("fine\n", encoding="utf-8")
        git("add", "ok_2026-11-29.md")
        self.assertEqual(run(self.root, "check", "--staged").returncode, 0)
        (self.root / "cv.pdf").write_bytes(b"%PDF-1.7")
        git("add", "cv.pdf")
        done = run(self.root, "check", "--staged")
        self.assertEqual(done.returncode, 1)
        self.assertIn("cv.pdf", done.stdout)


if __name__ == "__main__":
    unittest.main()
