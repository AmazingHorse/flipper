"""Shared paths and helpers for Flipper workspace tools."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = REPO_ROOT / "state"
INVENTORY_PATH = STATE_DIR / "inventory.json"
INVENTORY_EXAMPLE_PATH = STATE_DIR / "inventory.example.json"
DEVBOARD_LOCAL_PATH = STATE_DIR / "devboard.local.json"
PAYLOAD_EXT = REPO_ROOT / "payload" / "ext"
ASSETS_INFRARED = REPO_ROOT / "assets" / "infrared"
MANIFEST_PATH = REPO_ROOT / "payload" / "manifest.toml"
HOST_GENERATED = REPO_ROOT / "host" / "generated"
HOST_TEMPLATES = REPO_ROOT / "host" / "templates"
CACHE_IRDB = REPO_ROOT / ".cache" / "Flipper-IRDB"
IRDB_UPSTREAM = "https://github.com/logickworkshop/Flipper-IRDB.git"


def ensure_state_directory() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)


def load_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, payload: dict[str, Any]) -> None:
    ensure_state_directory()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")


def file_md5_hex(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_text_if_changed(path: Path, content: str) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = content.encode("utf-8")
    if path.is_file():
        existing = path.read_bytes()
        if existing == encoded:
            return False
    path.write_bytes(encoded)
    return True


def load_devboard_local() -> dict[str, Any]:
    return load_json(DEVBOARD_LOCAL_PATH)


def which_or_empty(command_name: str) -> str:
    from shutil import which

    found = which(command_name)
    return found or ""


def repo_relative(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO_ROOT)).replace("\\", "/")
    except ValueError:
        return str(path)
