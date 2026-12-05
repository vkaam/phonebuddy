---
id: TASK-139
title: Issue 186 - Show which files make the triage PR guard fail
status: Done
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
- [x] #1 The guard failure message, the issue comment and the job log list the changed paths outside backlog/
- [x] #2 The workflow prints git status before the guard runs
- [x] #3 docs/issue-backlog-governance.md lists the FACTORY_TOKEN permissions: contents, pull requests and issues write, administration read
- [x] #4 tests/test_factory_triage_workflow.py guards the new diagnostics
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. In factory-triage.yml, print git status before the guard and put the offending paths in the guard failure (issue comment, annotation, log). 2. Document the FACTORY_TOKEN permissions (contents, pull requests, issues write; administration read) and the diagnostics in the governance doc. 3. Extend tests/test_factory_triage_workflow.py. 4. Run Verify commands. The claim workflow has the same blind guard but is outside Scope; raise it as a follow-up.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Verified: scripts/quality.py passes; run_required_unittests.py passes (299 tests); shell logic for the OUTSIDE list checked under set -euo pipefail for the empty and non-empty cases. Not verified live: only a real run shows the stray file.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The triage PR step now prints the working tree after the agent in a log group and fails with the paths outside backlog/ (first 20), which also land in the issue comment and error annotation. The governance doc lists the FACTORY_TOKEN permissions including administration read. A test guards the diagnostics. Follow-ups: the Factory claim workflow has the same blind guard and failed the same way (run 47515375602), but factory-claim.yml is outside this task's Scope; the unexpected file itself is still unidentified until the next run.
<!-- SECTION:FINAL_SUMMARY:END -->
