#!/usr/bin/env python3
"""Offline structural and context regression checks for the shadow pilot."""
from pathlib import Path
import os
import re
import subprocess
import textwrap

ROOT = Path(__file__).parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
PUSH = WORKFLOWS / "shadow-pilot-push.yml"
PR = WORKFLOWS / "shadow-pilot-pr.yml"
OLD = WORKFLOWS / "shadow-pilot.yml"
assert PUSH.exists() and PR.exists() and not OLD.exists(), "expected split workflows and no overlapping old workflow"

def extract(path):
    source = path.read_text()
    jobs = re.findall(r"(?m)^  ([\w-]+):\s*$", source[source.index("jobs:"):])
    assert len(jobs) == 1, f"{path.name}: expected exactly one job, got {jobs}"
    assert re.search(r"(?m)^    if:", source) is None, f"{path.name}: job must be unconditional"
    assert not re.search(r"(?m)^\s+- uses:", source), f"{path.name}: actions are forbidden"
    assert not re.search(r"(?im)^\s+(?:secrets|environment|services):", source), f"{path.name}: privileged feature found"
    policies = re.findall(r"bash -s <<'POLICY'\n(.*?)\n\s+POLICY", source, re.S)
    assert len(policies) == 1, f"{path.name}: expected one policy"
    return source, jobs[0], textwrap.dedent(policies[0])

push_src, push_job, push_policy = extract(PUSH)
pr_src, pr_job, pr_policy = extract(PR)
assert push_job == "shadow-pilot-push" and "name: Shadow pilot push required check" in push_src
assert pr_job == "shadow-pilot-pr" and "name: Shadow pilot PR required check" in pr_src
assert "push:\n    branches: [shadow-pilot/head]" in push_src
assert "pull_request:\n    branches: [shadow-pilot/base]" in pr_src
assert "pull_request:" not in push_src and "push:" not in pr_src
for src in (push_src, pr_src):
    assert "contents: read" in src
    assert not re.search(r"(?i)\b(?:checkout|curl|wget|ssh|npm|composer|deploy)\b", src)

repo = "example-org/lidotelemetry"
push = {"EVENT_NAME": "push", "REF": "refs/heads/shadow-pilot/head", "REPOSITORY": repo, "EVENT_REPOSITORY": repo}
pr = {
    "EVENT_NAME": "pull_request", "REF": "refs/pull/17/merge", "REPOSITORY": repo,
    "BASE_REF": "shadow-pilot/base", "HEAD_REF": "shadow-pilot/head", "PR_NUMBER": "17",
    "PR_BASE_REF": "shadow-pilot/base", "PR_HEAD_REF": "shadow-pilot/head",
    "PR_BASE_REPOSITORY": repo, "PR_HEAD_REPOSITORY": repo,
}

def accepted(policy, env):
    result = subprocess.run(["bash", "-s"], input=policy, text=True,
                            env={**os.environ, **env}, capture_output=True)
    return result.returncode == 0

cases = [
    ("push accepts exact push", push_policy, push, True),
    ("push rejects PR event", push_policy, pr, False),
    ("push rejects wrong ref", push_policy, {**push, "REF": "refs/heads/main"}, False),
    ("push rejects missing repository", push_policy, {**push, "REPOSITORY": ""}, False),
    ("push rejects malformed repository", push_policy, {**push, "REPOSITORY": "org/repo/extra"}, False),
    ("push rejects mismatched event repository", push_policy, {**push, "EVENT_REPOSITORY": "other/lidotelemetry"}, False),
    ("push rejects missing event repository", push_policy, {**push, "EVENT_REPOSITORY": ""}, False),
    ("push rejects unsupported event", push_policy, {**push, "EVENT_NAME": "workflow_dispatch"}, False),
    ("PR accepts exact same-repository PR", pr_policy, pr, True),
    ("PR rejects push event", pr_policy, push, False),
    ("PR rejects wrong ref", pr_policy, {**pr, "REF": "refs/heads/shadow-pilot/head"}, False),
    ("PR rejects missing repository", pr_policy, {**pr, "REPOSITORY": ""}, False),
    ("PR rejects malformed repository", pr_policy, {**pr, "REPOSITORY": "org/repo/extra"}, False),
    ("PR rejects invalid number", pr_policy, {**pr, "PR_NUMBER": "17x"}, False),
    ("PR rejects mismatched merge number", pr_policy, {**pr, "REF": "refs/pull/18/merge"}, False),
    ("PR rejects wrong context head", pr_policy, {**pr, "HEAD_REF": "shadow-pilot/other"}, False),
    ("PR rejects wrong payload head", pr_policy, {**pr, "PR_HEAD_REF": "shadow-pilot/other"}, False),
    ("PR rejects wrong context base", pr_policy, {**pr, "BASE_REF": "main"}, False),
    ("PR rejects wrong payload base", pr_policy, {**pr, "PR_BASE_REF": "main"}, False),
    ("PR rejects original wrong-head regression", pr_policy, {**pr, "HEAD_REF": "shadow-pilot/other", "PR_HEAD_REF": "shadow-pilot/other"}, False),
    ("PR rejects fork head repository", pr_policy, {**pr, "PR_HEAD_REPOSITORY": "fork/lidotelemetry"}, False),
    ("PR rejects wrong base repository", pr_policy, {**pr, "PR_BASE_REPOSITORY": "other/lidotelemetry"}, False),
    ("PR rejects missing head repository", pr_policy, {**pr, "PR_HEAD_REPOSITORY": ""}, False),
    ("PR rejects absent PR number", pr_policy, {**pr, "PR_NUMBER": ""}, False),
]
failures = []
for name, policy, env, expected in cases:
    result = accepted(policy, env)
    print(f"{'PASS' if result is expected else 'FAIL'} {name}")
    if result is not expected:
        failures.append(name)
if failures:
    raise SystemExit(f"{len(failures)} failures: {failures}")
print(f"{len(cases)} context cases passed")
