---
id: TASK-140
title: Issue 189 - Show which files make the claim job Backlog-only check fail
status: Done
assignee:
  - '@claude'
created_date: '2026-12-05T11:47:00Z'
updated_date: '2026-12-09T17:41:00Z'
labels:
  - task
dependencies: []
ordinal: 117000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/189
Branch: agent/gh-189-claim-guard-paths
Scope: .github/workflows/factory-claim.yml; docs/issue-backlog-governance.md; tests/test_factory_claim_workflow.py
Verify: python3 -B scripts/quality.py; python3 -B scripts/run_required_unittests.py

The Factory claim run for TASK-139 failed with "The claim must change only files under backlog/." and no paths, although the same steps change only the task file on a fresh local clone. The check also uses one message for "nothing changed" and "files outside backlog/". TASK-139 added the same diagnostics to the triage job; the claim job still lacks them. Fixing the unexpected file itself, once a run names it, is a separate follow-up.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The claim job prints git status before its Backlog-only check
- [x] #2 The failure message separates no change from files outside backlog/ and lists the paths outside backlog/
- [x] #3 The claim workflow test guards the diagnostics
- [x] #4 docs/issue-backlog-governance.md mentions the diagnostics in the claim job section
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The claim job now prints git status before its Backlog-only check, reads paths with git status -z, and fails with separate messages for no change and for files outside backlog/ (listing those paths). The unexpected file in run 47515375602 was the task file itself: git quotes paths with spaces, so the quoted name failed the ^backlog/ match; -z fixes it. tests/test_factory_claim_workflow.py guards the diagnostics and docs/issue-backlog-governance.md describes them. Evidence: scripts/quality.py and scripts/run_required_unittests.py pass, actionlint is clean.
<!-- SECTION:FINAL_SUMMARY:END -->
