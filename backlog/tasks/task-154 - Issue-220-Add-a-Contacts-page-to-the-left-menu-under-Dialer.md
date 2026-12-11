---
id: TASK-154
title: Issue 220 - Add a Contacts page to the left menu under Dialer
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-11T11:18:00Z'
updated_date: '2026-12-11T11:42:00Z'
labels: []
dependencies: []
ordinal: 126000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/220
Branch: agent/gh-220-contacts-page
Scope: apps/web/src/**; apps/web/tests/**
Verify: npm test --prefix apps/web; python3 -B scripts/quality.py

The workspace has no place to show the people a user can call, so users type every number by hand. Contacts import and CRM sync will come later but need a page to live on first. This task adds the navigation entry and an empty placeholder page only; no data model, backend, import, sync, search, edit, delete or call-from-list.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The left menu shows Contacts directly under Dialer and before Call history and Settings
- [ ] #2 Selecting Contacts opens the Contacts page, highlights the menu item and shows the breadcrumb `Workspace / Contacts`
- [ ] #3 The Contacts page shows an empty-state placeholder in the style of the dialer "No calls yet" panel, saying there are no contacts yet and that importing or syncing will come later, with no fake contact data
- [ ] #4 The Contacts page can be opened directly by its URL and survives a reload, like the other pages
- [ ] #5 Dialer, Call history and Settings navigation still work as before
- [ ] #6 Web tests cover the menu entry and the Contacts page
- [ ] #7 The page structure stays open to a later list view without committing to a data model
<!-- AC:END -->
