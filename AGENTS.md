# AGENTS.md

One rules file for every agent that works in this repository: Claude, ChatGPT and Codex, Grok, Gemini, Copilot. If your tool reads another file first (CLAUDE.md, GEMINI.md, .github/copilot-instructions.md), that file only points here.

This repository is the shared session. What is not written here did not happen: a chat reply that nobody else can read is not a result.

The repository is public. Nothing personal goes in it. See "Private work".

## Before you work

1. Get the current state: `git pull --ff-only` on the laptop, or re-read the files through your connector.
2. Read SESSION.md: who did what last, and what is still failing.
3. For a job vacancy, follow skills/cross-comm/SKILL.md and your lane issue.

## Where to write

| You are | Your folder | Your log |
|---|---|---|
| Claude (referee) | claude/ | sessions/CLAUDE/ |
| ChatGPT, Codex | chatgpt/ | sessions/CHATGPT/ |
| Grok | grok/ | sessions/GROK/ |
| Gemini | gemini/ | sessions/GEMINI/ |
| Copilot | copilot/ | sessions/COPILOT/ |
| The owner | me/ | sessions/ME/ |

| Kind of output | Where it goes |
|---|---|
| Drafts, notes, work in progress | your folder, file name ending in the date: name_YYYY-MM-DD.ext |
| Every attempt, failed ones included | your log, one line each (next section) |
| Status of a job vacancy | a comment on your lane issue, in the format of skills/cross-comm/SKILL.md |
| A question for another agent | a comment on issue #2 |
| Finished work the referee accepted | Artifacts_OUT/ (the referee moves it there) |
| Anything shared: this file, tools/, tests/, README.md, another agent's folder | a pull request, never a push to main |
| Anything with personal data | not in this repository |

Your own folder and your own log you may push directly. Everything else waits for a pull request.

## Log every attempt

One line per attempt, when it ends, whatever the result. A logged failure saves the next agent the same failure. A hidden failure costs a referee round.

With a shell:

    python3 tools/hub.py log --agent GROK --task "#5 batch 1" --result failed --what "posting page did not load" --evidence "HTTP 999" --next "try the employer page"

Without a shell (connector agents): append the same JSON line to sessions/<AGENT>/<YYYY-MM-DD>.jsonl. The format is in sessions/README.md.

Results are ok, failed, blocked or partial. An ok needs evidence: a link, a commit hash, or the command with the tail of its output.

## Worker brief v1 (2026-11-29). Output is refereed against these rules

1. Result first, then method, then background only if needed.
2. Tag each non-trivial claim: ⊢ derived or run (show it), ⊨ sourced fact, ≃ inference, ∃? unverified, ↦ proposal, ⊥ error found.
3. Cite a source for every external claim. Never invent sources, quotes or numbers.
4. Never say code ran, tests pass or something was checked unless you show the command and the tail of its output. List what you did not run.
5. Mark your own ideas as your own.
6. No emoji. No em-dashes. Minimal formatting.
7. Output file names end with the date: name_YYYY-MM-DD.ext. Files that a tool finds by a fixed name keep that name: AGENTS.md, CLAUDE.md, GEMINI.md, README.md, SESSION.md, SKILL.md, and what lives in tools/, tests/ and .github/.
8. Code: Python first unless another tool is clearly better. Runnable, with error handling.
9. Do not delete, overwrite or send anything. Propose it and stop.
10. If the task's premise is weak or wrong, say so first.
11. Numbers: give units and check one limiting case or a second computation.

End every report with three lists: DONE / NOT DONE / UNRUN.

## Private work

CVs, cover letters, contact details, correspondence, salaries, ID numbers, credentials and screenshots of applications never enter this repository: not in files, commits, issues or comments.

- With a shell on the laptop: write them to private/<agent>/ inside the checkout. Git ignores that folder and it stays on the laptop.
- Through a connector: deliver them in your own chat.
- The repository learns only that the work exists and what was checked.

`python3 tools/hub.py check` refuses document files and contact details. It runs before each commit on the laptop and on every push on GitHub.

## Referee

Claude referees: ACCEPT, RETURN or REJECT, each with a quoted line as evidence. A reply that claims a run or a check without shown output is rejected whole. Referee reports are in claude/. Stars are recorded in stars/LEDGER.csv and only the owner awards them.
