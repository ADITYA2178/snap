#!/usr/bin/env python3
"""Where the context lake lives.

One place answers "where is the lake?" so no tool carries a path of its own.
The answer comes from `preferences.output_root` in snapct/config.yaml. A relative
value is resolved against the snapct/ folder (the folder that holds config.yaml),
so the default `../_snap-output/context` lands at
<workspace root>/_snap-output/context/.

Standard library only — config.yaml is read line by line, not parsed, so this
works where PyYAML is not installed.

    from lake_paths import lake_root, lake_path
    root = lake_root()                       # Path to the lake
    cache = lake_path(".cache", "repo-map.json")

    python lake_paths.py                     # print the resolved lake root
    python lake_paths.py --config PATH       # read a different config.yaml
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Optional, Union

DEFAULT_OUTPUT_ROOT = "../_snap-output/context"

# snapct/tools/lake_paths.py -> snapct/
SNAPCT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = SNAPCT_DIR / "config.yaml"

_KEY = re.compile(r"""^\s*output_root\s*:\s*(?P<v>.*?)\s*$""")


def _unquote(value: str) -> str:
    value = value.split(" #", 1)[0].strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def read_output_root(config: Optional[Union[str, Path]] = None) -> str:
    """The raw `output_root` string from config.yaml, or the default."""
    path = Path(config) if config else DEFAULT_CONFIG
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return DEFAULT_OUTPUT_ROOT
    for line in text.splitlines():
        if line.lstrip().startswith("#"):
            continue
        m = _KEY.match(line)
        if m:
            value = _unquote(m.group("v"))
            if value and not value.startswith("["):
                return value
    return DEFAULT_OUTPUT_ROOT


def lake_root(config: Optional[Union[str, Path]] = None) -> Path:
    """Absolute path of the lake. A relative `output_root` is taken from the
    folder that holds config.yaml."""
    cfg = Path(config) if config else DEFAULT_CONFIG
    raw = Path(read_output_root(cfg)).expanduser()
    base = cfg.resolve().parent
    return (raw if raw.is_absolute() else base / raw).resolve()


def lake_path(*parts: str, config: Optional[Union[str, Path]] = None) -> Path:
    """A path inside the lake."""
    return lake_root(config).joinpath(*parts)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Print the resolved context lake root.")
    p.add_argument("--config", default=None, help="config.yaml to read")
    args = p.parse_args(argv)
    print(lake_root(args.config))
    return 0


if __name__ == "__main__":
    sys.exit(main())
