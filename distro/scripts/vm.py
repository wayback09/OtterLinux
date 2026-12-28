"""Shared helpers for driving Otter in a headless QEMU virtual machine."""

from __future__ import annotations

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

WALLPAPER = (
    Path(__file__).resolve().parent.parent
    / "live-build/config/includes.chroot/usr/share/backgrounds/otter/riverbend.svg"
)
OVMF_PATHS = ("/usr/share/ovmf/OVMF.fd", "/usr/share/qemu/OVMF.fd")
GRID = "160x100"  # both images are shrunk to this before comparing
TOLERANCE = 24  # allowed difference per colour channel
MATCH_NEEDED = 0.6  # leaves room for the panel and icons
MOON_RED = 180  # nothing else in the wallpaper is this bright
MENU_COLOUR = (10, 64, 61)  # top left corner of our boot menu background
SHIFTED = {"|": "backslash", "&": "7", ">": "dot"}
KEYS = {
    " ": "spc", "-": "minus", "=": "equal", ",": "comma", ";": "semicolon", ".": "dot", "/": "slash",
}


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

    def call(self, command: str, **arguments: object) -> object:
        message = {"execute": command, "arguments": arguments}
        self.sock.sendall(json.dumps(message).encode() + b"\n")
        for line in self.reader:
            reply = json.loads(line)
            if "error" in reply:
                raise RuntimeError(f"{command}: {reply['error']['desc']}")
            if "return" in reply:
                return reply["return"]
        raise RuntimeError("QEMU closed the control socket")

    def press(self, *keys: str) -> None:
        self.call("send-key", keys=[{"type": "qcode", "data": key} for key in keys])
        time.sleep(0.2)

    def type(self, text: str) -> None:
        """Type text. Assumes a US keyboard layout."""
        for char in text:
            if char.isupper():
                self.press("shift", char.lower())
            elif char in SHIFTED:
                self.press("shift", SHIFTED[char])
            else:
                self.press(KEYS.get(char, char))

    def run_in_terminal(self, command: str) -> None:
        self.type(command)
        self.press("ret")

    def click(self, x: int, y: int, width: int = 1280, height: int = 800) -> None:
        """Click a point, given in screen pixels."""
        axes = {"x": x * 32767 // width, "y": y * 32767 // height}
        move = [{"type": "abs", "data": {"axis": a, "value": v}} for a, v in axes.items()]
        self.call("input-send-event", events=move)
        for down in (True, False):
            time.sleep(0.2)
            button = {"type": "btn", "data": {"button": "left", "down": down}}
            self.call("input-send-event", events=[button])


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


def qemu_command(
    qmp_path: Path, uefi: bool, memory: int, iso: Path | None = None, disk: Path | None = None
) -> list[str]:
    cmd = [
        "qemu-system-x86_64", "-m", str(memory), "-smp", "2",
        "-device", "virtio-vga", "-display", "none",
        "-device", "qemu-xhci", "-device", "usb-tablet",
        "-qmp", f"unix:{qmp_path},server=on,wait=off",
    ]
    if iso:
        cmd += ["-cdrom", str(iso), "-boot", "d"]
    if disk:
        cmd += ["-drive", f"file={disk},if=virtio,format=qcow2"]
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


def pass_boot_menu(qmp: Qmp, raw: Path, save, timeout: float = 90) -> bool:
    """Wait for the Otter boot menu, photograph it, and press Enter."""
    start = time.monotonic()
    while True:
        time.sleep(2)
        qmp.call("screendump", filename=str(raw))
        if is_boot_menu(raw):
            break
        if time.monotonic() - start > timeout:
            save("no-menu")
            print("the Otter boot menu never appeared", file=sys.stderr)
            return False
    print(f"boot menu after {time.monotonic() - start:.0f}s", flush=True)
    time.sleep(3)  # let it finish drawing
    save("menu")

    # The live menu has no countdown, so it only changes when Enter arrives.
    menu = raw.read_bytes()
    for _ in range(5):
        qmp.press("ret")
        time.sleep(2)
        qmp.call("screendump", filename=str(raw))
        if raw.read_bytes() != menu:
            break
    return True


def wait_for_wallpaper(raw: Path, save, timeout: float, prefix: str, interval: float = 10) -> bool:
    """Take pictures until the Riverbend wallpaper fills most of the screen."""
    start = time.monotonic()
    next_shot = 0.0
    while (elapsed := time.monotonic() - start) < timeout:
        if elapsed < next_shot:
            time.sleep(1)
            continue
        next_shot += interval
        save(f"{prefix}-{int(elapsed):03d}s")
        match = match_fraction(raw)
        print(f"{elapsed:4.0f}s  wallpaper match {match:.0%}", flush=True)
        if match >= MATCH_NEEDED:
            return True
    return False


def stop(proc: subprocess.Popen[bytes]) -> None:
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
