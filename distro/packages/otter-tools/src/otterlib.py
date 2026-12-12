"""Shared helpers for Otter Linux tools (The Dam).

Standard library only so every tool runs on a minimal Debian 13 system
without third-party Python dependencies.
"""

from __future__ import annotations

import fcntl
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
from typing import Mapping, Sequence

PACKAGE_NAME = "otter-tools"
VERSION = "1.0-dev"

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2
EXIT_CANCELLED = 3
EXIT_PREREQ = 4
EXIT_REBOOT = 10

APT_LOCK_PATHS = (
    "/var/lib/dpkg/lock-frontend",
    "/var/lib/dpkg/lock",
    "/var/lib/apt/lists/lock",
    "/var/cache/apt/archives/lock",
)


class OtterError(Exception):
    """Structured error carrying an Otter CLI exit code."""

    def __init__(self, message: str, code: int = EXIT_ERROR) -> None:
        super().__init__(message)
        self.message = message
        self.code = code


def prog_name() -> str:
    """Return the invoked command basename for user-facing messages."""
    return Path(sys.argv[0]).name or "otter"


def warn(message: str, prog: str | None = None) -> None:
    """Print a warning message to stderr."""
    label = prog or prog_name()
    print(f"{label}: warning: {message}", file=sys.stderr)


def fail(message: str, code: int = EXIT_ERROR, prog: str | None = None) -> None:
    """Print an error message to stderr and exit with the given code."""
    label = prog or prog_name()
    print(f"{label}: {message}", file=sys.stderr)
    raise SystemExit(code)


def have(cmd: str) -> bool:
    """Return True if *cmd* is available on PATH."""
    return shutil.which(cmd) is not None


def is_root() -> bool:
    """Return True when running with effective UID 0."""
    return os.geteuid() == 0


