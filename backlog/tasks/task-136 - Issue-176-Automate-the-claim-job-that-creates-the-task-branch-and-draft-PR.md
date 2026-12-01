---
id: TASK-136
title: Issue 176 - Automate the claim job that creates the task branch and draft PR
status: Done
assignee:
  - '@claude'
created_date: '2026-12-01T11:02:00Z'
updated_date: '2026-12-01T11:04:00Z'
labels:
  - task
dependencies: []
ordinal: 114000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/176
Branch: agent/gh-176-claim-job
Scope: .github/workflows/factory-claim.yml; docs/issue-backlog-governance.md; tests/test_factory_claim_workflow.py
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

Claiming a task is a manual multi-step routine, and the draft PR is the visible claim, so a delay leaves approved work unclaimed. A manually dispatched workflow does the claim steps for one named task. It narrows the claim race but does not remove it (the claim check stays a snapshot). Live proof that Quality and Task link start on the draft PR is a separate follow-up task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The workflow starts only from workflow_dispatch naming one task, runs on main, and is limited to the repository owner
- [x] #2 When the claim check does not pass it comments the reasons on the issue and creates no branch, push or PR
- [x] #3 When the check passes it creates the Branch recorded on the task from latest origin/main, sets the task In Progress and assigned via the Backlog CLI, pushes, and opens one draft PR titled with [TASK-n] whose body has Refs #N and the Verify line
- [x] #4 Running it again for the same task is a no-op: one concurrency group per task and no second branch or PR when one exists
- [x] #5 The pushed commit changes only files under backlog/
- [x] #6 docs/issue-backlog-governance.md describes the claim job, the token it needs and that the claim check is still a snapshot
- [x] #7 A unit test guards the workflow trigger, owner limit, concurrency, token use and no-op behaviour
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Add factory-claim.yml (workflow_dispatch, owner only, concurrency per task, claim check, branch, backlog CLI edit, push, draft PR). 2. Add workflow guard test. 3. Document in governance doc. 4. Run quality checks.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Trigger is workflow_dispatch with a task input (answers the issue open question); assignee is a dispatch input defaulting to @claude. Token secret is FACTORY_TOKEN, to be created by the owner. Not run live: actionlint, the workflow guard tests and quality passed; live proof is a separate follow-up.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Added .github/workflows/factory-claim.yml: owner-only workflow_dispatch on main, concurrency group per task, reads Branch/issue/Verify from the task on main, no-ops when an open PR exists, runs the claim check and comments failures on the issue without making anything, otherwise creates the branch from origin/main, sets In Progress and assigned via the Backlog CLI, commits only backlog/ files, pushes and opens a draft [TASK-n] PR with Refs #N and the Verify line. Documented in docs/issue-backlog-governance.md including the FACTORY_TOKEN requirement and that the claim stays a snapshot. tests/test_factory_claim_workflow.py guards the workflow; quality.py and run_required_unittests.py (290 tests) pass and actionlint is clean. The workflow was not run live; that needs FACTORY_TOKEN and is a follow-up.
<!-- SECTION:FINAL_SUMMARY:END -->
