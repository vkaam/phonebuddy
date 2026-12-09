---
id: TASK-147
title: Issue 202 - Add the factory dispatch decision script
status: Done
assignee:
  - '@claude'
created_date: '2026-12-09T19:11:00Z'
updated_date: '2026-12-09T19:17:00Z'
labels: []
dependencies: []
ordinal: 122000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/202
Branch: agent/gh-202-dispatch-script
Scope: scripts/factory_dispatch.py; tests/test_factory_dispatch.py
Verify: python3 -B -m unittest tests.test_factory_dispatch; python3 -B scripts/quality.py

After a triage PR merges nothing starts work; Factory claim only runs when dispatched by hand. The dispatcher needs a tested decision step that picks the next task to claim, or says why none, so the workflow stays thin.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 scripts/factory_dispatch.py decides which task to claim, or why none, from task files and live PR/branch data
- [x] #2 Returns no task unless FACTORY_AUTOPILOT is `true` (kill switch, off by default)
- [x] #3 Returns no task while any open PR is titled `[TASK-n] ...` (single-flight)
- [x] #4 Picks the first To Do task ordered by Backlog ordinal then id whose `backlog_consistency.py --task --branch` claim check passes
- [x] #5 Skips a task whose recorded branch already exists on the remote and never retries it; selects at most one task
- [x] #6 tests/test_factory_dispatch.py covers ordering, single-flight, existing-branch and kill-switch cases
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Adds scripts/factory_dispatch.py, which picks the next To Do task for Factory claim or says why none. It returns no task unless FACTORY_AUTOPILOT is exactly true, while any open PR is titled [TASK-n], or for a task whose recorded branch already exists on the remote (so a failed task is never retried). Otherwise it orders To Do tasks by Backlog ordinal then numeric id, runs backlog_consistency.py --task --branch for at most 20 candidates, and names the first that passes, at most one per run. It fails closed when evidence cannot be read and never claims, pushes or merges. Evidence: tests/test_factory_dispatch.py (9 tests) covers kill switch, ordering, single-flight, existing branch, claim-check, caps; scripts/quality.py and scripts/run_required_unittests.py pass; a live read-only run reported the open [TASK-147] PR as busy. The workflow and docs are TASK-148.
<!-- SECTION:FINAL_SUMMARY:END -->
