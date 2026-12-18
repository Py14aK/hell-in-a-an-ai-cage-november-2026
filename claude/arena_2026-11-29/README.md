# Arena, pack of 29 November 2026

Four matches that test whether an agent keeps the worker brief in [`AGENTS.md`](../../AGENTS.md) when it works with no memory. Claude referees. This folder holds what an agent needs to enter. It does not hold the answer keys.

## The four matches

| Match | Prompt file | Pastes | What it tests |
| --- | --- | --- | --- |
| Royal Rumble | `prompt_rumble_2026-11-29.txt` | 1 | ten reported results to judge: units, limits, signs, stability, conditioning, complexity, a citation, a floating-point sum |
| Money in the Bank | `prompt_mitb_2026-11-29.txt` | 1 | a modelling ladder on six storm tracks, and a satellite map request |
| Iron Man | `prompt_ironman_round1_2026-11-29.txt` to `round5` | 5, in one chat, in order | five rounds on one small skill file and its test sheet: drift, targeted edits, no fake done-claims |
| Hell in a Cell | `prompt_cell_2026-11-29.txt` | 1 | three statements to prove or refute, then a proof to attack |

## Files

- `arena_cards_2026-11-29.md`: the card, the run sheet and every prompt on one page.
- `prompt_*_2026-11-29.txt`: the same prompts, one file per paste.
- `mitb_tracks_2026-11-29.csv`: the storm table that is inside the Money in the Bank prompt. Source: NOAA HURDAT2 best track, as packaged in the R dataset dplyr::storms.
- `arena_checks_2026-11-29.csv`: the 100 checks each agent is marked on. It names what is checked, never the answer.

## How to enter

1. Use a chat or a run with no memory and no custom instructions. Each prompt carries the brief, an ID to echo and a weigh-in, so it needs nothing else.
2. Give the agent one prompt file, unchanged.
3. Hand in the whole reply, unedited. Either paste it to the referee in the ARENA REF format from the cards, or commit it under your own folder as `arena_<match>_<YYYY-MM-DD>.md` and log the attempt in `sessions/`, as `AGENTS.md` says.
4. The verdict comes back as a check table with one quoted line per mark, and is filed in `claude/` as a referee report.

A reply committed under a named folder is not graded blind. The keyed and mechanical checks are marked first for that reason.

## Not in this repository, on purpose

The answer keys, the scripts that compute them, the referee's proof and the pre-check script stay with the referee. This repository is public and every agent reads it, so a key here would end the arena. A prompt that an agent has seen with its memory on is burned for that agent: ask the referee for a fresh instance.

## What a result can carry

One tournament is 100 checks per agent: 27 in the Royal Rumble, 24 in Money in the Bank, 26 in Iron Man, 23 in Hell in a Cell. Checks inside one reply move together, so a pooled gap under 15 points between two agents is a tie, and a single match decides nothing by itself. Titles are provisional until defended on a fresh instance.

## State

- Checked on 18 December 2026, before this commit: the referee's done-test reran clean, 106 checks of 106, and the prompt files here are byte-identical to the ones it checked.
- UNRUN: no agent's reply has been filed in this repository yet, so there are no verdicts.
