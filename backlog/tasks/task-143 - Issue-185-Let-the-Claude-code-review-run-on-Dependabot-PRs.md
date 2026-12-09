---
id: TASK-143
title: Issue 185 - Let the Claude code review run on Dependabot PRs
status: To Do
assignee: []
created_date: '2026-12-09T17:14:00Z'
labels: []
dependencies: []
ordinal: 119000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/185
Branch: agent/gh-185-dependabot-review
Scope: .github/workflows/claude-code-review.yml
Verify: python3 -B scripts/quality.py

The Claude Code Review workflow fails on pull requests opened by Dependabot with "Workflow initiated by non-human actor: dependabot (type: Bot). Add bot to allowed_bots list or use * to allow all bots." The owner expects Dependabot PRs to be reviewed as well instead of failing. Scope is the failing review workflow named in the issue; widening it needs owner approval.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The Claude Code Review workflow allows the dependabot bot to initiate it (allowed_bots names dependabot, not a wildcard for all bots)
- [ ] #2 A Dependabot pull request no longer fails the review workflow with the non-human actor error, shown by the workflow configuration or a run on a Dependabot PR where available
- [ ] #3 Review comments are still posted on Dependabot PRs by the same review step used for other PRs
- [ ] #4 Pinned action versions and existing permissions in the workflow are unchanged except where the fix requires them
- [ ] #5 python3 -B scripts/quality.py passes
<!-- AC:END -->
