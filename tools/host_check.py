#!/usr/bin/env python3
"""Verify host companion CLIs available via mise (cross-platform)."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class CompanionTool:
    name: str
    binary: str
    version_args: tuple[str, ...]
    required: bool
    notes: str


COMPANIONS: tuple[CompanionTool, ...] = (
    CompanionTool(
        name="openocd",
        binary="openocd",
        version_args=("--version",),
        required=True,
        notes="CMSIS-DAP / Dev Board USB debug (xPack via mise)",
    ),
    CompanionTool(
        name="avrdude",
        binary="avrdude",
        version_args=("-v",),
        required=True,
        notes="AVR ISP FAP companion",
    ),
    CompanionTool(
        name="arm-none-eabi-gdb",
        binary="arm-none-eabi-gdb",
        version_args=("--version",),
        required=True,
        notes="GDB for Black Magic / OpenOCD (from gcc-arm-none-eabi)",
    ),
    CompanionTool(
        name="arm-none-eabi-gcc",
        binary="arm-none-eabi-gcc",
        version_args=("--version",),
        required=False,
        notes="Build/debug ARM targets you probe via Flipper or Dev Board",
    ),
)


OPTIONAL_GUI = (
    (
        "pulseview",
        "PulseView GUI — not installed by mise. "
        "Windows: winget install PulseView (or sigrok.org). "
        "Linux/WSL: sudo apt install pulseview. "
        "macOS: brew install --cask pulseview.",
    ),
)


def run_version(binary: str, version_args: tuple[str, ...]) -> tuple[bool, str]:
    resolved = shutil.which(binary)
    if not resolved:
        return False, f"not on PATH ({binary})"
    try:
        completed = subprocess.run(
            [binary, *version_args],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except OSError as error:
        return False, str(error)
    combined = (completed.stdout or "") + (completed.stderr or "")
    first_line = next((line.strip() for line in combined.splitlines() if line.strip()), "")
    # avrdude -v exits non-zero without -c; still prints version
    if first_line:
        return True, first_line
    if completed.returncode == 0:
        return True, resolved
    return False, f"exit {completed.returncode}: {combined[:200]}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check host companion tools (mise PATH).")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail if any required companion is missing.",
    )
    arguments = parser.parse_args()

    print("Host companions (expect mise-activated shell / `mise run …`)")
    print("============================================================")
    missing_required = 0
    for tool in COMPANIONS:
        ok, detail = run_version(tool.binary, tool.version_args)
        marker = "OK  " if ok else ("MISS" if tool.required else "opt ")
        if not ok and tool.required:
            missing_required += 1
        print(f"  [{marker}] {tool.name:22} {detail}")
        print(f"         {tool.notes}")

    print()
    print("Optional GUI (manual)")
    print("---------------------")
    for binary, notes in OPTIONAL_GUI:
        resolved = shutil.which(binary)
        marker = "OK  " if resolved else "opt "
        detail = resolved or "not on PATH"
        print(f"  [{marker}] {binary:22} {detail}")
        print(f"         {notes}")

    print()
    if missing_required:
        print(
            f"{missing_required} required tool(s) missing. "
            "Run: mise install && mise run host:bootstrap",
            file=sys.stderr,
        )
        return 1 if arguments.strict else 0
    print("Required CLI companions look good.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
