# Every PR

Apply to every TileOPs PR. Rules TileOPs documents or checks in CI are cited, not restated.

## Where the rules live

| Rule | Source |
| --- | --- |
| the design doc each area is reviewed against | `CONTRIBUTING.md` § Design first |
| title, branch and issue names | `CONTRIBUTING.md` § Naming, CI job `validate-pr-title` |
| code rules a reader applies | `docs/code-style.md` |
| public API compatibility | `docs/stability.md` § Compatibility, `scripts/ci/check_api_compat.py` in CI job `compile-contract-gate` |
| lint, format, secrets, manifest validation | `.pre-commit-config.yaml` and the `Preflight Checks` workflow |

- Do not comment on what a CI check of the PR reports.
- Cite the source row when a finding breaks a rule from this table.
- Name the failing criterion in the comment.

## External PRs

Apply when `association` in `pr.json` is not `OWNER`, `MEMBER` or `COLLABORATOR`.

- Comment only on correctness faults the diff introduces.
- Put a fault the base branch already has, or a missing test, in the summary as a maintainer follow-up.
- Open the summary with `Approve.` when no comment remains.

## Correctness

| Criterion | Pass | Fail |
| --- | --- | --- |
| Oracle | When an expected value is added or changed: it comes from `ref_program`, PyTorch, NumPy or a closed form | it is a literal computed elsewhere |
| Reachable | each added function, branch or schedule runs on some call of a public op, a benchmark or a script | it runs only from a test, or never |
| Tested | a test reaches each added path on an input where a fault there changes the asserted output | no test does |
| Coverage kept | When a case is removed: every path, dtype and boundary still in the code stays reached by some case | one loses its last case |
| Refusal gap | When the architectures or inputs an implementation serves change: each input in the signature that every implementation now refuses has one test asserting the refusal | no test asserts it (`docs/design/testing.md` § Tests) |

## Code

| Criterion | Pass | Fail |
| --- | --- | --- |
| One copy | When five or more statements, or a call of ten or more arguments, are added: no copy differing only in names and literals exists elsewhere | a copy is added instead of a shared helper, `@T.macro` or argument tuple; cite both |
| Existing helper | When a helper, macro or constant below the `One copy` size is added: no existing one with the same contract is importable at that site | one is; cite it |
| Single use | When an internal helper, parameter or flag is added: calls in the repository need it and together use each option it offers | no call needs it, or an option is never used |
| Short helper | When an internal helper of three or fewer statements is added: more than two sites call it, or its call sites must agree on the value it computes | two or fewer sites call it and none must agree with another; inline it at its call sites |
| Inlined agreement | When an internal helper or module-level constant is removed or inlined: each value its former call sites must agree on keeps one definition | two sites now hold literals that must change together; cite both |
| Scope | When a module-level constant is added, or its value or its readers change: more than one function reads it, and its comment names the value they agree on (`docs/code-style.md`) | one function reads it; move it to a local of that function |
| Positional order | When a parameter is added to an existing function: it is last or keyword-only | it shifts an existing positional parameter |
| Reason in comments | When a comment or docstring is added or changed: it carries no measured number, date, attempt history or unresolved cause, and beside a chosen value it says why the value holds | it carries one of them, or a chosen value has no reason |
| Docstring scope | When a docstring is added or changed: it states what the code takes, returns or raises, the contract a caller relies on, and why a choice holds | a sentence restates the code, or narrates the current schedule, tuning or implementation steps |
| Reason kept | When a comment or docstring is removed or shortened: each sentence saying why a chosen value or instruction holds stays beside that value | a reason is removed while its value stays; quote it from the base |

## PR body

- Check each claim in `## Summary` against the diff.
- Check that `## Summary` names each change to what an existing call returns, raises or times.
- Apply the `FIXME(staged-rollout)` rule of `docs/code-style.md` to each `xfail`, `skip` or loosened assertion the diff adds.

## Adding a row

This section is for checklist maintainers; it is not a criterion for reviewing a PR. A row
joins a checklist only when the fault it catches:

- recurred in the review of more than one PR;
- is caught by no existing row, documented rule or CI check;
- is decidable by reading the diff and the code it touches or calls, under a `When`
  condition, with a pass and a fail;
- leaves legitimate code passing;
- is named in general terms, with no PR, file or kernel of its own.
