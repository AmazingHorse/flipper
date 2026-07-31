"""Hash-skip USB sync of payload/ext (and assets infrared) to Flipper /ext."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (
    ASSETS_INFRARED,
    INVENTORY_PATH,
    PAYLOAD_EXT,
    file_md5_hex,
    load_json,
    repo_relative,
)

try:
    import serial
except ImportError:
    print("pyserial is required. Run: pip install -r requirements.txt", file=sys.stderr)
    raise


CHUNK_SIZE = 512
SKIP_NAMES = {".gitkeep", ".gitignore", "README.md"}


class FlipperStorageCli:
    def __init__(self, port_name: str) -> None:
        self.port_name = port_name
        self.connection = serial.Serial(port_name, baudrate=230400, timeout=0.25)
        time.sleep(0.2)
        self._drain()
        self._write_line("")
        time.sleep(0.1)
        self._drain()

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> FlipperStorageCli:
        return self

    def __exit__(self, *_arguments: object) -> None:
        self.close()

    def _drain(self) -> str:
        chunks: list[bytes] = []
        while self.connection.in_waiting:
            chunks.append(self.connection.read(self.connection.in_waiting))
            time.sleep(0.02)
        return b"".join(chunks).decode("utf-8", errors="replace")

    def _write_line(self, line: str) -> None:
        self.connection.write(f"{line}\r".encode("ascii", errors="ignore"))

    def command(self, line: str, settle_seconds: float = 0.4) -> str:
        self._drain()
        self._write_line(line)
        deadline = time.time() + settle_seconds
        chunks: list[bytes] = []
        while time.time() < deadline:
            waiting = self.connection.in_waiting
            if waiting:
                chunks.append(self.connection.read(waiting))
                deadline = time.time() + 0.25
            else:
                time.sleep(0.03)
        return b"".join(chunks).decode("utf-8", errors="replace")

    def mkdir(self, flipper_path: str) -> None:
        response = self.command(f"storage mkdir {flipper_path}", settle_seconds=0.5)
        lowered = response.lower()
        if "error" in lowered and "exist" not in lowered:
            # Directory may already exist; Flipper often reports that as an error.
            if "file exists" not in lowered and "exists" not in lowered:
                raise RuntimeError(f"mkdir failed for {flipper_path}: {response.strip()}")

    def ensure_directory(self, flipper_path: str) -> None:
        parts = [part for part in flipper_path.strip("/").split("/") if part]
        current = ""
        for part in parts:
            current = f"{current}/{part}"
            self.mkdir(current)

    def md5(self, flipper_path: str) -> str | None:
        response = self.command(f"storage md5 {flipper_path}", settle_seconds=0.8)
        for token in response.replace("\r", "\n").split():
            cleaned = token.strip().lower()
            if len(cleaned) == 32 and all(character in "0123456789abcdef" for character in cleaned):
                return cleaned
        if "error" in response.lower():
            return None
        return None

    def remove_file(self, flipper_path: str) -> None:
        self.command(f"storage remove {flipper_path}", settle_seconds=0.4)

    def send_file(self, local_path: Path, flipper_path: str) -> None:
        data = local_path.read_bytes()
        parent = str(Path(flipper_path).parent).replace("\\", "/")
        if not parent.startswith("/"):
            parent = f"/{parent}"
        self.ensure_directory(parent)
        # Replace existing file to avoid append semantics.
        self.remove_file(flipper_path)
        offset = 0
        while offset < len(data):
            chunk = data[offset : offset + CHUNK_SIZE]
            header = self.command(
                f"storage write_chunk {flipper_path} {len(chunk)}",
                settle_seconds=0.35,
            )
            if "ready" not in header.lower() and "error" in header.lower():
                raise RuntimeError(f"write_chunk rejected for {flipper_path}: {header.strip()}")
            self.connection.write(chunk)
            time.sleep(0.05)
            self._drain()
            offset += len(chunk)


def collect_sync_items() -> list[tuple[Path, str]]:
    items: list[tuple[Path, str]] = []

    if ASSETS_INFRARED.is_dir():
        for path in sorted(ASSETS_INFRARED.rglob("*")):
            if not path.is_file() or path.name in SKIP_NAMES:
                continue
            relative = path.relative_to(ASSETS_INFRARED).as_posix()
            items.append((path, f"/ext/infrared/{relative}"))

    if PAYLOAD_EXT.is_dir():
        for path in sorted(PAYLOAD_EXT.rglob("*")):
            if not path.is_file() or path.name in SKIP_NAMES:
                continue
            # Avoid double-shipping infrared if mirrored under payload/ext/infrared
            relative = path.relative_to(PAYLOAD_EXT).as_posix()
            if relative.startswith("infrared/"):
                continue
            items.append((path, f"/ext/{relative}"))

    return items


def resolve_port(explicit_port: str | None) -> str:
    if explicit_port:
        return explicit_port
    inventory = load_json(INVENTORY_PATH)
    flipper = inventory.get("flipper") or {}
    port_name = flipper.get("port")
    if not port_name:
        raise RuntimeError("No Flipper port in inventory. Connect Flipper and run: mise run probe")
    if not flipper.get("reachable", True):
        print("Warning: last probe marked Flipper unreachable; trying anyway.", file=sys.stderr)
    return str(port_name)


def sync_files(port_name: str, force: bool, dry_run: bool) -> int:
    items = collect_sync_items()
    if not items:
        print("Nothing to sync.")
        return 0

    uploaded = 0
    skipped = 0

    if dry_run:
        for local_path, flipper_path in items:
            print(f"DRY {repo_relative(local_path)} -> {flipper_path}")
        return 0

    with FlipperStorageCli(port_name) as storage:
        for local_path, flipper_path in items:
            local_hash = file_md5_hex(local_path)
            remote_hash = None if force else storage.md5(flipper_path)
            if remote_hash and remote_hash.lower() == local_hash.lower():
                print(f"SKIP {flipper_path}")
                skipped += 1
                continue
            print(f"PUT  {repo_relative(local_path)} -> {flipper_path}")
            storage.send_file(local_path, flipper_path)
            uploaded += 1

    print(f"Done. uploaded={uploaded} skipped={skipped}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="USB hash-skip sync to Flipper /ext.")
    parser.add_argument("--port", help="Override serial port from inventory.")
    parser.add_argument("--force", action="store_true", help="Upload even when MD5 matches.")
    parser.add_argument("--dry-run", action="store_true", help="List planned transfers only.")
    arguments = parser.parse_args()

    try:
        port_name = resolve_port(arguments.port)
        return sync_files(port_name, force=arguments.force, dry_run=arguments.dry_run)
    except Exception as error:  # noqa: BLE001
        print(f"sync failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
