---
type: User Role
title: "[Role Name]"
description: "[One-line description of this role]"
resource: "[repo-relative or GitHub blob path to role/permission source]"
tags: [roles, prd]
timestamp: "[Date]"
snapct:
  status: in-progress
  confidence: "[verified | needs-confirmation | assumed]"
  source_commit: "[Commit hash]"
  parent: ../index.md
---

# Role: [Role Name]

**Source:** `[file reference]` [CONFIDENCE MARKER]

## Can do

<!-- Agent: What this role can do. Be explicit: "Users cannot delete admins"
  is better than "Manage permissions." -->

[TODO]

## Cannot do

[TODO]

<!-- Example:

## Can do
- Can create, edit, and delete all users including other admins
- Can access all reports and export data
- Can modify system configuration

## Cannot do
- (Admin has no restrictions in this codebase — flag if that seems wrong)

-->

## Journeys involving this role

<!-- Links to ../product-journeys/*.md files where this role is the actor. -->

[TODO]
