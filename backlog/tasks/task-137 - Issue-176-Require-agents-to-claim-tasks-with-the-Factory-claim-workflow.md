---
id: TASK-137
title: Issue 176 - Require agents to claim tasks with the Factory claim workflow
status: Done
assignee:
  - '@claude'
created_date: '2026-12-01T11:13:00Z'
updated_date: '2026-12-01T11:13:00Z'
labels:
  - task
dependencies: []
ordinal: 115000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/176
Branch: agent/gh-176-claim-instructions
Scope: AGENTS.md; docs/issue-backlog-governance.md
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

The Factory claim workflow (TASK-136, PR 177) is merged, but agent instructions still describe claiming by hand and the governance doc calls the job optional. Scope amended and requested by @vkaam in conversation on 2026-12-01: make the workflow the required way to claim.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 AGENTS.md tells agents to claim only by dispatching the Factory claim workflow and forbids hand-claiming
- [x] #2 AGENTS.md says what to do when the run opens no PR or the agent cannot dispatch
- [x] #3 The governance doc Claim step names the workflow as the required path with the manual steps as an owner-approved fallback, and no longer calls the job optional
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
AGENTS.md now requires claiming only through the Factory claim workflow (gh workflow run), says what to do when no PR appears or dispatch is impossible, and keeps the check command for resuming and diagnosing. The governance doc Claim step makes the workflow the required path with the manual steps as an owner-approved fallback, and the job is no longer called optional. Text-only change; quality.py and run_required_unittests.py pass.
<!-- SECTION:FINAL_SUMMARY:END -->
