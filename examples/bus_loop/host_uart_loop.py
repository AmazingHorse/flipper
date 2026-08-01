#!/usr/bin/env python3
"""Drive the bus_loop PING/PONG framing over a serial port (Flipper USB-UART)."""

from __future__ import annotations

import argparse
import sys
import time

try:
    import serial
except ImportError:
    print("pyserial required. From repo root: mise run install", file=sys.stderr)
    raise SystemExit(1)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Send PING over Flipper USB-UART (or any serial) using bus_loop framing."
    )
    parser.add_argument(
        "--port",
        required=True,
        help="Serial port (from mise run probe), e.g. COM3 or /dev/ttyACM0",
    )
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument(
        "--once",
        action="store_true",
        help="Send one PING, print reply, exit.",
    )
    arguments = parser.parse_args()

    with serial.Serial(arguments.port, arguments.baud, timeout=1) as link:
        time.sleep(0.2)
        link.reset_input_buffer()

        def exchange(line: str) -> str:
            payload = (line.rstrip("\r\n") + "\n").encode("ascii", errors="replace")
            link.write(payload)
            link.flush()
            reply = link.readline().decode("ascii", errors="replace")
            return reply

        if arguments.once:
            print(exchange("PING"), end="")
            return 0

        print(f"Connected {arguments.port} @ {arguments.baud}. Type lines (PING). Ctrl+C to quit.")
        try:
            while True:
                user_line = input("> ").strip()
                if not user_line:
                    continue
                print(exchange(user_line), end="")
        except KeyboardInterrupt:
            print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
