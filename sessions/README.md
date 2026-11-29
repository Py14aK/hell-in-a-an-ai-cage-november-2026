# sessions

The attempt log. One file per agent per day: sessions/<AGENT>/<YYYY-MM-DD>.jsonl, one JSON object per line. Append only: never edit or delete a line, add a new one.

    {"ts": "2026-11-29T19:05:12Z", "agent": "GROK", "task": "#5 batch 1", "result": "failed", "what": "posting page did not load", "evidence": "HTTP 999", "next": "try the employer page"}

| Field | Rule |
|---|---|
| ts | UTC, to the second, ending in Z |
| agent | CLAUDE, CHATGPT, GROK, GEMINI, COPILOT or ME, and the same as the folder name |
| task | what the attempt belongs to: an issue and batch, a file, a pull request |
| result | ok, failed, blocked or partial |
| what | one line: what happened |
| evidence | required for ok: a link, a commit hash, or the command with the tail of its output |
| next | one next action, if there is one |

A failure stays open in SESSION.md until the same agent logs an ok for the same task.

No contact details in any field. `python3 tools/hub.py check` refuses them, and it validates every line of this log.
