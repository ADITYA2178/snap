"""Jira Cloud REST v3 client.

Every call is retried exactly once on any failure (network error, timeout, non-2xx).
Never raises: callers get {ok, status, data} or {ok: False, status, error, fieldErrors}.
The token and Authorization header never appear in returned text.
"""

import base64
import json
import math
import re
import time
import urllib.error
import urllib.request
from urllib.parse import quote

from .util import to_text


def enc(value):
    """Percent-encode one URL component."""
    return quote(str(value), safe="-_.!~*'()")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Jira's REST API does not redirect; refusing keeps the Authorization header on the configured host."""

    def redirect_request(self, *args, **kwargs):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def default_transport(method, url, headers, body, timeout_s):
    """-> (status, headers, text). Raises TimeoutError on timeout, OSError on network failure."""
    request = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with _OPENER.open(request, timeout=timeout_s) as response:
            return response.status, response.headers, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        try:
            text = err.read().decode("utf-8", "replace")
        except OSError:
            text = ""
        return err.code, err.headers, text
    except urllib.error.URLError as err:
        if isinstance(err.reason, TimeoutError):
            raise TimeoutError() from err
        raise OSError(str(err.reason)) from err


def _default_sleep(ms):
    time.sleep(ms / 1000)


def create_jira_client(
    baseUrl, email, token, transport=None, sleep=None, timeoutMs=30_000, retryDelayMs=2_000,
    rateLimitDefaultMs=5_000, maxRetryAfterMs=60_000, onRetry=None, **_ignored,
):
    transport = transport or default_transport
    sleep = sleep or _default_sleep
    on_retry = onRetry or (lambda info: None)
    auth = "Basic " + base64.b64encode(f"{email}:{token}".encode("utf-8")).decode("ascii")
    secrets = [s for s in (token, auth, auth[6:]) if s and len(s) >= 4]

    def redact(text):
        out = "" if text is None else str(text)
        for secret in secrets:
            out = out.replace(secret, "[redacted]")
        return out

    api_base = f"{baseUrl}/rest/api/3"

    def attempt(method, path, body):
        headers = {"Authorization": auth, "Accept": "application/json", "Content-Type": "application/json"}
        payload = None if body is None else json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        try:
            status, response_headers, text = transport(method, api_base + path, headers, payload, timeoutMs / 1000)
        except TimeoutError:
            return {"ok": False, "status": 0, "error": redact(f"timeout after {round(timeoutMs / 1000)}s"), "fieldErrors": {}}
        except Exception as err:  # noqa: BLE001 - the client never raises
            return {"ok": False, "status": 0, "error": redact(f"network error: {err}"), "fieldErrors": {}}
        data = None
        if text:
            try:
                data = json.loads(text)
            except ValueError:
                data = None
        if 200 <= status < 300:
            return {"ok": True, "status": status, "data": data}
        retry_after = response_headers.get("retry-after") if response_headers is not None else None
        return {"ok": False, "status": status, "retryAfter": retry_after, **_describe_jira_error(status, data, text, redact)}

    def retry_delay(result):
        if result.get("status") == 429:
            raw = "" if result.get("retryAfter") is None else str(result["retryAfter"]).strip()
            try:
                secs = float(raw) if raw else math.nan
            except ValueError:
                secs = math.nan
            if math.isfinite(secs) and secs >= 0:
                return min(secs * 1000, maxRetryAfterMs)
            return rateLimitDefaultMs
        return retryDelayMs

    def wait_before_retry(method, path, failed):
        wait = retry_delay(failed)
        on_retry({"method": method, "path": path, "status": failed.get("status"), "error": failed.get("error"), "waitMs": wait})
        sleep(wait)

    def request(method, path, body=None):
        first = attempt(method, path, body)
        if first["ok"]:
            return {**first, "attempts": 1}
        wait_before_retry(method, path, first)
        second = attempt(method, path, body)
        second.pop("retryAfter", None)
        return {**second, "attempts": 2}

    def request_once(method, path, body=None):
        """One attempt, no retry: for creates, whose retry is guarded by a label lookup (see create_guarded)."""
        return {**attempt(method, path, body), "attempts": 1}

    return _Client(request, request_once, wait_before_retry, redact)


class _Client:
    def __init__(self, request, request_once, wait_before_retry, redact):
        self.request = request
        self.request_once = request_once
        self.wait_before_retry = wait_before_retry
        self.redact = redact


def _describe_jira_error(status, data, text, redact):
    parts = []
    field_errors = {}
    if isinstance(data, dict):
        if isinstance(data.get("errorMessages"), list):
            parts.extend(to_text(m) for m in data["errorMessages"] if m)
        if isinstance(data.get("errors"), dict):
            for key, value in data["errors"].items():
                field_errors[key] = to_text(value)
                parts.append(f"{key}: {to_text(value)}")
        if not parts and data.get("message"):
            parts.append(to_text(data["message"]))
    if not parts and text:
        parts.append(re.sub(r"\s+", " ", text)[:200])
    message = f"{status}: {'; '.join(parts)}" if parts else f"{status}"
    return {"error": redact(message), "fieldErrors": field_errors}


