#!/usr/bin/env python3
"""Boot an Otter ISO headlessly and check that the desktop appears.

Waits for the boot menu, presses Enter, and compares screenshots with the
Riverbend wallpaper. Passing means the bootloader, kernel, login, and Xfce
session all worked. It then photographs `otter` in a terminal, optional idle
memory use, and the login screen for a person to check. Screenshots are kept
either way.

Needs: qemu-system-x86 librsvg2-bin imagemagick, and ovmf for --uefi.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import vm

INTERVAL = 10  # seconds between screenshots
SETTLE = 20  # seconds for the panel and welcome window to finish drawing
MEMORY_COMMAND = "clear; free -m; ps -eo rss,comm --sort=-rss | head -18"


def boot_and_watch(args: argparse.Namespace) -> bool:
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        qmp_path = Path(tmp) / "qmp.sock"
        raw = Path(tmp) / "shot.ppm"
        proc = subprocess.Popen(vm.qemu_command(qmp_path, args.uefi, args.memory, iso=args.iso))
        try:
            qmp = vm.Qmp(qmp_path, proc)

            def look() -> None:
                qmp.call("screendump", filename=str(raw))

            def save(name: str) -> None:
                look()
                vm.magick(str(raw), str(args.out / f"{name}.png"))

            if not vm.pass_boot_menu(qmp, raw, save):
                return False
            if not vm.wait_for_wallpaper(raw, save, args.timeout, "boot", INTERVAL):
                return False

            time.sleep(SETTLE)
            save("desktop")
            qmp.press("ctrl", "alt", "t")
            time.sleep(INTERVAL)
            qmp.run_in_terminal("otter")
            time.sleep(INTERVAL)
            save("terminal")
            if args.idle:
                qmp.run_in_terminal("pkill paw")
                time.sleep(args.idle)
                qmp.run_in_terminal(MEMORY_COMMAND)
                time.sleep(3)
                save("memory")
            qmp.run_in_terminal("dm-tool switch-to-greeter")
            time.sleep(INTERVAL)
            save("login")
            return True
        finally:
            vm.stop(proc)


def main() -> int:
    parser = argparse.ArgumentParser(description="Boot an Otter ISO and check for the desktop.")
    parser.add_argument("iso", type=Path)
    parser.add_argument("--out", type=Path, default=Path("screenshots"))
    parser.add_argument("--uefi", action="store_true", help="boot with UEFI instead of BIOS")
    parser.add_argument("--memory", type=int, default=2048, help="VM memory in MiB")
    parser.add_argument("--timeout", type=int, default=300, help="seconds to wait for the desktop")
    parser.add_argument(
        "--idle", type=int, default=0, help="also record memory use after this many idle seconds"
    )
    args = parser.parse_args()
    if not args.iso.is_file():
        parser.error(f"no such ISO: {args.iso}")

    if boot_and_watch(args):
        print("PASS: the Riverbend desktop appeared")
        return 0
    print(f"FAIL: no Riverbend desktop; see {args.out}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
