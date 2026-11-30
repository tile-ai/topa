# Layout

## Repository

- `src/topa/kit/round/brief.md` is the round contract shared by every round.
  `perf/`, `new-op/`, `extend/` and `general/` each hold the `brief.md` stages of their kind.
- `foundry/brief.md` holds the TileFoundry text the perf, new-op and extend briefs share, in parts
  that fill their `{{FOUNDRY_<NAME>}}` placeholders, the states among them.
- `round start` joins the shared brief with the round's kind and fills the placeholders;
  an unfilled one is an error.
- The agent fills in the PR text:
  - `<kind>/pr-template.md`: the title and a Summary-only body;
  - `pr-comments.md`: one comment per section. `general/` has Test Plan alone;
    `foundry/pr-comments.md` adds the four evidence comments for the TileFoundry kinds; a
    new-op or extend round's copy drops the `main (us)` column of its results table.
- `src/topa/knowledge/tilelang.md` holds TileLang and ptxas facts that earlier rounds
  confirmed. Rounds read it. People add to it from round reports.
- `src/topa/knowledge/review.md` holds recurring review findings, promoted by people from
  review rounds' reports.
- `src/topa/kit/review/review.md` is how a review reads the inputs and writes the findings.
- `src/topa/kit/review/checklists/` holds what a review checks beyond TileOPs's own docs and CI.
  A review loads the ones the changed paths need. A round applies them in its
  final review, before its PR opens.
- `src/topa/kit/container/` holds the agent image: the TileOPs runner image plus sshd, and
  `topa-bench`, which every container mounts at `/usr/local/bin/`.
- `src/topa/kit/stage.py` runs in the agent image, once per image and dependency list. It stages, for offline
  install, the wheels TileFoundry needs beyond the runner and the build backends of
  TileFoundry and TileOPs.
- `src/topa/schema.py` defines the formats of a measurement record and of a trace; topa reads and writes
  them only through it. `src/topa/schemas/` holds the published trace's format as JSON Schema for a reader
  outside topa; `python -m topa.schema` writes the file from the classes after a change.
- `src/topa/gate.py` is the evidence gate that runs before a PR. Its checks also guard the
  edges of the state graph in `src/topa/states.py`.
- `src/topa/wiki.py` reads the Perf Tracker page that `scripts/perf_tracker.py` in
  tile-ai/TileOPs writes. Change both together.
- `.claude/skills/topa-hunt`, `topa-round` and `topa-review` drive these commands when you
  work in this repository.

## On the machine

```text
~/.topa/
  config.toml                  settings
  ledger.jsonl                 every event of every round; never rewritten
  claim.lock                   held while a round claims its op
  locks/gpu-<N>.lock           held by `topa-bench` while it times on card N
  rounds/<slug>/               the round's output; topa never deletes it
    measures.jsonl             one line per `topa round measure`: its commit, title and cases
    evidence/measure/          the benchmark XML of each measurement
    work/measure/<commit>/     the snapshot a measurement timed
  reviews/<owner>/<repo>/<PR>/  a PR reviewed once: its inputs, worktree/ at the PR head,
                               posted.json (the last findings posted, with their head and base)
                               and pending.json while a review is being posted
  rounds/review-<PR>-r<k>/     a review round: loop.json (attempts, deadlines, the attempt
                               being posted), attempts/<n>/ (inputs, findings.json,
                               result.json), report.md with `## Review knowledge`
  cache/                       rebuilt on demand; safe to delete when no round runs
    wiki/                      the TileOPs wiki clone that holds the Perf Tracker
    stage/<key>/               wheels and build backends a round installs beyond the runner
    tilelang/  triton/         kernel compile caches, shared by all rounds
  checkouts/tilefoundry/<slug>/  the round's TileFoundry checkout
  ssh/<slug>/  ssh-config/     the round's SSH key and host entry
<worktree_root>/tileops-<slug>/  the round's TileOPs worktree, on its own branch
```

What each step keeps:

| | running | `stop` | `stop --rm` |
| --- | --- | --- | --- |
| `rounds/<slug>/`: brief, `work/`, `evidence/`, `report.md`, PR text | yes | yes, plus `session/` (transcripts) and `foundry.patch` if TileFoundry changed | yes |
| TileOPs worktree and branch | yes | yes | removed; the branch only if merged |
| TileFoundry checkout, SSH key and entry | yes | yes | removed |
| container and its GPU | running | stopped; GPU free | removed |
| herdr pane and agent | running | closed | closed |

The PR lives on TileOPs, and the findings issue on `tile-ai/topa`.
