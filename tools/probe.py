"""Probe Flipper / Wi-Fi Dev Board / host and write state/inventory.json (read-only)."""

from __future__ import annotations

import argparse
import platform
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (
    INVENTORY_PATH,
    load_devboard_local,
    which_or_empty,
    write_json,
)

try:
    from serial.tools import list_ports
    import serial
except ImportError:
    print("pyserial is required. Run: pip install -r requirements.txt", file=sys.stderr)
    raise


FLIPPER_VID = 0x0483
FLIPPER_PID = 0x5740
ESP32_S2_VID = 0x303A
# Espressif USB Serial/JTAG / CDC and common bootloader interfaces
ESP_BOOTLOADER_PIDS = {0x1001, 0x0002, 0x4001}


def list_serial_snapshot() -> list[dict[str, Any]]:
    snapshot: list[dict[str, Any]] = []
    for port_info in list_ports.comports():
        snapshot.append(
            {
                "device": port_info.device,
                "description": port_info.description or "",
                "hwid": port_info.hwid or "",
                "vid": port_info.vid,
                "pid": port_info.pid,
                "manufacturer": port_info.manufacturer or "",
                "product": port_info.product or "",
                "serial_number": port_info.serial_number or "",
            }
        )
    return snapshot


def find_flipper_ports(ports: list[dict[str, Any]]) -> list[str]:
    matches: list[str] = []
    for port_info in ports:
        description = (port_info.get("description") or "").lower()
        product = (port_info.get("product") or "").lower()
        if port_info.get("vid") == FLIPPER_VID and port_info.get("pid") == FLIPPER_PID:
            matches.append(port_info["device"])
            continue
        if "flipper" in description or "flipper" in product:
            matches.append(port_info["device"])
    return matches


def find_devboard_ports(ports: list[dict[str, Any]]) -> dict[str, Any]:
    cdc_ports: list[str] = []
    bootloader_ports: list[str] = []
    for port_info in ports:
        vid = port_info.get("vid")
        pid = port_info.get("pid")
        description = (port_info.get("description") or "").lower()
        product = (port_info.get("product") or "").lower()
        hwid = (port_info.get("hwid") or "").lower()
        looks_espressif = vid == ESP32_S2_VID or "espressif" in description or "espressif" in product
        looks_blackmagic = "blackmagic" in description or "blackmagic" in product or "black magic" in description
        if not (looks_espressif or looks_blackmagic or "303a" in hwid):
            continue
        device = port_info["device"]
        if pid in ESP_BOOTLOADER_PIDS or "bootloader" in description:
            bootloader_ports.append(device)
        else:
            cdc_ports.append(device)
    return {
        "present": bool(cdc_ports or bootloader_ports),
        "cdc_ports": cdc_ports,
        "bootloader_ports": bootloader_ports,
        "in_bootloader": bool(bootloader_ports),
    }


def flipper_cli_command(port_name: str, command: str, timeout_seconds: float = 2.0) -> str:
    with serial.Serial(port_name, baudrate=230400, timeout=0.2) as connection:
        time.sleep(0.15)
        connection.reset_input_buffer()
        connection.write(b"\r\n")
        time.sleep(0.1)
        connection.reset_input_buffer()
        connection.write(f"{command}\r".encode("ascii", errors="ignore"))
        deadline = time.time() + timeout_seconds
        chunks: list[bytes] = []
        while time.time() < deadline:
            waiting = connection.in_waiting
            if waiting:
                chunks.append(connection.read(waiting))
                deadline = time.time() + 0.35
            else:
                time.sleep(0.05)
        return b"".join(chunks).decode("utf-8", errors="replace")


