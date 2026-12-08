"""Small shared helpers: JSON text, timestamps, file writes, key order."""

import json
import os
from datetime import datetime, timezone


def to_text(value):
    """Text form of a parsed YAML/JSON scalar: None -> "null", True -> "true"."""
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    return str(value)


def json_text(obj):
    """Pretty JSON, two-space indent, non-ASCII kept as is."""
    return json.dumps(obj, indent=2, ensure_ascii=False)


def utc_now():
    return datetime.now(timezone.utc)


def iso(moment):
    """2026-11-03T09:15:02.123Z: UTC, millisecond precision."""
    moment = moment.astimezone(timezone.utc)
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def parse_iso_ms(value):
    """Milliseconds since the epoch for an ISO timestamp, or None when it cannot be read."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        moment = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.timestamp() * 1000


def _is_index_key(key):
    return isinstance(key, str) and key.isascii() and key.isdigit() and (key == "0" or not key.startswith("0"))


def ordered_keys(mapping):
    """Whole-number keys first in numeric order, then the rest in insertion order.

    Story ids are usually "1", "2", ...; this keeps the saved file and the order in
    which removed stories are handled stable whatever order the stories were added in.
    """
    keys = list(mapping.keys())
    index_keys = sorted((k for k in keys if _is_index_key(k)), key=int)
    return index_keys + [k for k in keys if not _is_index_key(k)]


def read_text(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def write_text_atomic(path, text):
    """Write to a temp file, then rename over the target, so a crash never leaves half a file."""
    tmp = f"{path}.tmp-{os.getpid()}"
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
