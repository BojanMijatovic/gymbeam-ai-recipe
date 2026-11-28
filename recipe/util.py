"""Small shared helpers: time, hashing, atomic JSON/text writes, YAML loading."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import yaml

TZ = ZoneInfo("Europe/Zagreb")


def now_iso() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


def run_id_now(brand_slug: str) -> str:
    return f"{datetime.now(TZ):%Y%m%d-%H%M}_{brand_slug}"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def sha256_text(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_text_atomic(path: Path, text: str) -> None:
    """Write to a temp file in the same folder, then rename (S00 §3)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def dump_json(data: Any) -> str:
    """Deterministic JSON: sorted keys, 2-space indent, UTF-8 kept readable."""
    return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False, default=str) + "\n"


def write_json_atomic(path: Path, data: Any) -> None:
    write_text_atomic(path, dump_json(data))


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


_IG_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
_IG_EPOCH_MS = 1314220021721   # an Instagram media ID carries its creation time: ms since this epoch, in the top bits


def media_time(url: str, tz: str = "Europe/Zagreb") -> datetime | None:
    """When an Instagram post was published, decoded from the shortcode in its link (no request to Instagram).
    Used to check a link against its screenshot and to measure the brand's posting times."""
    import re

    m = re.search(r"/(?:p|reel|tv)/([A-Za-z0-9_-]{11})", url or "")
    if not m:
        return None
    n = 0
    for ch in m.group(1):
        n = n * 64 + _IG_ALPHABET.index(ch)
    return datetime.fromtimestamp(((n >> 23) + _IG_EPOCH_MS) / 1000, ZoneInfo(tz))


def read_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))
