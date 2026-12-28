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
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

WALLPAPER = (
    Path(__file__).resolve().parent.parent
    / "live-build/config/includes.chroot/usr/share/backgrounds/otter/riverbend.svg"
)
OVMF_PATHS = ("/usr/share/ovmf/OVMF.fd", "/usr/share/qemu/OVMF.fd")
GRID = "160x100"  # both images are shrunk to this before comparing
TOLERANCE = 24  # allowed difference per colour channel
MATCH_NEEDED = 0.6  # leaves room for the panel and icons
INTERVAL = 10  # seconds between screenshots
SETTLE = 20  # seconds for the panel and welcome window to finish drawing
MENU_TIMEOUT = 90  # seconds for the boot menu to appear
MOON_RED = 180  # nothing else in the wallpaper is this bright
MENU_COLOUR = (10, 64, 61)  # top left corner of our boot menu background
SHIFTED = {"|": "backslash"}
KEYS = {" ": "spc", "-": "minus", "=": "equal", ",": "comma", ";": "semicolon"}
MEMORY_COMMAND = "clear; free -m; ps -eo rss,comm --sort=-rss | head -18"


class Qmp:
    """Just enough of QEMU's control protocol to press keys and take pictures."""

    def __init__(self, path: Path, proc: subprocess.Popen[bytes]) -> None:
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(30)
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError(f"QEMU exited early with status {proc.returncode}")
            try:
                self.sock.connect(str(path))
                break
            except (FileNotFoundError, ConnectionRefusedError):
                time.sleep(0.2)
        else:
            raise RuntimeError("QEMU control socket never appeared")
        self.reader = self.sock.makefile("r", encoding="utf-8")
        self.reader.readline()  # greeting
        self.call("qmp_capabilities")

    def call(self, command: str, **arguments: object) -> None:
        message = {"execute": command, "arguments": arguments}
        self.sock.sendall(json.dumps(message).encode() + b"\n")
        for line in self.reader:
            reply = json.loads(line)
            if "error" in reply:
                raise RuntimeError(f"{command}: {reply['error']['desc']}")
            if "return" in reply:
                return
        raise RuntimeError("QEMU closed the control socket")

    def press(self, *keys: str) -> None:
        self.call("send-key", keys=[{"type": "qcode", "data": key} for key in keys])
        time.sleep(0.2)

    def run_in_terminal(self, command: str) -> None:
        """Type a command and press Enter. Assumes a US keyboard layout."""
        for char in command:
            if char in SHIFTED:
                self.press("shift", SHIFTED[char])
            else:
                self.press(KEYS.get(char, char))
        self.press("ret")


def magick(*args: str, stdin: bytes | None = None) -> bytes:
    return subprocess.run(
        ["convert", *args], input=stdin, check=True, capture_output=True
    ).stdout


def image_size(path: Path) -> str:
    return magick(str(path), "-format", "%wx%h", "info:").decode()


def wallpaper_pixels(size: str) -> bytes:
    """Render the wallpaper as Xfce shows it: zoomed to cover the screen."""
    svg = subprocess.run(
        ["rsvg-convert", "-w", "1920", str(WALLPAPER)], check=True, capture_output=True
    ).stdout
    return magick(
        "png:-", "-resize", f"{size}^", "-gravity", "center", "-extent", size,
        "-resize", f"{GRID}!", "-depth", "8", "rgb:-", stdin=svg,
    )


def match_fraction(shot: Path) -> float:
    """Return how much of the screenshot looks like the wallpaper (0 to 1)."""
    want = wallpaper_pixels(image_size(shot))
    got = magick(str(shot), "-resize", f"{GRID}!", "-depth", "8", "rgb:-")
    if len(want) != len(got):
        raise RuntimeError("screenshot and wallpaper sizes differ")
    same = [
        all(abs(want[i + c] - got[i + c]) <= TOLERANCE for c in range(3))
        for i in range(0, len(want), 3)
    ]
    # The boot screens are dark teal too, but only the wallpaper has a moon.
    # Its lower half may be behind a window, so look at the upper half.
    moon = [n for n in range(len(same)) if want[n * 3] > MOON_RED]
    moon = moon[: len(moon) // 2]
    if sum(same[n] for n in moon) < 0.8 * len(moon):
        return 0.0
    return sum(same) / len(same)


def qemu_command(iso: Path, qmp_path: Path, uefi: bool, memory: int) -> list[str]:
    cmd = [
        "qemu-system-x86_64", "-m", str(memory), "-smp", "2",
        "-device", "virtio-vga", "-display", "none",
        "-cdrom", str(iso), "-boot", "d",
        "-qmp", f"unix:{qmp_path},server=on,wait=off",
    ]
    if os.access("/dev/kvm", os.R_OK | os.W_OK):
        cmd += ["-enable-kvm", "-cpu", "host"]
    else:
        print("warning: no /dev/kvm access; this will be slow", file=sys.stderr)
    if uefi:
        firmware = next((p for p in OVMF_PATHS if Path(p).is_file()), None)
        if firmware is None:
            raise RuntimeError("UEFI firmware not found; install the ovmf package")
        cmd += ["-bios", firmware]
    return cmd


def is_boot_menu(shot: Path) -> bool:
    corner = magick(
        str(shot), "-crop", "8x8+0+0", "+repage", "-resize", "1x1!", "-depth", "8", "rgb:-"
    )
    return all(abs(got - want) <= TOLERANCE for got, want in zip(corner, MENU_COLOUR))


def boot_and_watch(args: argparse.Namespace) -> bool:
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        qmp_path = Path(tmp) / "qmp.sock"
        raw = Path(tmp) / "shot.ppm"
        proc = subprocess.Popen(qemu_command(args.iso, qmp_path, args.uefi, args.memory))
        try:
            qmp = Qmp(qmp_path, proc)

            def look() -> None:
                qmp.call("screendump", filename=str(raw))

            def save(name: str) -> None:
                look()
                magick(str(raw), str(args.out / f"{name}.png"))

            start = time.monotonic()
            while True:
                time.sleep(2)
                look()
                if is_boot_menu(raw):
                    break
                if time.monotonic() - start > MENU_TIMEOUT:
                    save("no-menu")
                    print("the Otter boot menu never appeared", file=sys.stderr)
                    return False
            print(f"boot menu after {time.monotonic() - start:.0f}s", flush=True)
            time.sleep(3)  # let it finish drawing
            save("menu")

            # The menu has no countdown, so it only changes when Enter arrives.
            menu = raw.read_bytes()
            for _ in range(5):
                qmp.press("ret")
                time.sleep(2)
                look()
                if raw.read_bytes() != menu:
                    break

            start = time.monotonic()
            next_shot = 0
            while (elapsed := time.monotonic() - start) < args.timeout:
                if elapsed < next_shot:
                    time.sleep(1)
                    continue
                next_shot += INTERVAL
                save(f"boot-{int(elapsed):03d}s")
                match = match_fraction(raw)
                print(f"{elapsed:4.0f}s  wallpaper match {match:.0%}", flush=True)
                if match >= MATCH_NEEDED:
                    break
            else:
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
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()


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
