# LidoTelemetry shadow-pilot candidate

Local review artifact only. Nothing in this candidate has been pushed, dispatched, published, or run in GitHub Actions. The independent QA rejection was correct: the previous PR predicate checked only `github.base_ref`, so any PR head targeting `shadow-pilot/base` could pass. The intended head/base PR also passed that old predicate; the reproducible defect was its wrong-head false success.

## Candidate scope

Candidate files are this note, `.github/workflows/shadow-pilot-push.yml`, `.github/workflows/shadow-pilot-pr.yml`, and `.github/shadow-pilot/test-context.py`. The old overlapping `.github/workflows/shadow-pilot.yml` is removed. Push workflow listens only for pushes to `shadow-pilot/head`; PR workflow listens only for PRs targeting `shadow-pilot/base`. Each has exactly one unconditional job, no dispatch/schedule/tag/workflow-run trigger, checkout, action invocation, dependency install, network call, secret access, live-data access, or deployment. Permissions are `contents: read`.

Each workflow independently fails closed on event, ref, and repository context. Push eligibility requires `push`, `refs/heads/shadow-pilot/head`, and a well-formed nonempty `owner/repository` identity. PR eligibility requires `pull_request`, a numeric PR number, matching `refs/pull/<number>/merge`, exact base/head refs from both Actions context and payload, and both event repository full names equal to `github.repository`. Fork PRs and missing or inconsistent identities fail. Trigger filters limit which events start each workflow; the runtime policy independently checks the event that started it.

## CI attribution

The hosted evidence showed both event attempts created the same check on the same head. This correction gives each event its own stable job display name and event guard while retaining both existing natural triggers:

| Event | Job key | Required check display name | Eligible context |
| --- | --- | --- | --- |
| `pull_request` | `.github/workflows/shadow-pilot-pr.yml` / `shadow-pilot-pr` | **Shadow pilot PR required check** | Genuine same-repository PR from `shadow-pilot/head` to `shadow-pilot/base` |
| `push` | `.github/workflows/shadow-pilot-push.yml` / `shadow-pilot-push` | **Shadow pilot push required check** | Push to `refs/heads/shadow-pilot/head` |

Workflow display names are **LidoTelemetry Shadow Pilot PR (read-only)** and **LidoTelemetry Shadow Pilot Push (read-only)**. GitHub's required-check selector should be matched to the job check display name produced by that workflow. Verify both names in the future trial before any rule is configured; do not use the prior colliding name or assume the job key alone is the status-check context.

## Local regression evidence

Run `python3 .github/shadow-pilot/test-context.py`. This checks exact split triggers, one unconditional uniquely named job per workflow, no old workflow, and executes both embedded policies. It includes positive push/PR fixtures, wrong-event rejection in each policy, wrong refs, malformed or missing repository identities, mismatched PR number/ref, context and payload ref mismatches, the wrong-head QA regression, fork/wrong repository identities, and unsupported events. No GitHub event was created to collect this evidence.

## Existing trigger/deploy audit (checkout only)

`.github/workflows/ci.yml` listens on pushes to `main`/`master` and PRs targeting `main`/`master`. `.github/workflows/deploy-production.yml` listens on pushes and PRs targeting `main`, plus `workflow_dispatch`. Its verify job runs for those events; packaging is skipped for PRs; deploy depends on packaging, while production deployment uses configured SSH credentials and remote commands. The proposed shadow refs do not match these checked-in branch filters. A PR to `main` or `master` is not an acceptable negative control. This is a source-checkout audit only: repository/org rules, additional workflows outside the checkout, branch existence, and current remote configuration have not been inspected.

## Future positive and negative control

After independent review and owner authorization, publish only the exact reviewed candidate to the dedicated `shadow-pilot/head` and `shadow-pilot/base` branches. Let both natural runs occur on the same head commit: push workflow/job `shadow-pilot-push` reports **Shadow pilot push required check**; PR workflow/job `shadow-pilot-pr` reports **Shadow pilot PR required check**. Both may be visible on the same commit; names must remain distinct and each associated only with its event. Do not suppress either run or dispatch a substitute event.

The positive controls are the exact same-repository PR and paired head push. The negative control is a disposable PR from a different head ref targeting `shadow-pilot/base`: it must not succeed as **Shadow pilot PR required check** (it may have a failing PR check). A fork PR may start the PR workflow due to base-only trigger filtering, then must fail repository identity validation. A push to any other branch must not create the push workflow run; a push must never create a PR check row, and a PR must never create a push check row. Do not use a PR to `main` or `master` as a negative control. Stop if event-to-name mapping differs, either check name collides, a production workflow starts, an opposite-event row appears, or a negative context is accepted.

## Separate independent re-review and approval plan

1. An authorized independent reviewer, who is not the candidate author, reviews the complete candidate diff and current repository workflow inventory and records the candidate hash, QA correction, test output, and exact workflow/job check identity above. No claim is made that a distinct GitHub reviewer or check identity currently exists.
2. Before any trial, the repository owner independently confirms repository identity and that `shadow-pilot/base` and `shadow-pilot/head` are dedicated non-production branches in that same repository. The intended PR is head `shadow-pilot/head` to base `shadow-pilot/base`; fork heads must fail the runtime policy. Do not create or test a PR to `main`/`master`.
3. Keep the review and approval decisions separate: first obtain independent re-review of the exact candidate; then obtain explicit authorization from the repository owner for any remote publication or configuration. This checkout task supplies neither decision.
4. Only after those separate decisions, an authorized operator may publish the exact reviewed candidate to the isolated pair and perform the future positive/negative controls above. Confirm workflow name, both event-to-check mappings, successful intended contexts, rejected wrong-head/fork contexts, and absence of production workflow runs. Stop if the observed identity, workflow inventory, rules, refs, or result differs from the reviewed plan.
5. Configure no required check, branch protection/rule, permission, secret, variable, environment, or deployment setting as part of this candidate preparation. If a separate later request proposes a required check, scope it only to the dedicated base and exact verified job check, after reviewing rule inheritance and bypass behavior. No broad repository-wide policy is proposed here.

## Local evidence

Candidate SHA-256 values are recorded in the final task response. The candidate must be re-hashed after any edit. No remote refs, pushes, PRs, policy changes, credentials, provider/network access, CI dispatch, deployments, production actions, or unrelated application/workflow edits are authorized by this local review task.
