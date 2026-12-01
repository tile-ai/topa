---
name: topa-round
description: Operate running topa rounds — check status, message an agent, read its progress, review its PR, stop or clean up a round. Use when the user asks about a round, its agent, its PR, or wants to stop or remove one.
---

# topa round

Run `topa` from `PATH`. State lives in `~/.topa/`:
`ledger.jsonl` (every event), `rounds/<slug>/` (brief, evidence, `round.json`,
`environment.md`), `config.toml`.

## What to run

| The user wants | Run |
| --- | --- |
| an overview | `topa round status` (`--all` includes removed rounds; the third column is a TileFoundry round's state) |
| one round's history | `topa round log <slug>` |
| what the agent is doing | `herdr agent read <pane>` (pane from status) |
| to tell the agent something | `topa round say <slug> "<text>"` |
| a new round | `topa round start <Op> [--issue <N>]` or `topa round start --issue <N>` (`--dry-run` first if unsure) |
| to review a PR until it settles | `topa round review <PR>` |
| what a review round is doing | `herdr pane read <pane>`; `rounds/<slug>/loop.json` and `attempts/` |
| a round's work as one trace | `topa round trace <slug> -o <trace>`; `topa trace clean <trace> -o <folder>` keeps the phases and measurements, and names the file by the round and its base commit |
| a round on the Live Rounds page | `topa trace publish <trace>`: it cleans the full trace and adds the result as one file to the site's `traces` branch. With write access to the site it commits and starts a deploy, and the page shows the round in about 3 minutes. Without it, it opens a pull request from the person's fork, and the round shows after the merge and the daily deploy |
| review findings to promote | `topa lessons` |
| to stop the agent, keep everything | `topa round stop <slug>` |
| to release everything | `topa round stop <slug> --rm` |
| to run a command against a TileOPs branch outside a round | `cd <worktree> && topa run <cmd>` |

## Rules

- A message to an agent is one instruction in plain text, at most 4000 characters.
  Put long material in a file in the round directory and name the file.
- The agent moves its round with `topa round transition`; do not run it for the agent.
- Change the brief templates (`src/topa/kit/round/` in this repository) for future rounds,
  never a running round's `brief.md`. To reach a running round, use `say`.
- `stop` without `--rm` stops the agent and the container (the GPU is free) and archives
  the agent's session transcripts into `rounds/<slug>/session/`. The worktree, the branch and the
  round directory stay.
- `stop --rm` also removes the container, the TileOPs worktree, the TileFoundry checkout
  and the merged branch. Ask the user before `--rm` on a round whose PR is open.
- If `rounds/<slug>/foundry.patch` exists after a stop, the round changed TileFoundry
  source, which the brief forbids. Tell the user.
- TileLang facts a round found are in its `report.md` under `## TileLang knowledge`.
  Promoting them into `src/topa/knowledge/tilelang.md` is a human decision:
  show them, do not merge them unasked.

## Review rounds

- A review round's pane runs `topa round drive`, not an agent; `say` does not reach it.
- The loop ends on its own: settled (approving a PR someone else wrote), PR closed, or a limit.
  `status` shows why in the third column. Stop the round afterwards to free its container.
- Show `## Review knowledge` candidates from `report.md`; promote them into
  `src/topa/knowledge/review.md` or a checklist only when asked.

## Reviewing a round's PR

Read `rounds/<slug>/report.md`, `provenance.json`, the PR and its comments.
`topa gate --round <slug>` rechecks the evidence. For a TileFoundry round, report the
result (`bar met` or `below bar`), the rows still behind their fastest comparator and any
row slower than main. For any round, report whether the PR resolves its issue and any
findings issue the round filed on `tile-ai/topa`.
