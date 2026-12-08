"""Loads Jira settings from the project-root .env only.

The file is parsed into a plain dict; os.environ is neither read nor modified, so
tooling secrets stay apart from application secrets and shell variables.
"""

import os
import re
from urllib.parse import urlsplit

from .util import read_text

REQUIRED_KEYS = ["JIRA_BASE_URL", "JIRA_EMAIL", "JIRA_API_TOKEN"]


def find_project_root(start=None):
    """Nearest folder at or above this script that holds `_snap/`; the current folder otherwise.

    The skill is installed under several tool folders (.claude/skills, _snap/skills, ...),
    each at a different depth, so the root is searched for, not counted.
    """
    here = os.path.abspath(start or os.path.dirname(__file__))
    current = here
    while True:
        if os.path.isdir(os.path.join(current, "_snap")):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            return os.getcwd()
        current = parent


PROJECT_ROOT = find_project_root()

_ENV_LINE = re.compile(
    r"""^\s*(?:export\s+)?([A-Za-z0-9_.-]+)(?:\s*=\s*?|:\s+?)"""
    r"""(\s*'(?:\\'|[^'])*'|\s*"(?:\\"|[^"])*"|\s*`(?:\\`|[^`])*`|[^#\r\n]+)?\s*(?:#.*)?$""",
    re.M,
)


def parse_env(text):
    """KEY=value lines, optional `export`, # comments, single/double/backtick quotes."""
    out = {}
    for match in _ENV_LINE.finditer(text.replace("\r\n", "\n").replace("\r", "\n")):
        value = (match.group(2) or "").strip()
        quote = value[:1]
        if len(value) >= 2 and quote in "'\"`" and value.endswith(quote):
            value = value[1:-1]
            if quote == '"':
                value = value.replace("\\n", "\n").replace("\\r", "\r")
        out[match.group(1)] = value
    return out


def load_config(root=None):
    """-> {ok, envPath, exists, missing, config, error?}"""
    root = PROJECT_ROOT if root is None else root
    env_path = os.path.join(root, ".env")
    if not os.path.exists(env_path):
        return {"ok": False, "envPath": env_path, "exists": False, "missing": list(REQUIRED_KEYS), "config": None}
    try:
        values = parse_env(read_text(env_path))
    except (OSError, UnicodeDecodeError) as err:
        return {
            "ok": False, "envPath": env_path, "exists": True, "missing": list(REQUIRED_KEYS), "config": None,
            "error": f"Could not read .env: {err}",
        }

    def get(key):
        value = values.get(key)
        return value.strip() if isinstance(value, str) else ""

    missing = [k for k in REQUIRED_KEYS if not get(k)]
    if missing:
        return {"ok": False, "envPath": env_path, "exists": True, "missing": missing, "config": None}
    try:
        parsed = urlsplit(get("JIRA_BASE_URL"))
        valid = parsed.scheme == "https" and bool(parsed.hostname)
    except ValueError:
        valid = False
    if not valid:
        return {
            "ok": False, "envPath": env_path, "exists": True, "missing": [], "config": None,
            "error": f"JIRA_BASE_URL in {env_path} must be an https:// URL such as https://<org>.atlassian.net",
        }

    labels = get("JIRA_LABELS")
    config = {
        "baseUrl": get("JIRA_BASE_URL").rstrip("/"),
        "email": get("JIRA_EMAIL"),
        "token": get("JIRA_API_TOKEN"),
        "storyType": get("JIRA_STORY_ISSUE_TYPE") or "Story",
        "epicType": get("JIRA_EPIC_ISSUE_TYPE") or "Epic",
        "blocksLinkType": get("JIRA_BLOCKS_LINK_TYPE") or "Blocks",
        "extraLabels": [s.strip() for s in labels.split(",") if s.strip()] if labels else [],
        # SNAP comments on the epic and the stories it creates; JIRA_COMMENTS=false turns them off
        "comments": get("JIRA_COMMENTS").lower() not in ("false", "0", "no", "off"),
    }
    return {"ok": True, "envPath": env_path, "exists": True, "missing": [], "config": config}


def host_of(base_url):
    try:
        parsed = urlsplit(base_url)
        if not parsed.hostname:
            return base_url
        return parsed.hostname + (f":{parsed.port}" if parsed.port else "")
    except ValueError:
        return base_url
