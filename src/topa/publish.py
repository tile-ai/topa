"""`topa trace publish`: put a round's trace on the Live Rounds page of the TileOPs site.

The page's data is the `traces` branch of the site's repository, which holds one published trace
for each round under `rounds/`. To publish is to clean the full trace and commit the result there
as one file. A deploy of the site collects the files into the page, so publishing starts one.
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


def publish(full: Any) -> list[str]:
    """Clean the full trace *full*, commit it to the site's `traces` branch and start a deploy; what was done.

    Only the cleaned trace leaves the machine: the full trace holds the agent's session. A round that
    is on the branch already is replaced.
    """
    published = trace.clean(full)
    if not published["base_commit"]:
        raise SystemExit(f"the trace of {published['round']} has no base commit, so the page has no name for it")
    name = trace.published_name(published)
    path = f"repos/{SITE}/contents/rounds/{name}"
    try:
        sha = sh.run(["gh", "api", f"{path}?ref={BRANCH}", "--jq", ".sha"])
    except sh.CommandError as error:
        if "HTTP 404" not in error.output:
            raise SystemExit(f"reading rounds/{name} on {SITE} failed: {error.output.strip()}") from None
        sha = None
    text = json.dumps(published, indent=2, ensure_ascii=False) + "\n"
    body = {"message": f"{'Update' if sha else 'Add'} {name.removesuffix('.json')}", "branch": BRANCH,
            "content": base64.b64encode(text.encode()).decode(), **({"sha": sha} if sha else {})}
    # The body goes in on stdin: a trace of many measurements is too long for one argument.
    url = sh.run(["gh", "api", "-X", "PUT", path, "--input", "-", "--jq", ".content.html_url"], input=json.dumps(body))
    start = ["gh", "workflow", "run", DEPLOY, "--repo", SITE]
    deploy = (f"a deploy of the site started; the round shows on {PAGE} in about 3 minutes" if sh.ok(start) else
              f"no deploy started; the round shows after the daily deploy, or after `{' '.join(start)}`")
    return [f"{'replaced' if sha else 'added'} {url}", deploy]
