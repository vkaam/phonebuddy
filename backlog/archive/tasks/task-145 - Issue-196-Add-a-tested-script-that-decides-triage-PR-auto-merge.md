---
id: TASK-145
title: Issue 196 - Add a tested script that decides triage PR auto-merge
status: To Do
assignee: []
created_date: '2026-12-09T17:33:00Z'
updated_date: '2026-12-09T19:03:00Z'
labels: []
dependencies: []
ordinal: 120000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/196
Branch: agent/gh-196-triage-decision-script
Scope: scripts/triage_automerge.py; tests/test_triage_automerge.py
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

Triage PRs only change backlog/ yet the owner must merge each by hand. When the drafted tasks are small and stay inside paths the issue names, that review is routine. This task adds the decision logic as a tested script, so the workflow can run it from main and never from agent-written files.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The script reads drafted task files and the issue text and reports auto-merge or owner review, listing every reason for owner review
- [ ] #2 Auto-merge only when there are at most 5 tasks and at most 10 scope paths in total
- [ ] #3 Owner review when any scope path has a wildcard or is protected (.github/, scripts/, infra/, .claude/, AGENTS.md, docs/issue-backlog-governance.md, backlog/config.yml)
- [ ] #4 Owner review when any scope path is not named in the issue text
- [ ] #5 Owner review when any Verify command is not one of the repository standard check commands
- [ ] #6 tests/test_triage_automerge.py covers the auto-merge case and each owner-review reason
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Superseded by TASK-144 (PR #197), which delivered this work. Archived unclaimed as a duplicate.
<!-- SECTION:NOTES:END -->
