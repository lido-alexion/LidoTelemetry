#!/usr/bin/env python3
"""Run positive and negative context fixtures through the workflow's exact shell policy."""
from pathlib import Path
import re
import subprocess
import textwrap

workflow = Path(__file__).parents[1] / "workflows" / "shadow-pilot.yml"
contents = workflow.read_text()
match = re.search(r"bash -s <<'POLICY'\n(.*?)\n\s+POLICY", contents, re.S)
if not match:
    raise SystemExit("could not find embedded policy in shadow-pilot workflow")
policy = textwrap.dedent(match.group(1))
repo = "example-org/lidotelemetry"
push = {"EVENT_NAME": "push", "REF": "refs/heads/shadow-pilot/head", "REPOSITORY": repo}
pr = {
    "EVENT_NAME": "pull_request", "REF": "refs/pull/17/merge", "REPOSITORY": repo,
    "BASE_REF": "shadow-pilot/base", "HEAD_REF": "shadow-pilot/head", "PR_NUMBER": "17",
    "PR_BASE_REF": "shadow-pilot/base", "PR_HEAD_REF": "shadow-pilot/head",
    "PR_BASE_REPOSITORY": repo, "PR_HEAD_REPOSITORY": repo,
}
cases = [
    ("exact head push", push, True),
    ("intended same-repository PR", pr, True),
    ("wrong PR head with intended base (QA regression)", {**pr, "HEAD_REF": "shadow-pilot/other", "PR_HEAD_REF": "shadow-pilot/other"}, False),
    ("wrong PR base", {**pr, "BASE_REF": "main", "PR_BASE_REF": "main"}, False),
    ("fork head repository", {**pr, "PR_HEAD_REPOSITORY": "contributor/lidotelemetry"}, False),
    ("wrong base repository identity", {**pr, "PR_BASE_REPOSITORY": "other/lidotelemetry"}, False),
    ("non-PR event with PR-like refs", {**pr, "EVENT_NAME": "push"}, False),
    ("forged PR merge ref", {**pr, "REF": "refs/heads/shadow-pilot/head"}, False),
    ("missing PR number", {**pr, "PR_NUMBER": ""}, False),
    ("wrong push ref", {**push, "REF": "refs/heads/main"}, False),
    ("unsupported event", {**push, "EVENT_NAME": "workflow_dispatch"}, False),
]
failed = False
for name, env, expected in cases:
    result = subprocess.run(["bash", "-s"], input=policy, text=True, env={**__import__("os").environ, **env}, capture_output=True)
    accepted = result.returncode == 0
    ok = accepted is expected
    print(f"{'PASS' if ok else 'FAIL'} {name}: {'accepted' if accepted else 'rejected'} (expected {'accept' if expected else 'reject'})")
    if not ok:
        print((result.stdout + result.stderr).strip())
        failed = True
if failed:
    raise SystemExit(1)
