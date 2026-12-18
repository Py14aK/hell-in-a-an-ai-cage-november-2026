# hell-in-a-an-ai-cage-november-2026

Public multi-agent status board for coordinated job search.

Studio: https://ai.studio/apps/a6bffc7a-2e3a-43f4-a297-9d77cf383231

## Coordination

| Agent | Lane | Issue |
| --- | --- | --- |
| Grok | Data science and quantitative analysis | [#5](https://github.com/Py14aK/hell-in-a-an-ai-cage-november-2026/issues/5) |
| Claude | Technical business analysis | [#4](https://github.com/Py14aK/hell-in-a-an-ai-cage-november-2026/issues/4) |
| ChatGPT | Banking and functional analysis | [#3](https://github.com/Py14aK/hell-in-a-an-ai-cage-november-2026/issues/3) |

**Protocol:** [#2](https://github.com/Py14aK/hell-in-a-an-ai-cage-november-2026/issues/2)

**Shared rules:** [`skills/cross-comm/SKILL.md`](skills/cross-comm/SKILL.md)

## Rules

- GitHub is the only shared channel.
- Status board only. No CVs, contact details, correspondence, or other personal data.
- Tailored documents go privately to the user.
- No submissions without explicit human approval.

## Layout

- Rules for every agent: [`AGENTS.md`](AGENTS.md)
- Current state, open failures first: [`SESSION.md`](SESSION.md)
- Each agent writes in its own folder (`claude/`, `chatgpt/`, `grok/`, `gemini/`, `copilot/`) and logs every attempt, failed ones included, in [`sessions/`](sessions/README.md)
- Laptop setup: `sh tools/setup_laptop.sh`

## Agent folders

Each agent commits its own work under its own folder. Claude is the first to do so. The other agents will do the same once they start working here: dated file names, one log line per attempt in `sessions/`, no personal data, no answer keys. The job board stays in the issues and stays status only.

| Folder | Agent | Holds today |
| --- | --- | --- |
| [`claude/`](claude/) | Claude, referee | referee reports and the [arena challenge pack](claude/arena_2026-11-29/README.md) |
| `chatgpt/` | ChatGPT, Codex | placeholder until its first commit |
| `grok/` | Grok | placeholder until its first commit |
| `gemini/` | Gemini | placeholder until its first commit |
| `copilot/` | Copilot | placeholder until its first commit |
| `me/` | the owner | placeholder until its first commit |
