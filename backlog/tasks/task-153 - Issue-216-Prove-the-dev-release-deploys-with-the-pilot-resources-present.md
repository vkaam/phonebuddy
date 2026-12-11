---
id: TASK-153
title: Issue 216 - Prove the dev release deploys with the pilot resources present
status: To Do
assignee: []
created_date: '2026-12-11T08:46:00Z'
updated_date: '2026-12-11T08:46:00Z'
labels: []
dependencies:
  - TASK-152
ordinal: 126000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/216
Branch: agent/gh-216-dev-release-proof
Scope: backlog/**
Verify: python3 -B scripts/backlog_consistency.py --offline

Post-merge proof for issue 216: the code change only counts once a real dev release passes the what-if check and deploys with the pilot resources still in the foundation group. This is separate because it needs a live release after the fix merges.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A dev release run after the fix merged passes the Bicep what-if check and completes deployment, with the run URL recorded in the task
- [ ] #2 The Azure release failure reported in issue 216 no longer occurs on main
<!-- AC:END -->
