# Commands

| Command | Does |
| --- | --- |
| `topa setup` | check tools, build `topa:agent`, include the round SSH entries |
| `topa config [--default]` | print the settings in effect / print a default `config.toml` |
| `topa hunt [--cached]` | the newest Perf Tracker queue, with each op's rows and rounds |
| `topa round start <Op> [--issue <N>]` | start a perf round on an op of the queue, or a new-op round on a spec-only op |
| `topa round start --issue <N>` | start a perf, new-op, extend or general round on a TileOPs issue and assign it to you |
| `topa round transition <state> --reason "..."` | move a TileFoundry round along its state graph (run by the agent) |
| `topa round measure "<title>" [--base]` | time the round's benchmark nodes on HEAD or the base, record the cases in `measures.jsonl` and print their DRAM floors (run by the agent) |
| `topa round trace <slug> [-o <file>]` | the round's phases, TileFoundry analyses, measurements and session as one full trace; a round's trace holds one op |
| `topa trace clean <trace> [-o <file or folder>]` | the published trace of a full trace: its phases and measurements, with the session counted, for the perf dashboard; a folder takes it as `<round>-<base commit, 9 characters>.json` |
| `topa trace publish <trace>` | put a full trace's round on the [Live Rounds](https://tile-ai.github.io/TileOPs.github.io/live/) page: clean the trace and add the published trace as one file to the `traces` branch of `tile-ai/TileOPs.github.io`; a round that is there already is replaced. A person who can write to that repository commits the file and starts a deploy of the site. A person who cannot gets a pull request from their fork, which a maintainer merges; the command says how to make the fork when there is none |
| `topa round say <slug> "..."` | message the round's agent |
| `topa round status` | every round, its state, its agent and its PR |
| `topa round log [<slug>]` | ledger events |
| `topa round stop <slug> [--rm]` | stop, archive, release |
| `topa gate` / `topa pr [--reviewed]` | check the evidence / open the PR (run by the agent; a TileFoundry round must be in state PR) |
| `topa review <PR>` | review a PR once and post a COMMENT review; a second run on the same head rechecks the last findings |
| `topa round review <PR> [--dry-run]` | start a review round: review the PR again on each change until it settles, approving a PR someone else wrote |
| `topa round drive <slug>` | drive a review round |
| `topa lessons` | the knowledge entries ready to become checklist rows, and every finding a review round saw fixed |
| `topa run <cmd>` | one command against a TileOPs worktree in a throwaway container |
