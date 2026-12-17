# desktop-act — default approval policy

Repository-wide rules for Cursor Approval Agents evaluating pull requests in this repo.

## Purpose

desktop-act default approval policy for Cursor Approval Agents.

Default posture: **approve only when risk is low and automated review is clean**.

## Auto-approve when ALL are true

- Bugbot Review Context reports no unresolved findings
- Security Review Context reports no unresolved findings (when enabled)
- Risk score is at or below the agent's configured maximum threshold
- CI checks required for the changed paths are green
- PR does not modify approval policy files or routing files
- Documentation-only or test-only PRs (≤ 300 lines excluding lockfiles)

## Never auto-approve

- GitHub Actions workflow changes that weaken CI, skip tests, or broaden deploy permissions
- Deletions or relaxations of auth, security, or safety guardrails
- Changes that remove tests, disable lint/typecheck, or bypass pre-commit hooks
- PRs labeled `security`, `breaking`, or `do-not-auto-approve`

## Reviewer routing

When auto-approval is not allowed, do not wait for a human, a maintainer or a second reviewer: none is required. The PR stays unapproved until the AI reviewer has genuinely reviewed the final head, CI is green on that head, every review thread is resolved and the extra checks named in the applicable policy are proven. Leave a short comment naming which of those proofs is still missing.

## Deploy expectations

For changes shipping dev → staging → main → production: do not auto-approve solely on green CI if production paths, migrations, or release config changed.

## Conflict resolution

Follow the most specific applicable policy. If unclear, follow the stricter rule and do not auto-approve.
