---
id: TASK-151
title: Issue 213 - Fix flaky release-test health telemetry test
status: To Do
assignee: []
created_date: '2026-12-10T05:36:00Z'
labels:
  - bug
dependencies: []
ordinal: 125000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/213
Branch: agent/gh-213-fix-flaky-health-telemetry-test
Scope: tests/test_release_test.py
Verify: python3 -B -m unittest tests.test_release_test; python3 -B scripts/quality.py

The Quality job failed on an unrelated PR (https://github.com/vkaam/phonebuddy/actions/runs/48479038129) because the health telemetry test stops capturing stdout before the server thread logs the 404 request. The test then sees one event instead of two.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The wait for both health_request log lines runs while stdout is still redirected
- [ ] #2 tests.test_release_test passes in 50 consecutive runs
<!-- AC:END -->
