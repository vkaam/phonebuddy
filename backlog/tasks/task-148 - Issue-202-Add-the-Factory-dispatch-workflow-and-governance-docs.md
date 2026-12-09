---
id: TASK-148
title: Issue 202 - Add the Factory dispatch workflow and governance docs
status: Done
assignee:
  - '@claude'
created_date: '2026-12-09T19:11:00Z'
updated_date: '2026-12-09T21:06:00Z'
labels: []
dependencies:
  - TASK-147
ordinal: 123000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/202
Branch: agent/gh-202-dispatch-workflow
Scope: .github/workflows/factory-dispatch.yml; tests/test_factory_dispatch.py; docs/issue-backlog-governance.md
Verify: python3 -B -m unittest tests.test_factory_dispatch; python3 -B scripts/quality.py

Wires the dispatch decision script into a workflow so the next eligible task is claimed automatically, and documents it so the owner knows how to switch it off and what to do when a claimed task fails.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 .github/workflows/factory-dispatch.yml runs scripts/factory_dispatch.py with FACTORY_TOKEN and dispatches Factory claim for at most one task per run
- [x] #2 Workflow triggers on push to main changing backlog/tasks/, an hourly schedule, and manual dispatch
- [x] #3 tests/test_factory_dispatch.py guards that the workflow never merges, approves or labels
- [x] #4 docs/issue-backlog-governance.md describes the dispatcher, the FACTORY_AUTOPILOT switch and what an owner does when a claimed task fails
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Adds .github/workflows/factory-dispatch.yml, which runs scripts/factory_dispatch.py with FACTORY_TOKEN and dispatches Factory claim for at most one task per run. It triggers on pushes to main that change backlog/tasks/, hourly, and manually, only on main, and does nothing unless the FACTORY_AUTOPILOT variable is true. tests/test_factory_dispatch.py now also guards the triggers, token, single dispatch and that the workflow never merges, approves, labels, pushes or edits (15 tests pass; scripts/quality.py passes). docs/issue-backlog-governance.md gains a Dispatch job section covering the switch and what the owner does when a claimed task fails. Not verified live: the workflow only runs after merge with FACTORY_AUTOPILOT=true and a FACTORY_TOKEN that also has actions write access; that live proof is a separate follow-up.
<!-- SECTION:FINAL_SUMMARY:END -->