def _data(result):
    data = result.get("data")
    return data if isinstance(data, dict) else {}


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


# Link direction switch shared by link_blocks and has_link_between: blocker "blocks"
# dependent, so the dependent shows "is blocked by" blocker. Confirmed on a live Jira
# Cloud site. To reverse it, flip this value.
BLOCKER_IS_INWARD = True


class JiraApi:
    """High-level Jira calls used by the script. Each returns the client result shape."""

    def __init__(self, client):
        self.client = client

    def myself(self):
        return self.client.request("GET", "/myself")

    def search_projects(self):
        found = []
        start_at = 0
        for _page in range(100):
            r = self.client.request("GET", f"/project/search?action=create&maxResults=50&startAt={start_at}")
            if not r["ok"]:
                return r
            values = _data(r).get("values") or []
            found.extend({"key": p.get("key"), "name": p.get("name")} for p in values)
            if _data(r).get("isLast") is not False or not values:
                break
            start_at += len(values)
        return {"ok": True, "status": 200, "data": found}

    def get_issue(self, key, fields):
        return self.client.request("GET", f"/issue/{enc(key)}?fields={enc(fields)}")

    def _paged(self, path_for, value_keys):
        found = []
        start_at = 0
        for _page in range(50):
            r = self.client.request("GET", path_for(start_at))
            if not r["ok"]:
                return r
            data = r.get("data")
            values = []
            if isinstance(data, dict):
                for key in value_keys:
                    if data.get(key) is not None:
                        values = data[key]
                        break
            elif isinstance(data, list):
                values = data
            found.extend(values)
            total = data.get("total") if isinstance(data, dict) else None
            start_at += len(values)
            is_last = isinstance(data, dict) and data.get("isLast") is True
            if not values or is_last or total is None or (_is_number(total) and start_at >= total):
                break
        return {"ok": True, "status": 200, "data": found}

    def issue_types(self, project_key):
        return self._paged(
            lambda start: f"/issue/createmeta/{enc(project_key)}/issuetypes?maxResults=50&startAt={start}",
            ("issueTypes", "values"),
        )

    def issue_type_fields(self, project_key, issue_type_id):
        return self._paged(
            lambda start: f"/issue/createmeta/{enc(project_key)}/issuetypes/{enc(issue_type_id)}?maxResults=200&startAt={start}",
            ("fields", "values", "results"),
        )

    def link_types(self):
        r = self.client.request("GET", "/issueLinkType")
        if not r["ok"]:
            return r
        return {**r, "data": _data(r).get("issueLinkTypes") or []}

    def fields(self):
        return self.client.request("GET", "/field")

    def create_issue_once(self, fields):
        """Single create attempt, no blind retry. Use create_issue_guarded for stories and epics."""
        return self.client.request_once("POST", "/issue", {"fields": fields})

    def find_by_label(self, label):
        """Key of an issue carrying this label, or None. Read-only; retried once like every call."""
        escaped = re.sub(r'(["\\])', r"\\\1", str(label))
        jql = f'labels = "{escaped}"'
        r = self.client.request("GET", f"/search/jql?jql={enc(jql)}&fields=summary&maxResults=2")
        if not r["ok"]:
            return r
        issues = _data(r).get("issues") or []
        first = issues[0] if issues and isinstance(issues[0], dict) else {}
        return {**r, "data": first.get("key")}

    def wait_before_retry(self, failed):
        return self.client.wait_before_retry("POST", "/issue", failed)

    def update_issue(self, key, summary, description, add_labels=()):
        """Update flow (re-run after a spec change). Writes only summary and description;
        labels are added with update.labels, never replaced. Retried once like every call."""
        body = {"fields": {"summary": summary, "description": description}}
        if add_labels:
            body["update"] = {"labels": [{"add": label} for label in add_labels]}
        return self.client.request("PUT", f"/issue/{enc(key)}", body)

    def add_label(self, key, label):
        return self.client.request("PUT", f"/issue/{enc(key)}", {"update": {"labels": [{"add": label}]}})

    def remove_label(self, key, label):
        return self.client.request("PUT", f"/issue/{enc(key)}", {"update": {"labels": [{"remove": label}]}})

    def delete_link(self, link_id):
        """Remove one issue link by its Jira id (see find_link_id)."""
        return self.client.request("DELETE", f"/issueLink/{enc(link_id)}")

    def create_issue_guarded(self, fields, label):
        return create_guarded(self, fields, label)

    def add_comment(self, key, body):
        """Post one comment (an ADF document). A single attempt: callers use add_comment_guarded,
        because a blind retry after a lost response would post the comment twice."""
        return self.client.request_once("POST", f"/issue/{enc(key)}/comment", {"body": body})

    def recent_comment_text(self, key):
        """Plain text of an issue's newest comments, newest first -> {ok, data: [str]}"""
        r = self.client.request("GET", f"/issue/{enc(key)}/comment?orderBy=-created&maxResults=50")
        if not r["ok"]:
            return r
        comments = _data(r).get("comments") or []
        return {**r, "data": [adf_text(c.get("body")) for c in comments if isinstance(c, dict)]}

    def wait_before_comment_retry(self, key, failed):
        return self.client.wait_before_retry("POST", f"/issue/{key}/comment", failed)

    def add_comment_guarded(self, key, body, marker):
        return add_comment_guarded(self, key, body, marker)

    def link_blocks(self, link_type_name, blocker_key, dependent_key):
        """The one place that decides link direction."""
        return self.client.request("POST", "/issueLink", {
            "type": {"name": link_type_name},
            "inwardIssue": {"key": blocker_key if BLOCKER_IS_INWARD else dependent_key},
            "outwardIssue": {"key": dependent_key if BLOCKER_IS_INWARD else blocker_key},
        })


