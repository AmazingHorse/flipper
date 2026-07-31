"""Download curated Flipper Lab FAPs for the device API into payload/ext/apps."""

from __future__ import annotations

import argparse
import hashlib
import json
import ssl
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import INVENTORY_PATH, PAYLOAD_EXT, REPO_ROOT, load_json, repo_relative, write_text_if_changed

CATALOG_BASE = "https://catalog.flipperzero.one/api/v0/0"
CATALOG_BUILD_BASE = "https://catalog.flipperzero.one/api/v0/1"
APPS_MANIFEST = REPO_ROOT / "payload" / "apps.toml"
USER_AGENT = "flipper-monorepo-apps-fetch/1.0"


def catalog_get(url: str) -> Any:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    context = ssl.create_default_context()
    with urllib.request.urlopen(request, context=context, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))


def catalog_download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    context = ssl.create_default_context()
    with urllib.request.urlopen(request, context=context, timeout=120) as response:
        return response.read()


def load_apps_manifest() -> dict[str, Any]:
    with APPS_MANIFEST.open("rb") as handle:
        return tomllib.load(handle)


def list_catalog_apps() -> dict[str, dict[str, Any]]:
    apps = catalog_get(f"{CATALOG_BASE}/application?limit=500")
    return {app["alias"]: app for app in apps if app.get("alias")}


def resolve_api_version(explicit: str | None) -> str:
    if explicit:
        return explicit
    inventory = load_json(INVENTORY_PATH)
    flipper = inventory.get("flipper") or {}
    device_info = flipper.get("device_info") or {}
    # Prefer structured fields if probe stored them; else parse raw excerpt.
    major = device_info.get("firmware_api_major")
    minor = device_info.get("firmware_api_minor")
    if major is not None and minor is not None:
        return f"{major}.{minor}"
    raw = device_info.get("raw_excerpt") or ""
    import re

    major_match = re.search(r"firmware_api_major\s*:\s*(\d+)", raw)
    minor_match = re.search(r"firmware_api_minor\s*:\s*(\d+)", raw)
    if major_match and minor_match:
        return f"{major_match.group(1)}.{minor_match.group(1)}"
    return "87.1"


def version_id_of(app: dict[str, Any]) -> str:
    current = app.get("current_version")
    if isinstance(current, dict):
        return str(current["_id"])
    return str(current)


def current_build_api(app: dict[str, Any]) -> str | None:
    current = app.get("current_version")
    if not isinstance(current, dict):
        return None
    build = current.get("current_build") or {}
    sdk = build.get("sdk") or {}
    return sdk.get("api")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch_app(
    alias: str,
    category: str,
    *,
    api_version: str,
    force: bool,
) -> Path:
    apps = list_catalog_apps()
    if alias not in apps:
        raise KeyError(f"Alias not found in catalog: {alias}")
    app = apps[alias]
    version_id = version_id_of(app)
    build_api = current_build_api(app)
    if build_api and build_api.split(".")[0] != api_version.split(".")[0]:
        print(
            f"Warning: {alias} current_build API {build_api} vs requested {api_version}",
            file=sys.stderr,
        )

    build_url = (
        f"{CATALOG_BUILD_BASE}/application/version/{version_id}/build/f7/{api_version}"
    )
    try:
        blob = catalog_download(build_url)
    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"Failed to download {alias} for API {api_version}: HTTP {error.code}"
        ) from error

    if len(blob) < 64 or blob[:4] == b"<!DO" or blob[:1] == b"{":
        raise RuntimeError(f"Download for {alias} does not look like a FAP ({len(blob)} bytes)")

    destination_dir = PAYLOAD_EXT / "apps" / category
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / f"{alias}.fap"
    if destination.is_file() and not force:
        existing = destination.read_bytes()
        if existing == blob:
            print(f"SKIP {repo_relative(destination)} (identical)")
            return destination

    expected_hash = None
    current = app.get("current_version")
    if isinstance(current, dict):
        build = current.get("current_build") or {}
        expected_hash = build.get("fap_hash")
    if expected_hash:
        actual = sha256_hex(blob)
        if actual != expected_hash:
            print(
                f"Warning: {alias} sha256 mismatch catalog={expected_hash} actual={actual}",
                file=sys.stderr,
            )

    destination.write_bytes(blob)
    meta = {
        "alias": alias,
        "name": (app.get("current_version") or {}).get("name")
        if isinstance(app.get("current_version"), dict)
        else alias,
        "version": (app.get("current_version") or {}).get("version")
        if isinstance(app.get("current_version"), dict)
        else None,
        "api": api_version,
        "catalog_app_id": app.get("_id"),
        "catalog_version_id": version_id,
        "sha256": sha256_hex(blob),
        "bytes": len(blob),
        "source": build_url,
    }
    write_text_if_changed(
        destination.with_suffix(".fap.json"),
        json.dumps(meta, indent=2, sort_keys=True) + "\n",
    )
    print(f"GET  {alias} -> {repo_relative(destination)} ({len(blob)} bytes, api {api_version})")
    return destination


def search_apps(query: str, limit: int) -> list[dict[str, Any]]:
    tokens = [token.lower() for token in query.split() if token]
    apps = list(list_catalog_apps().values())
    matches: list[dict[str, Any]] = []
    for app in apps:
        current = app.get("current_version") if isinstance(app.get("current_version"), dict) else {}
        haystack = " ".join(
            [
                str(app.get("alias") or ""),
                str(current.get("name") or ""),
                str(current.get("short_description") or ""),
                str(app.get("author") or ""),
            ]
        ).lower()
        if tokens and not all(token in haystack for token in tokens):
            continue
        matches.append(
            {
                "alias": app.get("alias"),
                "name": current.get("name"),
                "short_description": current.get("short_description"),
                "api": ((current.get("current_build") or {}).get("sdk") or {}).get("api"),
                "version": current.get("version"),
            }
        )
    matches.sort(key=lambda item: (item.get("alias") or ""))
    return matches[:limit]


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch curated Lab FAPs into payload/ext/apps.")
    parser.add_argument(
        "--api",
        help="Target FAP API (default: from inventory probe, else 87.1).",
    )
    parser.add_argument("--force", action="store_true", help="Rewrite even if bytes match.")
    parser.add_argument(
        "--only",
        action="append",
        default=[],
        help="Only fetch these aliases (repeatable). Default: all in payload/apps.toml.",
    )
    parser.add_argument(
        "--search",
        help="Search catalog aliases/names/descriptions instead of downloading.",
    )
    parser.add_argument("--limit", type=int, default=40)
    arguments = parser.parse_args()

    try:
        if arguments.search:
            for item in search_apps(arguments.search, arguments.limit):
                print(
                    f"{item['alias']:28} api={item.get('api') or '?':5} "
                    f"v{item.get('version') or '?'}  {item.get('name') or ''} — "
                    f"{item.get('short_description') or ''}"
                )
            return 0

        manifest = load_apps_manifest()
        api_version = resolve_api_version(arguments.api)
        wanted = set(arguments.only) if arguments.only else None
        errors = 0
        for entry in manifest.get("apps", []):
            alias = entry["alias"]
            if wanted is not None and alias not in wanted:
                continue
            category = entry.get("category", "GPIO")
            try:
                fetch_app(alias, category, api_version=api_version, force=arguments.force)
            except Exception as error:  # noqa: BLE001
                errors += 1
                print(f"ERROR {alias}: {error}", file=sys.stderr)
        return 1 if errors else 0
    except Exception as error:  # noqa: BLE001
        print(f"apps_fetch failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
