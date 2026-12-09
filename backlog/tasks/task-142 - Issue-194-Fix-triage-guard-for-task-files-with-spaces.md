---
id: TASK-142
title: Issue 194 - Fix triage guard for task files with spaces
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-09T17:00:00Z'
updated_date: '2026-12-09T17:00:00Z'
labels:
  - task
dependencies: []
ordinal: 118000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/194
Branch: fix/triage-quoted-paths
Scope: .github/workflows/factory-triage.yml; tests/test_factory_triage_workflow.py; backlog/
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

The Factory triage run for issue #185 failed because `git status --porcelain` quotes paths containing spaces, so the guard's `grep -v '^backlog/'` flagged valid task files as outside backlog/. The guard now reads `git status --porcelain -z`, which does not quote paths.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The guard reads git status --porcelain -z so task files with spaces pass
- [ ] #2 tests/test_factory_triage_workflow.py guards the -z form
<!-- AC:END -->
