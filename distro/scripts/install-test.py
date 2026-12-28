#!/usr/bin/env python3
"""Install Otter onto a blank virtual disk, boot that disk, and log in.

Drives the real installer with the keyboard and mouse. Passing means the
installed system reached its login screen and then the desktop without the ISO.
Only ever touches a disk image that it creates itself.

Needs: qemu-system-x86 qemu-utils librsvg2-bin imagemagick, and ovmf for --uefi.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import vm

DISK_SIZE = "20G"
PASSWORD = "riverbend"
# Where things are on the 1280x800 screen. Check the pictures if a step fails.
ERASE_DISK = (338, 215)
INSTALLER_WINDOW = "1020x630+140+130"
IDLE_SECONDS = 120  # no disk writes for this long means the installer is done
CHECKS = "clear; findmnt -t btrfs,ext4,vfat; lsblk; otter; cat /etc/crypttab"


class Machine:
    """One run of the virtual machine, with a camera."""

    def __init__(self, args: argparse.Namespace, tmp: Path, disk: Path, iso: Path | None) -> None:
        self.out = args.out
        self.raw = tmp / "shot.ppm"
        qmp_path = tmp / ("live.sock" if iso else "installed.sock")
        self.proc = subprocess.Popen(
            [
                *vm.qemu_command(qmp_path, args.uefi, args.memory, iso=iso, disk=disk),
                "-serial", f"file:{args.out / 'installer.log'}" if iso else "null",
            ]
        )
        self.qmp = vm.Qmp(qmp_path, self.proc)

    def save(self, name: str) -> None:
        self.qmp.call("screendump", filename=str(self.raw))
        vm.magick(str(self.raw), str(self.out / f"{name}.png"))

    def window(self) -> bytes:
        self.qmp.call("screendump", filename=str(self.raw))
        return vm.magick(str(self.raw), "-crop", INSTALLER_WINDOW, "-depth", "8", "rgb:-")

    def next_page(self, key: str = "n") -> bool:
        """Press the Next (or Install) button and check that something happened."""
        before = self.window()
        self.qmp.press("alt", key)
        time.sleep(8)
        if self.window() != before:
            return True
        self.save("stuck")
        print("the installer did not move to the next page", file=sys.stderr)
        return False

    def save_installer_log(self) -> None:
        """Copy the installer's log out through the serial port."""
        self.qmp.press("ctrl", "alt", "t")
        time.sleep(8)
        self.qmp.run_in_terminal("sudo cp .cache/calamares/session.log /dev/ttyS0")
        time.sleep(15)

    def bytes_written(self) -> int:
        return sum(dev["stats"]["wr_bytes"] for dev in self.qmp.call("query-blockstats"))

    def wait_until_idle(self, timeout: float) -> bool:
        """Wait for the disk to go quiet, taking a picture now and then."""
        start = last_change = next_shot = time.monotonic()
        written = -1
        while (now := time.monotonic()) - start < timeout:
            if now >= next_shot:
                self.save(f"3-installing-{int(now - start):04d}s")
                next_shot = now + 60
            if (current := self.bytes_written()) != written:
                written, last_change = current, now
            elif now - last_change > IDLE_SECONDS:
                print(f"installer finished after {now - start:.0f}s, wrote {written >> 20} MiB")
                return True
            time.sleep(5)
        return False


def install(machine: Machine) -> bool:
    qmp, save = machine.qmp, machine.save
    if not vm.pass_boot_menu(qmp, machine.raw, save):
        return False
    if not vm.wait_for_wallpaper(machine.raw, save, 300, "1-live"):
        return False
    time.sleep(20)
    save("1-live-desktop")

    qmp.press("ctrl", "alt", "t")
    time.sleep(8)
    qmp.run_in_terminal("pkill paw; otter-install")
    time.sleep(30)
    for page in ("welcome", "locale", "keyboard"):
        save(f"2-{page}")
        if not machine.next_page():
            return False
    save("2-partition")
    qmp.click(*ERASE_DISK)
    time.sleep(5)
    save("2-partition-erase")
    before = machine.bytes_written()

    if not machine.next_page():
        return False
    save("2-users")
    qmp.type("Rill")
    qmp.press("tab")
    for _ in range(2):  # accept the suggested user name and computer name
        qmp.press("tab")
    qmp.type(PASSWORD)
    qmp.press("tab")
    qmp.type(PASSWORD)
    time.sleep(2)
    save("2-users-filled")
    if not machine.next_page():
        return False
    save("2-summary")
    if machine.bytes_written() != before:
        print("the disk was written to before the user confirmed", file=sys.stderr)
        return False
    if not machine.next_page("i"):
        return False
    save("2-confirm")
    if not machine.next_page("i"):
        return False
    finished = machine.wait_until_idle(2400)
    save("4-finished")
    machine.save_installer_log()
    if not finished:
        return False
    if machine.bytes_written() < 1 << 30:
        print("less than 1 GiB was written, so nothing was installed", file=sys.stderr)
        return False
    return True


def first_boot(machine: Machine) -> bool:
    qmp, save = machine.qmp, machine.save
    time.sleep(6)
    save("5-boot-menu")
    # The login screen shows the wallpaper too.
    if not vm.wait_for_wallpaper(machine.raw, save, 300, "5-boot"):
        return False
    time.sleep(10)
    save("6-login")
    qmp.type(PASSWORD)
    qmp.press("ret")
    time.sleep(40)
    save("7-desktop")
    if vm.match_fraction(machine.raw) < vm.MATCH_NEEDED:
        return False
    qmp.press("ctrl", "alt", "t")
    time.sleep(10)
    qmp.run_in_terminal(CHECKS)
    time.sleep(8)
    save("8-checks")
    qmp.run_in_terminal("clear; otter doctor")
    time.sleep(15)
    save("8-doctor")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Install Otter in a virtual machine and boot it.")
    parser.add_argument("iso", type=Path)
    parser.add_argument("--out", type=Path, default=Path("install-screenshots"))
    parser.add_argument("--uefi", action="store_true", help="use UEFI instead of BIOS")
    parser.add_argument("--memory", type=int, default=2048, help="VM memory in MiB")
    args = parser.parse_args()
    if not args.iso.is_file():
        parser.error(f"no such ISO: {args.iso}")
    args.out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(dir=args.out.parent) as name:
        tmp = Path(name)
        disk = tmp / "disk.qcow2"
        subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", str(disk), DISK_SIZE], check=True)
        steps = (("install", install, args.iso), ("first boot", first_boot, None))
        for label, step, iso in steps:
            machine = Machine(args, tmp, disk, iso)
            try:
                passed = step(machine)
            finally:
                vm.stop(machine.proc)
            if not passed:
                print(f"FAIL: {label}; see {args.out}", file=sys.stderr)
                return 1
    print("PASS: Otter installed, booted from its own disk, and logged in")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
