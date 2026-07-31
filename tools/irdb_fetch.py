"""Sparse-fetch paths from upstream Flipper-IRDB into .cache/, then curate into assets/infrared."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ASSETS_INFRARED, CACHE_IRDB, IRDB_UPSTREAM, REPO_ROOT, repo_relative


def run_git(arguments: list[str], cwd: Path | None = None) -> None:
    completed = subprocess.run(
        ["git", *arguments],
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        message = completed.stderr.strip() or completed.stdout.strip() or "git failed"
        raise RuntimeError(message)


def ensure_sparse_clone() -> None:
    CACHE_IRDB.parent.mkdir(parents=True, exist_ok=True)
    if (CACHE_IRDB / ".git").is_dir():
        run_git(["fetch", "--depth", "1", "origin", "main"], cwd=CACHE_IRDB)
        run_git(["checkout", "main"], cwd=CACHE_IRDB)
        run_git(["pull", "--ff-only"], cwd=CACHE_IRDB)
        return
    if CACHE_IRDB.exists():
        shutil.rmtree(CACHE_IRDB)
    run_git(
        [
            "clone",
            "--depth",
            "1",
            "--filter=blob:none",
            "--sparse",
            IRDB_UPSTREAM,
            str(CACHE_IRDB),
        ],
        cwd=REPO_ROOT,
    )


def sparse_checkout_paths(cone_paths: list[str]) -> None:
    ensure_sparse_clone()
    run_git(["sparse-checkout", "set", *cone_paths], cwd=CACHE_IRDB)


def curate_file(relative_path: str) -> Path:
    source = CACHE_IRDB / relative_path
    if not source.is_file():
        raise FileNotFoundError(f"Missing in sparse cache: {relative_path}")
    destination = ASSETS_INFRARED / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sparse-fetch Flipper-IRDB paths into .cache and optionally curate into assets/infrared."
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="Cone paths relative to IRDB root, e.g. TVs/LG or TVs/LG/LG_55LB870V_ZA.ir",
    )
    parser.add_argument(
        "--curate",
        action="store_true",
        help="Copy matched .ir files under the given paths into assets/infrared/.",
    )
    arguments = parser.parse_args()

    cone_dirs: list[str] = []
    for path_text in arguments.paths:
        normalized = path_text.replace("\\", "/").strip("/")
        if normalized.endswith(".ir"):
            cone_dirs.append(str(Path(normalized).parent).replace("\\", "/"))
        else:
            cone_dirs.append(normalized)
    unique_cones = sorted(set(cone_dirs))

    try:
        sparse_checkout_paths(unique_cones)
    except RuntimeError as error:
        print(f"irdb fetch failed: {error}", file=sys.stderr)
        return 1

    print(f"Sparse cache ready at {repo_relative(CACHE_IRDB)}")
    print(f"Checked out cones: {', '.join(unique_cones)}")

    if not arguments.curate:
        return 0

    curated: list[Path] = []
    for path_text in arguments.paths:
        normalized = path_text.replace("\\", "/").strip("/")
        candidate = CACHE_IRDB / normalized
        if candidate.is_file() and candidate.suffix.lower() == ".ir":
            curated.append(curate_file(normalized))
            continue
        if candidate.is_dir():
            for ir_file in sorted(candidate.rglob("*.ir")):
                relative = ir_file.relative_to(CACHE_IRDB).as_posix()
                curated.append(curate_file(relative))

    if not curated:
        print("No .ir files curated.", file=sys.stderr)
        return 1

    for path in curated:
        print(f"Curated {repo_relative(path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
