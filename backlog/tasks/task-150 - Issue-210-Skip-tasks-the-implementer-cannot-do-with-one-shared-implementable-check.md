---
id: TASK-150
title: >-
  Issue 210 - Skip tasks the implementer cannot do with one shared implementable
  check
status: To Do
assignee: []
created_date: '2026-12-10T05:22:00Z'
labels: []
dependencies: []
ordinal: 125000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/210
Branch: agent/gh-210-shared-implementable
Scope: scripts/factory_dispatch.py; .github/workflows/factory-implement.yml; tests/test_factory_dispatch.py; docs/issue-backlog-governance.md
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

The dispatcher claims the next eligible To Do task, but Factory implement refuses tasks whose Verify line is not made of standard checks, so a refused claim leaves a draft PR that blocks single-flight. The dispatcher and the implementer each decide separately what is workable. One shared function lets both agree, and a needs-human issue label lets the owner mark work that needs a person. What happens to a draft PR after implement fails is out of scope.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 scripts/factory_dispatch.py defines implementable(task, issue_labels) returning whether the factory can do the task and a reason when not
- [ ] #2 implementable is false for an empty Verify line, any Verify command that triage_automerge.VERIFY_COMMAND rejects, and an issue labeled needs-human
- [ ] #3 The dispatcher skips non-implementable tasks, records the reason in its skipped list and moves on to the next candidate
- [ ] #4 The dispatcher reads issue labels with gh issue view and returns no task when the label lookup fails (fails closed), and still never labels, merges, approves or edits anything
- [ ] #5 factory-implement.yml gates on implementable() from main scripts and the old inline Verify check is removed
- [ ] #6 tests/test_factory_dispatch.py covers standard Verify passing, prose or empty Verify failing, needs-human failing, unreadable label lookup returning no task, and the dispatcher moving past a skipped task; tests guard that the workflow calls the function and the inline check is gone
- [ ] #7 docs/issue-backlog-governance.md describes the needs-human label, that only the owner sets it, and what the dispatcher and implementer do with it
- [ ] #8 Only the four Scope paths and Backlog records change
<!-- AC:END -->
