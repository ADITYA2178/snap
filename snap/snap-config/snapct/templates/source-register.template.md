---
type: Source Register
title: "[Product name] — Source Register"
plan_revision: [N]
timestamp: "[YYYY-MM-DD]"
---

<!--
  Placeholders:
  - [Product name]     the product, as the brief names it.
  - [N]                plan_revision: 1 on the first intake run, +1 on every later run.
  - [YYYY-MM-DD]       a date.
  - [DOC-N]            a document ID, DOC-1, DOC-2 and so on. Never reused.
  - [path]             the file path relative to the planning folder. Never a machine path.
  - [type]             brief | fsd-overview | fsd | supporting | note.
  - [version], [date]  as the document states them. Leave empty when it states none.
  - [file_hash]        from planning_scan.py. Never typed.
  - [rank]             precedence. 1 is highest. Default: fsd 1, fsd-overview 2, brief 3, supporting 4, note 5.
  - [first], [last]    the plan_revision of the first and the latest ingest.
  - [ref]              the PM's sub-feature ID (F-01.4) or question ID (MQ-12), or a heading slug.
  - [section_hash]     from planning_scan.py. Never typed.
  - [ID]               an ID minted with `snapct/tools/ids.py allocate`.
  - [url], [label]     an external link as written in the planning document.
  - [found_in]         DOC-N#ref, where the link was found.
  - [Feature name]     the name in the brief's feature map.
  - [has-fsd|no-fsd]   whether an FSD covers the feature.

  How to fill this page:
  - Do not edit it by hand. `snapct/tools/source_register.py write` writes it and
    `source_register.py bump` raises plan_revision. This file shows the format.
  - Tables only. Keep the five sections and their order.
  - The register is not indexed. Nothing in the lake links to it.
  - Delete this comment when the page is done.
-->

# Source register

## Documents

| doc_id | path | type | version | date | file_hash | rank | first_ingested | last_ingested |
|---|---|---|---|---|---|---|---|---|
| [DOC-N] | [path] | [type] | [version] | [date] | [file_hash] | [rank] | [first] | [last] |

## Sections

| doc_id | ref | section_hash |
|---|---|---|
| [DOC-N] | [ref] | [section_hash] |

## ID map

| ID | Ref |
|---|---|
| [ID] | [ref] |

## External links

| url | label | found_in | status |
|---|---|---|---|
| [url] | [label] | [found_in] | not-ingested |

## Feature map status

| Ref | Feature | FSD |
|---|---|---|
| [ref] | [Feature name] | [has-fsd|no-fsd] |
