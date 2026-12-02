# LidoTelemetry shadow-pilot candidate

Local review artifact only. Nothing in this candidate has been pushed, dispatched, published, or run in GitHub Actions. The independent QA rejection was correct: the previous PR predicate checked only `github.base_ref`, so any PR head targeting `shadow-pilot/base` could pass. The intended head/base PR also passed that old predicate; the reproducible defect was its wrong-head false success.

## Candidate scope

Candidate files are this note, `.github/workflows/shadow-pilot.yml`, and `.github/shadow-pilot/test-context.py`. The workflow has only `push` on `shadow-pilot/head` and `pull_request` on `shadow-pilot/base`; it has no dispatch, schedule, tag, or workflow-run trigger. It performs no checkout, action invocation, dependency install, network call, secret access, live-data access, or deployment. Permissions are `contents: read`.

The runtime policy checks the actual Actions event environment. Push eligibility requires event `push` and `refs/heads/shadow-pilot/head`. PR eligibility requires event `pull_request`, a numeric PR number, matching `refs/pull/<number>/merge`, matching exact base and head refs from both the Actions context and event payload, and both event base/head repository full names equal to `github.repository`. This rejects fork PRs and any inconsistent or missing identity. Every other event and context fails closed. Trigger filters limit which events start the workflow; the runtime policy independently validates the event that did start it.

## CI attribution

Workflow display name: **LidoTelemetry Shadow Pilot (read-only)**. Job/check display name: **Shadow pilot trigger policy**. Job key: `shadow-pilot-read-only`. For a required status check, identify the check as the job check **Shadow pilot trigger policy** produced by workflow **LidoTelemetry Shadow Pilot (read-only)**, and verify that exact check in a disposable isolated trial before configuring any rule. Do not rely on the job key alone as a GitHub status-check context or assume a separately named reviewer/check already exists.

## Local regression evidence

Run `python3 .github/shadow-pilot/test-context.py`. This extracts and executes the exact embedded shell policy from the workflow with realistic environment variables. Positive fixtures: exact head push; intended same-repository PR. Negative fixtures: wrong PR head to intended base (the QA regression); wrong base; fork head repository; wrong base repository; push event carrying PR-like refs; forged PR merge ref; missing PR number; wrong push ref; unsupported event. All 11 fixtures must pass their expected outcome. No GitHub event was created to collect this evidence.

## Existing trigger/deploy audit (checkout only)

`.github/workflows/ci.yml` listens on pushes to `main`/`master` and PRs targeting `main`/`master`. `.github/workflows/deploy-production.yml` listens on pushes and PRs targeting `main`, plus `workflow_dispatch`. Its verify job runs for those events; packaging is skipped for PRs; deploy depends on packaging, while production deployment uses configured SSH credentials and remote commands. The proposed shadow refs do not match these checked-in branch filters. A PR to `main` or `master` is not an acceptable negative control. This is a source-checkout audit only: repository/org rules, additional workflows outside the checkout, branch existence, and current remote configuration have not been inspected.

## Separate independent re-review and approval plan

1. An authorized independent reviewer, who is not the candidate author, reviews the complete candidate diff and current repository workflow inventory and records the candidate hash, QA correction, test output, and exact workflow/job check identity above. No claim is made that a distinct GitHub reviewer or check identity currently exists.
2. Before any trial, the repository owner independently confirms repository identity and that `shadow-pilot/base` and `shadow-pilot/head` are dedicated non-production branches in that same repository. The intended PR is head `shadow-pilot/head` to base `shadow-pilot/base`; fork heads must fail the runtime policy. Do not create or test a PR to `main`/`master`.
3. Keep the review and approval decisions separate: first obtain independent re-review of the exact candidate; then obtain explicit authorization from the repository owner for any remote publication or configuration. This checkout task supplies neither decision.
4. Only after those separate decisions, an authorized operator may publish the exact reviewed candidate to the isolated pair and observe the PR check. Confirm workflow name, job check name, successful intended context, and absence of production workflow runs. Stop if the observed identity, workflow inventory, rules, refs, or result differs from the reviewed plan.
5. Configure no required check, branch protection/rule, permission, secret, variable, environment, or deployment setting as part of this candidate preparation. If a separate later request proposes a required check, scope it only to the dedicated base and exact verified job check, after reviewing rule inheritance and bypass behavior. No broad repository-wide policy is proposed here.

## Local evidence

Candidate SHA-256 values are recorded in the final task response. The candidate must be re-hashed after any edit. No remote refs, pushes, PRs, policy changes, credentials, provider/network access, CI dispatch, deployments, production actions, or unrelated application/workflow edits are authorized by this local review task.
