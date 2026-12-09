---
id: TASK-146
title: Issue 196 - Auto-merge or comment on triage PRs in Factory triage
status: To Do
assignee: []
created_date: '2026-12-09T17:33:00Z'
updated_date: '2026-12-09T19:03:00Z'
labels: []
dependencies:
  - TASK-145
ordinal: 121000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/196
Branch: agent/gh-196-triage-automerge-workflow
Scope: .github/workflows/factory-triage.yml; docs/issue-backlog-governance.md; tests/test_factory_triage_workflow.py
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py; actionlint .github/workflows/factory-triage.yml

After opening the triage PR, Factory triage should decide from the drafted tasks whether the owner must look, using the decision script from the previous task. Live proof against a real approval is out of scope here and belongs in a separate follow-up.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 After opening the triage PR, the workflow runs the decision script from main, not from files on the triage branch
- [ ] #2 On auto-merge the workflow enables GitHub auto-merge (squash) so the PR merges once Quality and Task link pass
- [ ] #3 On owner review the workflow comments each reason on the PR and leaves it open
- [ ] #4 The workflow never merges directly, approves, or touches labels
- [ ] #5 docs/issue-backlog-governance.md describes the rule and the "Drafted tasks are a proposal until the owner merges" statement is updated to match
- [ ] #6 tests/test_factory_triage_workflow.py guards the new workflow behavior
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Superseded by TASK-144 (PR #197), which delivered this work. Archived unclaimed as a duplicate.
<!-- SECTION:NOTES:END -->
