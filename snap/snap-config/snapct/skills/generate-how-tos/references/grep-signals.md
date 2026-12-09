# Grep signals

> **SnapCT fork.** These checks are for the **code fallback** only: the narrow cases in
> `research-from-lake.md` where a step needs a hard confirmation the lake cannot give. They
> are not a license to re-explore the codebase. Run only the ones a specific guide step needs.

Fast checks that surface conventions and traps you'd otherwise miss. Run the section for
your track.

**Report a hit only if it changes what a guide should say.** You are not writing an audit.
A cluster of `@ts-ignore` in one folder is worth a "Watch out for" bullet. A single one
is noise.

Use `rg` if available. Always exclude `node_modules`, `dist`, `build`, `vendor`, `.next`,
`Pods`, `.gradle`.

---

## All tracks

```bash
# Where the pain is — clustered markers point at fragile modules
rg -c "TODO|FIXME|HACK|XXX" -g '!**/{node_modules,dist,build,vendor}/**' | sort -t: -k2 -rn | head -20

# Silently swallowed errors — tells you what NOT to copy
rg -n "catch\s*\([^)]*\)\s*\{\s*\}" -g '*.{ts,tsx,js,jsx,java,kt,swift}'
rg -n "except\s*:\s*pass|except\s+Exception\s*:\s*pass" -g '*.py'

# Suppression clusters — a file everyone gave up on
rg -c "eslint-disable|# type: ignore|@SuppressWarnings|@ts-ignore|// swiftlint:disable"

# Hardcoded credentials or test data in non-test code
rg -n "password123|admin/admin|test@|localhost:[0-9]{4}" -g '!**/*{test,spec}*'

# Files that change constantly — usually the ones a newcomer will touch
git log --since=6.months --name-only --pretty=format: | sort | uniq -c | sort -rn | head -20
```

The churn list is the most useful signal for choosing guide topics. High-churn files are
where developers actually work.

---

## Backend

```bash
# Is there a real config layer, or does feature code read env directly?
rg -n "process\.env\.|os\.environ|System\.getenv" -g '!**/config/**' | head -30

# Cloud SDK calls outside an adapter layer — tells you whether to write an adapter guide
rg -n "aws-sdk|@aws-sdk/|@google-cloud/|azure-" -g '!**/{infra,adapters,clients}/**'

# Raw SQL alongside an ORM — a second, undocumented way to query
rg -n "\\\$queryRaw|execute\(\s*[\"'`]SELECT|session\.execute\("

# Transaction usage — shows the established pattern for multi-step writes
rg -n "\\\$transaction|BEGIN;|transaction\.atomic|@Transactional|withTransaction"

# More than one date library in one service
rg -l "moment|dayjs|date-fns|luxon|pytz|dateutil|joda"

# Auth gate style — count them to find which decorator is current
rg -c "@Roles|@PreAuthorize|@RolesAllowed|requireAuth|@login_required|hasPermission"

# Long hardcoded sleeps in business logic — usually a workaround worth documenting
rg -n "sleep\([0-9]{4,}|setTimeout\([^,]+,\s*[0-9]{4,}" -g '!**/*{test,spec}*'
```

---

## Frontend

```bash
# XSS surfaces and the sanitizer in use
rg -n "dangerouslySetInnerHTML|v-html|\[innerHTML\]"

# Every client-storage key in the app — build the real inventory
rg -n "localStorage\.setItem\(|sessionStorage\.setItem\(|Cookies\.set\("

# Direct fetch outside the API layer — tells you the guide needs a "don't do this" bullet
rg -n "fetch\(|axios\." -g '!**/{api,lib/api,services}/**' -g '*.{ts,tsx,js,jsx,vue,svelte}'

# Styling consistency — !important density and inline styles alongside a design system
rg -c "!important" -g '*.{css,scss,less}'
rg -c "style=\{\{|:style=" -g '*.{tsx,jsx,vue}'

# Two state libraries coexisting
rg -l "from 'redux'|from 'zustand'|from 'jotai'|from 'mobx'|from 'recoil'"

# Escape hatches from the SPA model
rg -n "window\.location\.reload\(|window\.location\.href\s*="

# Real TS strictness
rg -c ":\s*any\b|@ts-ignore|@ts-nocheck" -g '*.{ts,tsx}'

# Untranslated strings next to translated ones — shows i18n is partial
rg -n ">[A-Z][a-z]{3,}[^<{]*<" -g '*.tsx' | head -20

# Debug leftovers
rg -n "console\.log\(|debugger" -g '!**/*{test,spec}*'
```

---

## Mobile

```bash
# Transport security disabled
rg -n "NSAllowsArbitraryLoads" --glob '*.plist'
rg -n "usesCleartextTraffic" --glob 'AndroidManifest.xml'

# Tokens in insecure storage — the single most important mobile finding
rg -n "UserDefaults|SharedPreferences|AsyncStorage" | rg -i "token|auth|secret|password|jwt"

# Hardcoded keys and base URLs
rg -n "https?://[a-z0-9.-]+\.(com|io|net)" -g '!**/*{test,spec}*' | head -20
rg -n "api[_-]?key\s*[:=]|SECRET\s*[:=]" -g '!**/*{test,spec}*'

# Declared permissions — the real inventory
rg -n "NS[A-Za-z]+UsageDescription" --glob '*.plist'
rg -n "uses-permission" --glob 'AndroidManifest.xml'

# Version-conditional code scattered through features vs centralized
rg -c "@available\(|Build\.VERSION\.SDK_INT|Platform\.OS ==="

# Logging left in release paths
rg -n "print\(|NSLog\(|Log\.d\(|console\.log\(" -g '!**/*{test,spec}*'

# Stale native dependencies
ls -la Podfile.lock package-lock.json pubspec.lock gradle/libs.versions.toml 2>/dev/null
```

---

## Turning a hit into a guide

| Signal | Guide it suggests |
|---|---|
| Direct `fetch` scattered outside the API layer | "Call a new endpoint" + a bullet on why not to use `fetch` |
| Two ways to do the same thing | A guide naming which one is current |
| A high-churn file | A guide for the task that keeps touching it |
| A cluster of suppressions in one folder | A "Watch out for" bullet about that folder |
| A trap you can only learn by hitting it | A "Watch out for" bullet, with the exact error message |
