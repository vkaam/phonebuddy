---
id: TASK-139
title: Issue 186 - Show which files make the triage PR guard fail
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-05T10:33:00Z'
updated_date: '2026-12-05T11:44:00Z'
labels:
  - task
dependencies: []
ordinal: 116000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/186
Branch: agent/gh-186-triage-guard-paths
Scope: .github/workflows/factory-triage.yml; docs/issue-backlog-governance.md; tests/test_factory_triage_workflow.py
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

The first real Factory triage run (issue #185) failed in the Backlog-only guard with "the agent changed files outside backlog/" and no paths, and the action hides the agent output, so the unexpected file cannot be found from the run. The governance doc also omits Administration read, which FACTORY_TOKEN needs for the action permission check. Fixing the unexpected file itself, once identified from the next run, is a separate follow-up.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The guard failure message, the issue comment and the job log list the changed paths outside backlog/
- [ ] #2 The workflow prints git status before the guard runs
- [ ] #3 docs/issue-backlog-governance.md lists the FACTORY_TOKEN permissions: contents, pull requests and issues write, administration read
- [ ] #4 tests/test_factory_triage_workflow.py guards the new diagnostics
<!-- AC:END -->
