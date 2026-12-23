#!/usr/bin/env python3
"""Boot an Otter ISO headlessly and check that the desktop appears.

Takes screenshots while the ISO boots and compares them with the Riverbend
wallpaper. Passing means the bootloader, kernel, login, and Xfce session all
worked. It then runs `otter` in a terminal and photographs the result for a
person to check. Screenshots are kept either way.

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
# Press Enter this long to pass the boot menu. Stop before the desktop appears,
# or the key presses land in the welcome window. UEFI takes longer to start.
MENU_SECONDS_BIOS = 15
MENU_SECONDS_UEFI = 40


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
        time.sleep(0.3)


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
    total = len(want) // 3
    same = sum(
        all(abs(want[i + c] - got[i + c]) <= TOLERANCE for c in range(3))
        for i in range(0, len(want), 3)
    )
    return same / total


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


def boot_and_watch(args: argparse.Namespace) -> bool:
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        qmp_path = Path(tmp) / "qmp.sock"
        proc = subprocess.Popen(qemu_command(args.iso, qmp_path, args.uefi, args.memory))
        try:
            qmp = Qmp(qmp_path, proc)
            menu_seconds = MENU_SECONDS_UEFI if args.uefi else MENU_SECONDS_BIOS
            start = time.monotonic()
            next_shot = INTERVAL
            while (elapsed := time.monotonic() - start) < args.timeout:
                time.sleep(2)
                if elapsed < menu_seconds:
                    qmp.press("ret")
                if elapsed < next_shot:
                    continue
                next_shot += INTERVAL
                raw = Path(tmp) / "shot.ppm"
                qmp.call("screendump", filename=str(raw))
                magick(str(raw), str(args.out / f"boot-{int(elapsed):03d}s.png"))
                match = match_fraction(raw)
                print(f"{elapsed:4.0f}s  wallpaper match {match:.0%}", flush=True)
                if match >= MATCH_NEEDED:
                    time.sleep(SETTLE)
                    qmp.call("screendump", filename=str(raw))
                    magick(str(raw), str(args.out / "desktop.png"))
                    qmp.press("ctrl", "alt", "t")
                    time.sleep(INTERVAL)
                    for key in (*"otter", "ret"):
                        qmp.press(key)
                    time.sleep(INTERVAL)
                    qmp.call("screendump", filename=str(raw))
                    magick(str(raw), str(args.out / "terminal.png"))
                    return True
            return False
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
    parser.add_argument("--timeout", type=int, default=300, help="seconds to wait")
    args = parser.parse_args()
    if not args.iso.is_file():
        parser.error(f"no such ISO: {args.iso}")

    if boot_and_watch(args):
        print("PASS: the Riverbend desktop appeared")
        return 0
    print(f"FAIL: no Riverbend desktop within {args.timeout}s; see {args.out}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
