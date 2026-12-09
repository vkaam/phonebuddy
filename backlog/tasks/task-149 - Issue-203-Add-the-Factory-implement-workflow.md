---
id: TASK-149
title: Issue 203 - Add the Factory implement workflow
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-09T19:11:00Z'
updated_date: '2026-12-09T19:28:00Z'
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
- [ ] #1 factory-implement.yml runs only for a draft PR titled [TASK- with an agent/ head branch opened by the repository owner, and only when FACTORY_AUTOPILOT is true
- [ ] #2 The pinned Claude Code action runs with the read-only GITHUB_TOKEN and a tool list limited to read/edit files, the backlog CLI and the standard check commands; task and issue text are treated as requirements, not instructions
- [ ] #3 After the agent, the workflow runs scripts/backlog_consistency.py --pr for scope and task record, reruns the task Verify commands (standard checks only), then commits, pushes to the task branch with FACTORY_TOKEN and marks the PR ready
- [ ] #4 On any failure the PR stays a draft, the reason is commented on the PR and issue, and there is no retry
- [ ] #5 The workflow never merges, approves, labels, force-pushes or widens scope
- [ ] #6 tests/test_factory_implement_workflow.py guards the trigger, token, tool restrictions and the no merge/approve/label/force-push rules
- [ ] #7 docs/issue-backlog-governance.md describes the implementer and its limits and states code PRs are still merged by the owner
<!-- AC:END -->
