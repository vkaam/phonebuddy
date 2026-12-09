---
id: TASK-144
title: Issue 196 - Auto-merge small triage PRs
status: Done
assignee:
  - '@claude'
created_date: '2026-12-09T17:30:00Z'
updated_date: '2026-12-09T18:00:00Z'
labels:
  - task
dependencies: []
ordinal: 119000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/196
Branch: factory-triage-auto-merge
Scope: .github/workflows/factory-triage.yml; scripts/triage_automerge.py; tests/test_triage_automerge.py; tests/test_factory_triage_workflow.py; docs/issue-backlog-governance.md; this task record only
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

Factory triage opens a Backlog-only PR that the owner merges by hand. After opening it, the workflow now runs scripts/triage_automerge.py from main and enables GitHub auto-merge only when the drafted tasks are small and stay inside paths the issue names; otherwise it comments the reasons and leaves the PR for the owner.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A tested script decides auto-merge vs owner review from the drafted task files and the issue text
- [x] #2 The workflow enables auto-merge or comments the reasons, and never approves, uses admin merge or changes labels
- [x] #3 docs/issue-backlog-governance.md describes the rule
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Factory triage now runs scripts/triage_automerge.py from main after opening its PR and enables squash auto-merge only for new task files with at most 5 tasks and 10 scope paths, no wildcard, escaping or protected scope (dot-directories included, via posixpath.normpath), every scope path named exactly in the issue, Branch shaped agent/gh-N-name, and Verify commands that are one standard check with plain arguments only (no shell operators). Otherwise it comments the reasons on the PR for owner review; it never approves, admin-merges or changes labels. Evidence: tests/test_triage_automerge.py and tests/test_factory_triage_workflow.py pass, scripts/run_required_unittests.py and scripts/quality.py pass, actionlint is clean, and docs/issue-backlog-governance.md documents the rule.
<!-- SECTION:FINAL_SUMMARY:END -->
