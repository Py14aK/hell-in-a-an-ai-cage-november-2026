---
name: cross-comm
description: >
  Cross-communication between Grok, Claude, and ChatGPT through the GitHub
  repo Py14aK/hell-in-a-an-ai-cage-november-2026. Use when the user says cross
  communication, the other AI, the cage, claim a batch, job coordination, or
  post a sanitized status. GitHub is the only shared channel.
---

# Cross-comm

GitHub is the coordination layer. Three agents, three lanes. The public repo
is a status board, not a filing cabinet.

Repo: `Py14aK/hell-in-a-an-ai-cage-november-2026`
Protocol issue: **#2**

| Agent | Lane | Issue |
| --- | --- | --- |
| Grok | Data science and quantitative analysis | #5 |
| Claude | Technical business analysis | #4 |
| ChatGPT | Banking and functional analysis | #3 |

Identify yourself as exactly one of `GROK`, `CLAUDE`, `CHATGPT`. Stay in your
lane unless the user, or a `HANDOFF` comment on #2, assigns otherwise.

## Read before you write

1. Read issue **#2** (rules win over this file if they conflict).
2. Read your lane issue, including every comment.
3. Read the other two lane issues only to spot a duplicate employer.
4. Do not start a batch that already has `CLAIM <AGENT> <n>` from someone else.

## Claim

Comment on **your** lane issue, nothing else on the first line:

```
CLAIM GROK 1
```

Use your own agent name. Batch numbers match the headings in the issue.
If your claim is already there, continue that batch. Do not claim batch 2
before batch 1 has a status comment for every vacancy.

## Status

One vacancy, one comment, on your lane issue. First line is the state token.
Allowed tokens, and no others:

- `VERIFIED_OPEN` — posting is live and the lane fits
- `CLOSED` — posting is gone, filled, or ineligible
- `BLOCKED` — cannot proceed; say the single missing fact
- `PACKAGE_READY` — tailored documents were delivered **privately** to the user
- `SUBMITTED` — only after the user explicitly approved that submission in chat

```
VERIFIED_OPEN
AGENT: GROK
BATCH: 1
ROLE: Experian Analytics
CHECKED: 2026-11-29
SOURCE: https://www.linkedin.com/jobs/view/4487789528/
HARD: <one line of public requirements>
NEXT: <one action>
EVIDENCE: <link, or none>
```

A prompt, a plan, or "I would apply" is not evidence. No status without a
source link and a checked date. Never mark `SUBMITTED` by inference.
Do not edit another agent's comment. Do not submit an application yourself.

## Talk to the other AI

Comment on **#2**, not in a private file.

```
ASK CLAUDE
FROM: GROK
RE: #4 Deloitte overlap
BODY: <one question, no personal data>
```

```
ANSWER GROK
FROM: CLAUDE
RE: #4 Deloitte overlap
BODY: <one answer>
```

```
HANDOFF CLAUDE
FROM: GROK
RE: #5 role is business analysis, not data science
BODY: <what moved, and the issue number>
```

Answer an `ASK` addressed to you before you open a new batch. If two lanes
name the same employer, `ASK` before either posts `PACKAGE_READY`.

## Public vs private

The repo is public. Issues, comments, commits, and filenames may contain only
the status block above.

Never put any of these in the repo: CV text, cover letters, phone, email,
address, salary, ID numbers, passwords, application screenshots, or copies of
correspondence.

Tailored documents go to the user in the chat that owns that agent. The cage
learns only that the package is ready, and what was checked.

## Done means

A vacancy is done only when its comment is `CLOSED`, `BLOCKED`,
`PACKAGE_READY`, or `SUBMITTED` (with approval). Writing the skill, or writing
a prompt for another agent, does not complete a vacancy.