def run(
    cmd: Sequence[str],
    check: bool = True,
    capture: bool = False,
    env: Mapping[str, str] | None = None,
    input_text: str | None = None,
    timeout: float | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run an external command with consistent error handling.

    When *capture* is True, stdout and stderr are captured as UTF-8 text.
    If *check* is True, missing commands raise ``OtterError(..., EXIT_PREREQ)``
    and non-zero exits raise ``OtterError(..., EXIT_ERROR)``.
    """
    cmd_list = list(cmd)
    if not cmd_list:
        raise ValueError("run() requires a non-empty command")

    run_env = None
    if env is not None:
        run_env = os.environ.copy()
        run_env.update(env)

    try:
        proc = subprocess.run(
            cmd_list,
            check=False,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=capture,
            env=run_env,
            input=input_text,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        if check:
            raise OtterError(f"{cmd_list[0]} timed out", code=EXIT_PREREQ) from exc
        return subprocess.CompletedProcess(
            cmd_list,
            124,
            "" if capture else None,
            f"{cmd_list[0]} timed out" if capture else None,
        )
    except FileNotFoundError as exc:
        if check:
            raise OtterError(f"command not found: {cmd_list[0]}", code=EXIT_PREREQ) from exc
        return subprocess.CompletedProcess(
            cmd_list,
            127,
            "" if capture else None,
            f"command not found: {cmd_list[0]}" if capture else None,
        )
    except OSError as exc:
        if check:
            raise OtterError(f"failed to run {cmd_list[0]}: {exc}", code=EXIT_ERROR) from exc
        return subprocess.CompletedProcess(
            cmd_list,
            1,
            "" if capture else None,
            str(exc) if capture else None,
        )

    if check and proc.returncode != 0:
        detail = ""
        if capture:
            detail = (proc.stderr or proc.stdout or "").strip()
        msg = f"{cmd_list[0]} failed (exit {proc.returncode})"
        if detail:
            first_line = detail.splitlines()[-1].strip()
            msg = f"{msg}: {first_line}"
        raise OtterError(msg, code=EXIT_ERROR)

    return proc


def sudo(
    cmd: Sequence[str],
    check: bool = True,
    capture: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Run *cmd* as root, prefixing ``sudo`` when not already root."""
    cmd_list = list(cmd)
    if is_root():
        return run(cmd_list, check=check, capture=capture)
    if not have("sudo"):
        raise OtterError("sudo is required for this operation", code=EXIT_PREREQ)
    return run(["sudo", *cmd_list], check=check, capture=capture)


def confirm(question: str, default: bool = False, yes: bool = False) -> bool:
    """Prompt the user for yes/no confirmation.

    Returns True immediately when *yes* is True. Empty input returns *default*.
    EOF or Ctrl+C cancels cleanly and returns False.
    """
    if yes:
        return True

    hint = "[Y/n]" if default else "[y/N]"
    try:
        sys.stdout.write(f"{question} {hint} ")
        sys.stdout.flush()
        reply = sys.stdin.readline()
    except (EOFError, KeyboardInterrupt):
        sys.stdout.write("\n")
        return False

    if not reply:
        return False
    answer = reply.strip().lower()
    if not answer:
        return default
    if answer in ("y", "yes"):
        return True
    if answer in ("n", "no"):
        return False
    return default


def _posix_write_lock_pid(path: Path) -> int | None:
    """Query POSIX record lock state (F_GETLK) on *path*; return holder PID or None."""
    if not path.exists():
        return None
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return None

    try:
        # struct flock on Linux x86_64/arm64: l_type(h), l_whence(h), l_start(q), l_len(q), l_pid(i)
        flock_in = struct.pack("hhqqI", fcntl.F_WRLCK, os.SEEK_SET, 0, 0, 0)
        flock_out = fcntl.fcntl(fd, fcntl.F_GETLK, flock_in)
        l_type, _whence, _start, _len, l_pid = struct.unpack("hhqqI", flock_out)
        if l_type != fcntl.F_UNLCK and l_pid > 0:
            return l_pid
    except OSError:
        return None
    finally:
        os.close(fd)
    return None


def apt_lock_holder(lock_paths: Sequence[str] = APT_LOCK_PATHS) -> str | None:
    """Return a description of the process holding an apt/dpkg lock, or None."""
    for raw in lock_paths:
        pid = _posix_write_lock_pid(Path(raw))
        if pid is not None:
            comm_path = Path(f"/proc/{pid}/comm")
            try:
                name = comm_path.read_text(encoding="utf-8", errors="replace").strip()
            except OSError:
                name = ""
            return f"{name} (pid {pid})" if name else f"pid {pid}"
    return None


def apt_lock_busy(lock_paths: Sequence[str] = APT_LOCK_PATHS) -> bool:
    """Return True if an apt or dpkg lock is currently held."""
    return apt_lock_holder(lock_paths) is not None


def read_config(
    path: str | Path,
    defaults: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Read a plain-text ``KEY=VALUE`` configuration file.

    Lines starting with ``#`` and empty lines are ignored. Matching single or
    double quotes around values are stripped.
    """
    result: dict[str, str] = dict(defaults or {})
    cfg_path = Path(path)
    if not cfg_path.is_file():
        return result

    for raw_line in cfg_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        if key:
            result[key] = value
    return result


def write_config(
    path: str | Path,
    data: Mapping[str, str],
    header: str | None = None,
) -> Path:
    """Write a plain-text ``KEY=VALUE`` configuration file."""
    cfg_path = Path(path)
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    if header:
        for hline in header.splitlines():
            lines.append(hline if hline.startswith("#") else f"# {hline}")
        lines.append("")
    for key, value in data.items():
        val = str(value)
        if any(ch.isspace() for ch in val) or "#" in val:
            val = f'"{val}"'
        lines.append(f"{key}={val}")
    cfg_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return cfg_path


def notify(summary: str, body: str = "") -> bool:
    """Send a desktop notification via ``notify-send`` if a session is active."""
    if not have("notify-send"):
        return False
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return False
    cmd = ["notify-send", summary]
    if body:
        cmd.append(body)
    proc = run(cmd, check=False, capture=True)
    return proc.returncode == 0


def human_size(num_bytes: int | float) -> str:
    """Format a byte count into a readable string (e.g. ``1.2 GB``)."""
    value = float(num_bytes)
    if value < 0:
        sign = "-"
        value = -value
    else:
        sign = ""

    units = ("B", "KB", "MB", "GB", "TB", "PB")
    idx = 0
    while value >= 1024.0 and idx < len(units) - 1:
        value /= 1024.0
        idx += 1

    if idx == 0:
        return f"{sign}{int(round(value))} {units[idx]}"
    return f"{sign}{value:.1f} {units[idx]}"


def human_time(seconds: int | float) -> str:
    """Format a duration in seconds (e.g. ``3 days, 4 hours``)."""
    total = max(0, int(seconds))
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)

    def unit(n: int, singular: str) -> str:
        return f"{n} {singular}" if n == 1 else f"{n} {singular}s"

    parts: list[str] = []
    if days:
        parts.append(unit(days, "day"))
    if hours:
        parts.append(unit(hours, "hour"))
    if days == 0 and minutes:
        parts.append(unit(minutes, "minute"))
    if not parts:
        parts.append(unit(secs, "second"))
    return ", ".join(parts[:2])


def log_journal(tag: str, message: str, priority: str = "info") -> bool:
    """Write a message to the systemd journal if ``logger`` is available."""
    if not have("logger"):
        return False
    proc = run(
        ["logger", "-t", tag, "-p", f"user.{priority}", message],
        check=False,
        capture=True,
    )
    return proc.returncode == 0
