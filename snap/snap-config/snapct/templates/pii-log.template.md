---
type: PII Log
title: "[System Name] — PII and Confidential Data Log"
description: "Confidential data findings from codebase analysis of [System Name] (engagement-internal, never handed off)"
resource: "[repo-relative or GitHub blob path to analyzed source tree]"
tags: [pii, security]
timestamp: "[Date]"
snapct:
  status: in-progress
  parent: ../index.md
---

# PII and Confidential Data Log

## Purpose

During codebase analysis, the agent may encounter confidential information such as personally identifiable information (PII), client names, API keys, credentials, internal URLs, or other sensitive data. This log records every instance found so the team can remediate (rotate keys, redact data, etc.). **None of this information is written into any output artifact.**

---

## Findings

<!-- Agent: Append entries here whenever confidential data is encountered.
  Do NOT include the actual sensitive value — describe what was found 
  and where, without reproducing it.
-->

[No findings yet]

<!-- Example:

| # | Type | What was found | File | Line | Severity | Remediation |
|---|------|---------------|------|------|----------|-------------|
| 1 | API key | Hardcoded Stripe API key (sk_live_...) | `src/config/payments.ts` | 12 | Critical | Rotate immediately, move to env var |
| 2 | Credential | Database password in plaintext | `.env.production` | 5 | Critical | File should not be in repo; add to .gitignore |
| 3 | Client name | Client company name "Acme Corp" in code comments | `src/services/billing.ts` | 45 | Medium | Replace with generic reference |
| 4 | PII | Customer email addresses in test fixtures | `tests/fixtures/users.json` | 1-50 | Medium | Replace with anonymized test data |
| 5 | Internal URL | Production database hostname | `docs/deployment.md` | 23 | High | Redact from documentation |
| 6 | Token | JWT signing secret in config file | `src/auth/constants.ts` | 8 | Critical | Move to environment variable |

-->

---

## Summary

| Type | Count | Critical | Action required |
|------|-------|----------|----------------|
| API keys / tokens | [N] | [Y/N] | Rotate and move to env vars |
| Credentials (passwords, secrets) | [N] | [Y/N] | Rotate immediately |
| Client / company names | [N] | [N] | Replace with generic references |
| PII (emails, names, addresses) | [N] | [N] | Anonymize test data |
| Internal URLs / hostnames | [N] | [N] | Redact from docs |

---

## Agent instructions

```
CRITICAL: This directive applies to ALL sub-agents across ALL phases.

When scanning any file in the codebase, watch for:
1. API keys, tokens, or secrets (patterns: sk_live_, sk_test_, api_key=, 
   token=, secret=, password=, AWS access keys, etc.)
2. Database credentials or connection strings with embedded passwords
3. Client or company names that identify real customers
4. PII: real email addresses, phone numbers, physical addresses, 
   government IDs, financial account numbers
5. Internal hostnames, IP addresses, or URLs that reveal infrastructure
6. Any data that would be inappropriate to include in documentation 
   shared outside the immediate engineering team

When you find any of the above:
1. Log it in {output_root}/pii-log.md with the file path and line number
2. Describe WHAT was found (e.g., "Stripe live API key") but do NOT 
   reproduce the actual value
3. DO NOT include the sensitive value in any output document
4. If the value is needed for context (e.g., a config pattern), 
   replace it with a placeholder: [REDACTED], <API_KEY>, ${ENV_VAR}
5. Continue with your analysis
```
