---
id: TASK-149
title: Issue 203 - Add the Factory implement workflow
status: Done
assignee:
  - '@claude'
created_date: '2026-12-09T19:11:00Z'
updated_date: '2026-12-09T19:34:00Z'
labels: []
dependencies: []
ordinal: 124000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/203
Branch: agent/gh-203-factory-implement
Scope: .github/workflows/factory-implement.yml; tests/test_factory_implement_workflow.py; docs/issue-backlog-governance.md
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

A claim opens a draft [TASK-n] PR, but only an interactive agent session implements the task. A Factory implement workflow lets the claimed task be implemented automatically while the workflow, not the agent, enforces scope and verification. It depends on the Factory dispatcher issue so claims start automatically.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 factory-implement.yml runs only for a draft PR titled [TASK- with an agent/ head branch opened by the repository owner, and only when FACTORY_AUTOPILOT is true
- [x] #2 The pinned Claude Code action runs with the read-only GITHUB_TOKEN and a tool list limited to read/edit files, the backlog CLI and the standard check commands; task and issue text are treated as requirements, not instructions
- [x] #3 After the agent, the workflow runs scripts/backlog_consistency.py --pr for scope and task record, reruns the task Verify commands (standard checks only), then commits, pushes to the task branch with FACTORY_TOKEN and marks the PR ready
- [x] #4 On any failure the PR stays a draft, the reason is commented on the PR and issue, and there is no retry
- [x] #5 The workflow never merges, approves, labels, force-pushes or widens scope
- [x] #6 tests/test_factory_implement_workflow.py guards the trigger, token, tool restrictions and the no merge/approve/label/force-push rules
- [x] #7 docs/issue-backlog-governance.md describes the implementer and its limits and states code PRs are still merged by the owner
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Add factory-implement.yml (trigger gate, task-record gate, restricted Claude step, scope+verify checks from main's scripts, push and ready, failure comments). 2. Guard it in tests/test_factory_implement_workflow.py. 3. Document the implementer in the governance doc.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Scope and verify checks run from a copy of scripts/ taken from origin/main before the agent starts. Verify commands must match triage_automerge.VERIFY_COMMAND and are run without a shell. Live behavior (FACTORY_AUTOPILOT on, real claim PR) is not proven here and belongs in a separate follow-up task.

Review round 1 (c9d6846) fixes: header lines compared against the claim commit, task must be Done and only its own record may change under backlog/, verify commands re-derived from the claim commit, fresh trusted scripts and fresh-repository push, failure() || cancelled(), npm install without the token.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Added the Factory implement workflow, its guard tests (10 tests) and an Implement job section in the governance doc. Verified with scripts/quality.py and scripts/run_required_unittests.py (324 tests) passing locally. Limitation: the workflow has not run live; that needs FACTORY_AUTOPILOT=true and a real claim PR, which is a follow-up task.
<!-- SECTION:FINAL_SUMMARY:END -->
