---
id: TASK-138
title: >-
  Issue 175 - Automate the triage agent that turns approved issues into Backlog
  tasks
status: Done
assignee:
  - '@claude'
created_date: '2026-12-01T11:18:00Z'
updated_date: '2026-12-01T11:20:00Z'
labels:
  - task
dependencies: []
priority: medium
ordinal: 115000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/175
Branch: claude/issue-175-5ee6b3
Scope: .github/workflows/factory-triage.yml; docs/issue-backlog-governance.md; tests/test_factory_triage_workflow.py
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

Turning an approved issue into Backlog tasks is manual, so approved work waits for an agent session. A workflow runs triage (stage 2) when the owner adds the approved label and opens a Backlog-only PR. Live proof (a real approval whose PR runs Quality and Task link) needs the owner's token secret and is a separate follow-up task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The workflow runs only when the approved label is added by the repository owner on an issues event; other users, other labels and the claude.yml events do not trigger it
- [x] #2 It skips closed issues and issues that already have tasks, and comments why on the issue
- [x] #3 Drafted tasks must pass scripts/backlog_consistency.py --offline before anything is pushed
- [x] #4 The pushed commit and PR change only files under backlog/, and the PR body has Refs #N
- [x] #5 Permissions are minimal and the PR is opened with the owner-supplied FACTORY_TOKEN, never GITHUB_TOKEN
- [x] #6 docs/issue-backlog-governance.md describes the triage agent, its limits and the token it needs
- [x] #7 A unit test guards the trigger, owner limit, token use, skip rules and backlog-only boundary
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Add factory-triage.yml (issues labeled, owner only, skip checks, restricted Claude action, backlog-only PR). 2. Add guard test. 3. Document. 4. Run quality.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
actionlint, workflow guard tests, quality.py and run_required_unittests.py pass. Not run live; needs FACTORY_TOKEN and CLAUDE_CODE_OAUTH_TOKEN (follow-up).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Added .github/workflows/factory-triage.yml: fires only on issues labeled approved by the repo owner (claude.yml events never overlap), one run per issue, contents:read only. Shell gate skips and comments for closed, unapproved, already-tasked or already-branched issues. The pinned Claude action drafts tasks with a restricted tool list; the workflow then rejects anything outside backlog/, requires backlog_consistency.py --offline to pass, pushes triage/gh-N with FACTORY_TOKEN and opens a PR with Refs #N. Documented in docs/issue-backlog-governance.md; guarded by tests/test_factory_triage_workflow.py. Verified by actionlint, quality.py and 298 required tests. Not run live; live proof is a separate follow-up task.
<!-- SECTION:FINAL_SUMMARY:END -->
