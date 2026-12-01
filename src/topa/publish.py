"""`topa trace publish`: put a round's trace on the Live Rounds page of the TileOPs site.

The page's data is the `traces` branch of the site's repository, which holds one published trace
for each round under `rounds/`. To publish is to clean the full trace and add the result there as
one file. A deploy of the site collects the files into the page.

A person who can write to the site's repository commits the file and starts a deploy. A person who
cannot commits it to a branch of their fork and opens a pull request; the round shows after a
maintainer merges it and the site's daily deploy runs.
"""

from __future__ import annotations

import base64
import json
from typing import Any

from topa import sh, trace

SITE = "tile-ai/TileOPs.github.io"
BRANCH = "traces"
DEPLOY = "render-benchmarks.yml"
PAGE = "https://tile-ai.github.io/TileOPs.github.io/live/"


def _api(*args: str, body: dict[str, Any] | None = None) -> str:
    """`gh api` with *args*; *body* goes in on stdin, since a trace of many measurements is too long for one argument."""
    if body is None:
        return sh.run(["gh", "api", *args])
    return sh.run(["gh", "api", *args, "--input", "-"], input=json.dumps(body))


def _missing(error: sh.CommandError) -> bool:
    return "HTTP 404" in error.output


def publish(full: Any) -> list[str]:
    """Clean the full trace *full* and put it on the site's `traces` branch; what was done.

    Only the cleaned trace leaves the machine: the full trace holds the agent's session. A round that
    is on the branch already is replaced.
    """
    published = trace.clean(full)
    if not published["base_commit"]:
        raise SystemExit(f"the trace of {published['round']} has no base commit, so the page has no name for it")
    name = trace.published_name(published)
    path = f"rounds/{name}"
    try:
        sha = _api(f"repos/{SITE}/contents/{path}?ref={BRANCH}", "--jq", ".sha")
    except sh.CommandError as error:
        if not _missing(error):
            raise SystemExit(f"reading {path} on {SITE} failed: {error.output.strip()}") from None
        sha = None
    text = json.dumps(published, indent=2, ensure_ascii=False) + "\n"
    file = {"message": f"{'Update' if sha else 'Add'} {name.removesuffix('.json')}",
            "content": base64.b64encode(text.encode()).decode(), **({"sha": sha} if sha else {})}
    if _api(f"repos/{SITE}", "--jq", ".permissions.push") != "true":
        return _propose(published, name, path, file)
    url = _api("-X", "PUT", f"repos/{SITE}/contents/{path}", "--jq", ".content.html_url", body={**file, "branch": BRANCH})
    start = ["gh", "workflow", "run", DEPLOY, "--repo", SITE]
    deploy = (f"a deploy of the site started; the round shows on {PAGE} in about 3 minutes" if sh.ok(start) else
              f"no deploy started; the round shows after the daily deploy, or after `{' '.join(start)}`")
    return [f"{'replaced' if sha else 'added'} {url}", deploy]


def _propose(published: dict[str, Any], name: str, path: str, file: dict[str, Any]) -> list[str]:
    """Commit *file* to a branch of the person's fork of the site, and open a pull request for it on `traces`."""
    login = sh.gh_login()
    fork = f"{login}/{SITE.split('/')[1]}"
    try:
        parent = _api(f"repos/{fork}", "--jq", ".parent.full_name")
    except sh.CommandError as error:
        if not _missing(error):
            raise SystemExit(f"reading {fork} failed: {error.output.strip()}") from None
        parent = ""
    if parent != SITE:
        raise SystemExit(f"{login} cannot write to {SITE}, and {fork} is not a fork of it. Make the fork:\n"
                         f"  gh repo fork {SITE} --clone=false\n"
                         "Then run this command again; it opens a pull request from the fork.")
    # The fork's branch starts at the site's `traces`. A fork can name every commit of the site,
    # so this works also when the fork holds only `main`. A branch left by an earlier run is moved.
    head = _api(f"repos/{SITE}/git/ref/heads/{BRANCH}", "--jq", ".object.sha")
    branch = f"publish/{name.removesuffix('.json')}"
    try:
        _api("-X", "POST", f"repos/{fork}/git/refs", body={"ref": f"refs/heads/{branch}", "sha": head})
    except sh.CommandError as error:
        if "HTTP 422" not in error.output:
            raise SystemExit(f"making the branch {branch} on {fork} failed: {error.output.strip()}") from None
        _api("-X", "PATCH", f"repos/{fork}/git/refs/heads/{branch}", body={"sha": head, "force": True})
    _api("-X", "PUT", f"repos/{fork}/contents/{path}", "--jq", ".content.html_url", body={**file, "branch": branch})
    url = _api(f"repos/{SITE}/pulls?state=open&head={login}:{branch}", "--jq", ".[0].html_url // \"\"")
    done = "updated"
    if not url:
        done = "opened"
        url = _api("-X", "POST", f"repos/{SITE}/pulls", "--jq", ".html_url", body={
            "title": file["message"], "head": f"{login}:{branch}", "base": BRANCH,
            "body": f"`topa trace publish` made this pull request, since {login} cannot write to this repository.\n\n"
                    f"It adds `{path}`: round `{published['round']}` of `{published['op']}`, "
                    f"from base commit `{published['base_commit'][:9]}`."})
    return [f"{done} {url}", f"when a maintainer merges it, the round shows on {PAGE} after the site's daily deploy"]
