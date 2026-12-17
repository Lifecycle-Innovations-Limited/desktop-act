# CI workflow approval policy

## Default posture
Workflow changes are never auto-approved on CI alone. They merge only after the AI reviewer has genuinely reviewed the final head and verified the points below, with CI green and zero unresolved threads. No human or maintainer approval is required.

## The AI reviewer and CI must verify
- Required checks are not removed without replacement
- Permissions blocks are not unnecessarily broadened
- Deploy/release gates remain intact