def create_guarded(api, fields, label):
    """Create without ever duplicating: look the label up first, create once, and on
    failure look it up again before the single retry.

    -> {ok, data?: {key}, reused?, status?, error?, fieldErrors?}
    """
    pre = api.find_by_label(label)
    if not pre["ok"]:
        return {**pre, "error": f"could not check for an existing issue labelled {label}: {pre.get('error')}"}
    if pre.get("data"):
        return {"ok": True, "data": {"key": pre["data"]}, "reused": True}
    first = api.create_issue_once(fields)
    if first["ok"]:
        return {**first, "reused": False}
    api.wait_before_retry(first)
    again = api.find_by_label(label)
    if not again["ok"]:
        return first
    if again.get("data"):
        return {"ok": True, "data": {"key": again["data"]}, "reused": True}
    second = api.create_issue_once(fields)
    return {**second, "reused": False}


_INLINE_TYPES = {"text", "hardBreak", "mention", "emoji", "inlineCard"}


def adf_text(node):
    """All the text of an ADF node (or a plain string): inline parts joined, blocks on separate lines."""
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return "\n".join(adf_text(n) for n in node)
    if not isinstance(node, dict):
        return ""
    if node.get("type") == "text":
        return str(node.get("text") or "")
    children = node.get("content") or []
    inline = all(isinstance(c, dict) and c.get("type") in _INLINE_TYPES for c in children)
    return ("" if inline else "\n").join(adf_text(c) for c in children)


def add_comment_guarded(api, key, body, marker):
    """Post a comment without ever doubling it.

    One attempt first. When it fails in a way that may have reached Jira (network error, timeout,
    rate limit, server error), look at the issue's newest comments for `marker` (a line the comment
    carries) before the single retry. A refusal such as 403 or 404 will not change on a retry, so it
    is returned at once.

    -> {ok, status?, error?, reused?}
    """
    first = api.add_comment(key, body)
    if first["ok"]:
        return first
    status = first.get("status") or 0
    if not (status == 0 or status == 429 or status >= 500):
        return first
    api.wait_before_comment_retry(key, first)
    seen = api.recent_comment_text(key)
    if not seen["ok"]:
        return first
    if any(marker in text for text in seen["data"]):
        return {"ok": True, "status": 201, "data": None, "reused": True}
    return api.add_comment(key, body)


def _matching_link(issuelinks, link_type_name, blocker_key):
    if not isinstance(issuelinks, list):
        return None
    want = str(link_type_name).lower()
    side = "inwardIssue" if BLOCKER_IS_INWARD else "outwardIssue"
    for link in issuelinks:
        if not isinstance(link, dict):
            continue
        name = (link.get("type") or {}).get("name")
        if str(name if name is not None else "").lower() == want and (link.get(side) or {}).get("key") == blocker_key:
            return link
    return None


def has_link_between(issuelinks, link_type_name, blocker_key):
    """True when the dependent's `issuelinks` already hold the link link_blocks creates:
    same type, blocker on the side BLOCKER_IS_INWARD puts it. A reversed link does not count."""
    return _matching_link(issuelinks, link_type_name, blocker_key) is not None


def find_link_id(issuelinks, link_type_name, blocker_key):
    """Id of the link has_link_between describes, or None. Used to delete exactly the link
    this skill created, never another link between the same issues."""
    hit = _matching_link(issuelinks, link_type_name, blocker_key)
    return str(hit["id"]) if hit and hit.get("id") is not None else None


def status_category_of(fields):
    """'done' | 'indeterminate' | 'new' | None from a GET issue result's fields."""
    return (((fields or {}).get("status") or {}).get("statusCategory") or {}).get("key")
