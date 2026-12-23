"""Unit tests for the otter CLI."""

from __future__ import annotations

import contextlib
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import otterlib  # noqa: E402


def _load_otter():
    otter_path = str(SRC_DIR / "otter")
    loader = SourceFileLoader("otter_cli", otter_path)
    spec = spec_from_loader("otter_cli", loader)
    assert spec is not None
    mod = module_from_spec(spec)
    sys.modules["otter_cli"] = mod
    loader.exec_module(mod)
    return mod


otter_cli = _load_otter()


class TestSummaryFormatting(unittest.TestCase):
    def test_format_summary_with_all_fields(self) -> None:
        out = otter_cli.format_summary(
            os_name='Otter Linux 1.0 "Riverbend"',
            desktop="Xfce 4.20",
            kernel="6.12.34-amd64",
            arch="x86_64",
            uptime_secs=3 * 86400 + 4 * 3600,
            mem=(int(1.2 * 1024**3), int(7.7 * 1024**3)),
            pkg_count=1842,
            flatpak_count=6,
            snapshots=4,
            updates=(3, 2),
        )
        self.assertIn("Xfce 4.20 · Linux 6.12.34-amd64 · x86_64", out)
        self.assertIn("up 3 days, 4 hours", out)
        self.assertIn("1,842 packages · 6 Flatpaks", out)
        self.assertIn("snapshots: 4 · updates: 3 security, 2 feature", out)

    def test_summary_names_otter_and_its_debian_base(self) -> None:
        out = otter_cli.format_summary(
            os_name="Otter Linux 1.0-dev (Riverbend)",
            desktop="Xfce 4.20",
            kernel="6.12.0-amd64",
            arch="x86_64",
            uptime_secs=60,
            mem=None,
            pkg_count=500,
            flatpak_count=None,
            snapshots=None,
            updates=None,
            base_name="Debian 13.8",
        )
        self.assertEqual(out.count("Otter Linux"), 1)
        self.assertIn("Debian 13.8 · 500 packages", out)

    def test_debian_base_reads_version_or_gives_none(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "debian_version"
            self.assertIsNone(otter_cli._debian_base(path))
            path.write_text("13.8\n", encoding="utf-8")
            self.assertEqual(otter_cli._debian_base(path), "Debian 13.8")

    def test_format_summary_omits_optional_lines(self) -> None:
        out = otter_cli.format_summary(
            os_name="Debian GNU/Linux 13 (trixie)",
            desktop="Xfce",
            kernel="6.12.0-amd64",
            arch="x86_64",
            uptime_secs=60,
            mem=(512 * 1024**2, 2 * 1024**3),
            pkg_count=500,
            flatpak_count=None,
            snapshots=None,
            updates=None,
        )
        self.assertNotIn("snapshots:", out)
        self.assertNotIn("updates:", out)
        self.assertNotIn("Flatpak", out)

    def test_cached_update_counts_parses_apt_list(self) -> None:
        sample = (
            "Listing...\n"
            "apt/stable,stable-security 3.0.4 amd64 [upgradable from: 3.0.3]\n"
            "base-files/stable 13.8+deb13u8 amd64 [upgradable from: 13.8+deb13u7]\n"
            "curl/stable,stable-security 8.14.1-2+deb13u7 amd64 [upgradable from: 8.14.1-2+deb13u5]\n"
        )
        fake_lists = mock.MagicMock()
        fake_lists.is_dir.return_value = True
        fake_pkg_file = mock.MagicMock()
        fake_pkg_file.is_file.return_value = True
        fake_pkg_file.name = "deb.debian.org_debian_dists_trixie_main_binary-amd64_Packages"
        fake_lists.iterdir.return_value = [fake_pkg_file]

        with (
            mock.patch.object(otterlib, "have", return_value=True),
            mock.patch.object(otter_cli, "Path", return_value=fake_lists),
            mock.patch.object(
                otterlib,
                "run",
                return_value=subprocess.CompletedProcess(["apt"], 0, sample, ""),
            ),
        ):
            self.assertEqual(otter_cli._cached_update_counts(), (2, 1))


class TestDoctor(unittest.TestCase):
    def test_doctor_exit_codes(self) -> None:
        ok = [otter_cli.CheckResult("Bootloader", "ok", "ok"), otter_cli.CheckResult("Firmware", "info", "n/a")]
        warn = [*ok, otter_cli.CheckResult("Snapshots", "warn", "missing", suggestion="Install Timeshift")]
        fail = [*warn, otter_cli.CheckResult("Disk", "fail", "95% used", suggestion="Free space")]

        self.assertEqual(otter_cli.doctor_exit_code(ok), 0)
        self.assertEqual(otter_cli.doctor_exit_code(warn), 1)
        self.assertEqual(otter_cli.doctor_exit_code(fail), 2)

        rendered = otter_cli.format_doctor(fail, verbose=True)
        self.assertIn("Suggestion: Free space", rendered)

    def test_doctor_cli_runs_mocked_checks(self) -> None:
        checks = (
            lambda: otter_cli.CheckResult("Bootloader", "ok", "present", "/boot/grub/grub.cfg"),
            lambda: otter_cli.CheckResult("Disk", "warn", "82% used", suggestion="Clear caches"),
        )
        stdout = io.StringIO()
        with mock.patch.object(otter_cli, "DOCTOR_CHECKS", checks), contextlib.redirect_stdout(stdout):
            code = otter_cli.main(["doctor", "--verbose"])
        self.assertEqual(code, 1)
        self.assertIn("[ok  ] Bootloader", stdout.getvalue())
        self.assertIn("/boot/grub/grub.cfg", stdout.getvalue())
        self.assertIn("Suggestion: Clear caches", stdout.getvalue())

    def test_parse_kernel_pkg_versions_skips_meta(self) -> None:
        sample = (
            "linux-image-amd64\tii \n"
            "linux-image-6.12.30-amd64\tii \n"
            "linux-image-6.12.34-amd64\tii \n"
            "linux-image-6.12.20-amd64\trc \n"
        )
        self.assertEqual(
            otter_cli._parse_kernel_pkg_versions(sample),
            ["6.12.30-amd64", "6.12.34-amd64"],
        )


class TestLogsAndMeta(unittest.TestCase):
    def test_parse_logs_args(self) -> None:
        self.assertEqual(otter_cli.parse_logs_args([]), (None, 60))
        self.assertEqual(otter_cli.parse_logs_args(["--boot"]), ("-1", 60))
        self.assertEqual(otter_cli.parse_logs_args(["--boot", "-2", "--lines", "25"]), ("-2", 25))
        self.assertEqual(otter_cli.parse_logs_args(["--boot=0", "--lines=10"]), ("0", 10))

    def test_logs_invalid_lines_exits_usage(self) -> None:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as ctx:
            otter_cli.parse_logs_args(["--lines", "0"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_USAGE)

    def test_logs_invokes_journalctl(self) -> None:
        calls: list[list[str]] = []

        def fake_run(cmd, check=False, capture=False, **kwargs):
            calls.append(list(cmd))
            if "-t" in cmd:
                return subprocess.CompletedProcess(cmd, 0, "-- No entries --\n", "")
            return subprocess.CompletedProcess(cmd, 0, "Dec 12 kernel: err sample\n", "")

        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            mock.patch.object(otterlib, "have", return_value=True),
            mock.patch.object(otterlib, "run", side_effect=fake_run),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            code = otter_cli.main(["logs", "--boot", "--lines", "15"])

        self.assertEqual(code, 0)
        self.assertEqual(
            calls[0],
            ["journalctl", "-b", "-1", "-p", "err", "--no-pager", "-n", "15"],
        )
        self.assertIn("kernel: err sample", stdout.getvalue())
        self.assertIn("review before sharing", stderr.getvalue())

    def test_version_and_about_and_bad_command(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(otter_cli.main(["--version"]), 0)
        self.assertEqual(stdout.getvalue().strip(), "otter-tools 1.0-dev")

        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(otter_cli.main(["about"]), 0)
        self.assertIn("not affiliated with Debian", stdout.getvalue())

        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as ctx:
            otter_cli.main(["nonsense"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_USAGE)


if __name__ == "__main__":
    unittest.main()
