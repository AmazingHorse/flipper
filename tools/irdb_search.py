"""Search upstream Flipper-IRDB (and other configured catalogs) for on-demand paths."""

from __future__ import annotations

import argparse
import json
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import CACHE_IRDB, repo_relative

# Public catalogs this workspace can search on demand.
CATALOGS: dict[str, dict[str, str]] = {
    "irdb": {
        "label": "Flipper-IRDB",
        "owner": "logickworkshop",
        "repo": "Flipper-IRDB",
        "branch": "main",
        "extension": ".ir",
    },
}

USER_AGENT = "flipper-monorepo-irdb-search/1.0"


def fetch_recursive_tree(owner: str, repo: str, branch: str) -> list[dict]:
    """List all paths via GitHub Trees API (no full clone required)."""
    encoded_ref = urllib.parse.quote(branch, safe="")
    url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{encoded_ref}?recursive=1"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    context = ssl.create_default_context()
    try:
        with urllib.request.urlopen(request, context=context, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API HTTP {error.code}: {body[:500]}") from error
    except urllib.error.URLError as error:
        raise RuntimeError(f"GitHub API network error: {error}") from error

    if payload.get("truncated"):
        print("Warning: GitHub tree listing was truncated; results may be incomplete.", file=sys.stderr)

    return [entry for entry in payload.get("tree", []) if entry.get("type") == "blob"]


def list_from_local_cache(extension: str) -> list[str]:
    if not CACHE_IRDB.is_dir():
        return []
    paths: list[str] = []
    for path in CACHE_IRDB.rglob(f"*{extension}"):
        if ".git" in path.parts:
            continue
        paths.append(path.relative_to(CACHE_IRDB).as_posix())
    return paths


def normalize_query_tokens(query: str) -> list[str]:
    return [token.lower() for token in query.replace("\\", "/").split() if token]


def path_matches(path: str, tokens: list[str]) -> bool:
    haystack = path.lower()
    return all(token in haystack for token in tokens)


def search_catalog(
    catalog_key: str,
    query: str,
    *,
    limit: int,
    local_only: bool,
) -> list[str]:
    catalog = CATALOGS[catalog_key]
    extension = catalog["extension"]
    tokens = normalize_query_tokens(query)
    if not tokens:
        raise ValueError("Query must contain at least one token")

    candidates: list[str]
    if local_only:
        candidates = list_from_local_cache(extension)
        source = f"local cache ({repo_relative(CACHE_IRDB)})"
    else:
        blobs = fetch_recursive_tree(catalog["owner"], catalog["repo"], catalog["branch"])
        candidates = [
            entry["path"].replace("\\", "/")
            for entry in blobs
            if entry.get("path", "").lower().endswith(extension)
        ]
        source = f"github:{catalog['owner']}/{catalog['repo']}@{catalog['branch']}"

    matches = [path for path in candidates if path_matches(path, tokens)]
    matches.sort(key=lambda path: (path.count("/"), path.lower()))
    print(f"Searched {source} ({len(candidates)} {extension} files); {len(matches)} match(es)")
    return matches[:limit]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Search upstream catalogs (default: Flipper-IRDB) for files to fetch."
    )
    parser.add_argument("query", help="Tokens matched against paths (AND), e.g. 'LG 55LB870'")
    parser.add_argument(
        "--catalog",
        default="irdb",
        choices=sorted(CATALOGS.keys()),
        help="Which upstream catalog to search (default: irdb).",
    )
    parser.add_argument("--limit", type=int, default=40, help="Max results to print (default 40).")
    parser.add_argument(
        "--local-only",
        action="store_true",
        help="Search only .cache/Flipper-IRDB (no GitHub API).",
    )
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="After search, sparse-fetch and curate the first match into assets/infrared.",
    )
    parser.add_argument(
        "--fetch-all",
        action="store_true",
        help="Sparse-fetch and curate all printed matches (respects --limit).",
    )
    arguments = parser.parse_args()

    try:
        matches = search_catalog(
            arguments.catalog,
            arguments.query,
            limit=arguments.limit,
            local_only=arguments.local_only,
        )
    except Exception as error:  # noqa: BLE001
        print(f"search failed: {error}", file=sys.stderr)
        return 1

    if not matches:
        print("No matches.")
        return 1

    for index, path in enumerate(matches, start=1):
        print(f"{index:3}. {path}")

    if arguments.fetch or arguments.fetch_all:
        if arguments.catalog != "irdb":
            print("--fetch is only implemented for catalog=irdb", file=sys.stderr)
            return 1
        from irdb_fetch import curate_file, sparse_checkout_paths

        targets = matches if arguments.fetch_all else matches[:1]
        cone_dirs = sorted({str(Path(path).parent).replace("\\", "/") for path in targets})
        try:
            sparse_checkout_paths(cone_dirs)
            for path in targets:
                curated = curate_file(path)
                print(f"Curated {repo_relative(curated)}")
        except Exception as error:  # noqa: BLE001
            print(f"fetch after search failed: {error}", file=sys.stderr)
            return 1

    print("Next: mise run irdb:fetch -- <path> --curate   (or re-run search with --fetch)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