def parse_device_info(raw_text: str) -> dict[str, Any]:
    fields: dict[str, Any] = {"raw_excerpt": raw_text[:2000]}
    patterns = {
        "hardware_model": r"hardware_model\s*:\s*(.+)",
        "hardware_region": r"hardware_region\s*:\s*(.+)",
        "hardware_ver": r"hardware_ver\s*:\s*(.+)",
        "firmware_version": r"firmware_version\s*:\s*(.+)",
        "firmware_commit": r"firmware_commit\s*:\s*(.+)",
        "firmware_branch": r"firmware_branch\s*:\s*(.+)",
        "firmware_origin": r"firmware_origin_fork?\s*:\s*(.+)",
        "firmware_origin_git": r"firmware_origin_git\s*:\s*(.+)",
        "firmware_api_major": r"firmware_api_major\s*:\s*(.+)",
        "firmware_api_minor": r"firmware_api_minor\s*:\s*(.+)",
        "radio_stack": r"radio_stack\s*:\s*(.+)",
        "name": r"name\s*:\s*(.+)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, raw_text, re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            if key in {"firmware_api_major", "firmware_api_minor"}:
                try:
                    fields[key] = int(value)
                    continue
                except ValueError:
                    pass
            fields[key] = value
    if "firmware_api_major" in fields and "firmware_api_minor" in fields:
        fields["firmware_api"] = f"{fields['firmware_api_major']}.{fields['firmware_api_minor']}"
    return fields


def probe_flipper(port_name: str) -> dict[str, Any]:
    result: dict[str, Any] = {
        "present": True,
        "port": port_name,
        "reachable": False,
        "sd_present": None,
        "device_info": {},
        "error": None,
    }
    try:
        info_text = flipper_cli_command(port_name, "device_info", timeout_seconds=2.5)
        result["device_info"] = parse_device_info(info_text)
        result["reachable"] = bool(info_text.strip())
        storage_text = flipper_cli_command(port_name, "storage info /ext", timeout_seconds=2.0)
        lowered = storage_text.lower()
        if "error" in lowered and "not ready" in lowered:
            result["sd_present"] = False
        elif "total" in lowered or "free" in lowered or "/ext" in lowered:
            result["sd_present"] = True
        else:
            result["sd_present"] = None
            result["storage_info_excerpt"] = storage_text[:500]
    except Exception as error:  # noqa: BLE001 - probe must be resilient
        result["error"] = str(error)
    return result


def occupied_pins_when_board_attached() -> list[dict[str, str]]:
    return [
        {"pin": "10", "role": "SWCLK", "claimed_by": "Wi-Fi Dev Board"},
        {"pin": "12", "role": "SWDIO", "claimed_by": "Wi-Fi Dev Board"},
        {"pin": "13", "role": "UART TX", "claimed_by": "Wi-Fi Dev Board"},
        {"pin": "14", "role": "UART RX", "claimed_by": "Wi-Fi Dev Board"},
    ]


def build_inventory() -> dict[str, Any]:
    ports = list_serial_snapshot()
    flipper_ports = find_flipper_ports(ports)
    devboard = find_devboard_ports(ports)
    local = load_devboard_local()
    board_attached = bool(local.get("board_attached", False))
    mode = local.get("mode", "blackmagic")

    flipper_block: dict[str, Any]
    if flipper_ports:
        flipper_block = probe_flipper(flipper_ports[0])
        flipper_block["candidate_ports"] = flipper_ports
    else:
        flipper_block = {
            "present": False,
            "port": None,
            "reachable": False,
            "candidate_ports": [],
            "device_info": {},
            "sd_present": None,
            "error": None,
        }

    return {
        "probed_at": datetime.now(timezone.utc).isoformat(),
        "host": {
            "os": platform.platform(),
            "system": platform.system(),
            "python": platform.python_version(),
            "paths": {
                "python": which_or_empty("python"),
                "ufbt": which_or_empty("ufbt"),
                "git": which_or_empty("git"),
                "mise": which_or_empty("mise"),
            },
            "serial_ports": ports,
        },
        "flipper": flipper_block,
        "devboard": {
            **devboard,
            "board_attached": board_attached,
            "mode": mode,
            "firmware_profile": "blackmagic",
            "notes": local.get("notes", ""),
            "ssid": local.get("ssid"),
            "occupied_pins": occupied_pins_when_board_attached() if board_attached else [],
        },
    }


def print_status(inventory: dict[str, Any]) -> None:
    flipper = inventory.get("flipper", {})
    board = inventory.get("devboard", {})
    print(f"Probed at: {inventory.get('probed_at')}")
    print(
        "Flipper: "
        f"present={flipper.get('present')} port={flipper.get('port')} "
        f"reachable={flipper.get('reachable')} sd={flipper.get('sd_present')}"
    )
    device_info = flipper.get("device_info") or {}
    if device_info.get("firmware_version"):
        print(f"  firmware: {device_info.get('firmware_version')} ({device_info.get('firmware_branch')})")
    print(
        "Dev Board: "
        f"usb_present={board.get('present')} bootloader={board.get('in_bootloader')} "
        f"attached={board.get('board_attached')} mode={board.get('mode')}"
    )
    if board.get("cdc_ports"):
        print(f"  cdc_ports: {', '.join(board['cdc_ports'])}")
    if board.get("occupied_pins"):
        pins = ", ".join(f"{item['pin']}={item['role']}" for item in board["occupied_pins"])
        print(f"  occupied_pins: {pins}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe Flipper ecosystem devices (read-only).")
    parser.add_argument(
        "--status-only",
        action="store_true",
        help="Print existing inventory without re-probing.",
    )
    parser.add_argument(
        "--no-write",
        action="store_true",
        help="Probe and print but do not write inventory.json.",
    )
    arguments = parser.parse_args()

    if arguments.status_only:
        from common import load_json

        inventory = load_json(INVENTORY_PATH)
        if not inventory:
            print("No inventory yet. Run: mise run probe", file=sys.stderr)
            return 1
        print_status(inventory)
        return 0

    inventory = build_inventory()
    print_status(inventory)
    if not arguments.no_write:
        write_json(INVENTORY_PATH, inventory)
        print(f"Wrote {INVENTORY_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
