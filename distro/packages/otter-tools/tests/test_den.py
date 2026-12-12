"""Unit tests for the den CLI."""

from __future__ import annotations

import contextlib
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import io
from pathlib import Path
import subprocess
import sys
import unittest
from unittest import mock

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import otterlib  # noqa: E402


def _load_den():
    den_path = str(SRC_DIR / "den")
    loader = SourceFileLoader("den_cli", den_path)
    spec = spec_from_loader("den_cli", loader)
    assert spec is not None
    mod = module_from_spec(spec)
    sys.modules["den_cli"] = mod
    loader.exec_module(mod)
    return mod


den_cli = _load_den()


class TestHelpers(unittest.TestCase):
    def test_looks_like_flatpak_id(self) -> None:
        self.assertTrue(den_cli.looks_like_flatpak_id("org.keepassxc.KeePassXC"))
        self.assertTrue(den_cli.looks_like_flatpak_id("md.obsidian.Obsidian"))
        self.assertFalse(den_cli.looks_like_flatpak_id("keepassxc"))
        self.assertFalse(den_cli.looks_like_flatpak_id("python3-gi"))


class TestSearch(unittest.TestCase):
    def test_search_caps_at_20_and_prints_hint(self) -> None:
        apt_lines = "\n".join(f"pkg-{i} - description {i}" for i in range(25))

        def fake_run(cmd, check=False, capture=False, **kwargs):
            if cmd[:2] == ["apt-cache", "search"]:
                return subprocess.CompletedProcess(cmd, 0, apt_lines, "")
            if cmd[:2] == ["flatpak", "remotes"]:
                return subprocess.CompletedProcess(cmd, 0, "flathub\n", "")
            if cmd[:2] == ["flatpak", "search"]:
                return subprocess.CompletedProcess(
                    cmd,
                    0,
                    "org.keepassxc.KeePassXC\tKeePassXC\tPassword manager\n",
                    "",
                )
            return subprocess.CompletedProcess(cmd, 0, "", "")

        stdout = io.StringIO()
        with (
            mock.patch.object(otterlib, "have", return_value=True),
            mock.patch.object(otterlib, "run", side_effect=fake_run),
            contextlib.redirect_stdout(stdout),
        ):
            code = den_cli.main(["search", "notes"])

        self.assertEqual(code, 0)
        out = stdout.getvalue()
        self.assertIn("pkg-19", out)
        self.assertNotIn("pkg-20", out)
        self.assertIn("5 more matches; refine your search", out)
        self.assertIn("org.keepassxc.KeePassXC", out)

    def test_search_handles_flathub_timeout_offline(self) -> None:
        def fake_run(cmd, check=False, capture=False, **kwargs):
            if cmd[:2] == ["apt-cache", "search"]:
                return subprocess.CompletedProcess(cmd, 0, "mousepad - simple text editor\n", "")
            if cmd[:2] == ["flatpak", "remotes"]:
                return subprocess.CompletedProcess(cmd, 0, "flathub\n", "")
            if cmd[:2] == ["flatpak", "search"]:
                return subprocess.CompletedProcess(cmd, 124, "", "flatpak timed out")
            return subprocess.CompletedProcess(cmd, 0, "", "")

        stdout = io.StringIO()
        with (
            mock.patch.object(otterlib, "have", return_value=True),
            mock.patch.object(otterlib, "run", side_effect=fake_run),
            contextlib.redirect_stdout(stdout),
        ):
            code = den_cli.main(["search", "mousepad"])

        self.assertEqual(code, 0)
        self.assertIn("mousepad", stdout.getvalue())
        self.assertIn("timed out", stdout.getvalue())


class TestAdd(unittest.TestCase):
    def test_flatpak_id_with_apt_flag_fails_usage(self) -> None:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as ctx:
            den_cli.main(["add", "--apt", "org.keepassxc.KeePassXC"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_USAGE)
        self.assertIn("Flatpak app ID", stderr.getvalue())

    def test_add_already_installed_suggests_update(self) -> None:
        details = den_cli.AptDetails("htop", "3.4.0-1", installed=True)
        stdout = io.StringIO()
        with mock.patch.object(den_cli, "_apt_details", return_value=details), contextlib.redirect_stdout(stdout):
            code = den_cli.main(["add", "htop"])
        self.assertEqual(code, 0)
        self.assertIn("already installed", stdout.getvalue())
        self.assertIn("den update", stdout.getvalue())

    def test_add_apt_lock_busy_fails_without_killing(self) -> None:
        details = den_cli.AptDetails("htop", "3.4.0-1", installed=False)
        stderr = io.StringIO()
        with (
            mock.patch.object(den_cli, "_apt_details", return_value=details),
            mock.patch.object(otterlib, "apt_lock_holder", return_value="apt (pid 42)"),
            contextlib.redirect_stderr(stderr),
            self.assertRaises(SystemExit) as ctx,
        ):
            den_cli.main(["add", "htop", "--yes"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_ERROR)
        self.assertIn("apt (pid 42)", stderr.getvalue())

    def test_add_apt_cancel_returns_3(self) -> None:
        details = den_cli.AptDetails("htop", "3.4.0-1", installed=False, download_size_b=120_000, installed_size_kb=350)
        stdout = io.StringIO()
        with (
            mock.patch.object(den_cli, "_apt_details", return_value=details),
            mock.patch.object(otterlib, "apt_lock_holder", return_value=None),
            mock.patch.object(otterlib, "confirm", return_value=False),
            contextlib.redirect_stdout(stdout),
        ):
            code = den_cli.main(["add", "htop"])
        self.assertEqual(code, otterlib.EXIT_CANCELLED)

    def test_add_falls_back_to_flathub(self) -> None:
        sudo_calls: list[list[str]] = []

        def fake_sudo(cmd, check=True, capture=False):
            sudo_calls.append(list(cmd))
            return subprocess.CompletedProcess(cmd, 0, "", "")

        stdout = io.StringIO()
        with (
            mock.patch.object(den_cli, "_apt_details", return_value=None),
            mock.patch.object(otterlib, "have", return_value=True),
            mock.patch.object(den_cli, "_has_flathub", return_value=True),
            mock.patch.object(den_cli, "_flatpak_installed", return_value=False),
            mock.patch.object(den_cli, "_flatpak_remote_info", return_value={"ID": "md.obsidian.Obsidian", "Version": "1.8"}),
            mock.patch.object(otterlib, "sudo", side_effect=fake_sudo),
            mock.patch.object(otterlib, "log_journal", return_value=True),
            contextlib.redirect_stdout(stdout),
        ):
            code = den_cli.main(["add", "md.obsidian.Obsidian", "--yes"])

        self.assertEqual(code, 0)
        self.assertEqual(sudo_calls, [["flatpak", "install", "-y", "flathub", "md.obsidian.Obsidian"]])
        self.assertIn("checking Flathub", stdout.getvalue())


class TestRemoveAndUpdate(unittest.TestCase):
    def test_remove_refuses_core_component(self) -> None:
        stderr = io.StringIO()
        with (
            mock.patch.object(den_cli, "_apt_installed", return_value=True),
            mock.patch.object(otterlib, "apt_lock_holder", return_value=None),
            mock.patch.object(den_cli, "_simulate_apt_remove", return_value=["foo", "systemd"]),
            contextlib.redirect_stderr(stderr),
            self.assertRaises(SystemExit) as ctx,
        ):
            den_cli.main(["remove", "foo", "--yes"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_ERROR)
        self.assertIn("core component", stderr.getvalue())
        self.assertIn("systemd", stderr.getvalue())

    def test_remove_shows_extra_packages_and_respects_cancel(self) -> None:
        stdout = io.StringIO()
        with (
            mock.patch.object(den_cli, "_apt_installed", return_value=True),
            mock.patch.object(otterlib, "apt_lock_holder", return_value=None),
            mock.patch.object(den_cli, "_simulate_apt_remove", return_value=["libfoo", "task-xfce-desktop"]),
            mock.patch.object(otterlib, "confirm", return_value=False),
            contextlib.redirect_stdout(stdout),
        ):
            code = den_cli.main(["remove", "libfoo"])
        self.assertEqual(code, otterlib.EXIT_CANCELLED)
        self.assertIn("task-xfce-desktop", stdout.getvalue())

    def test_update_does_not_upgrade_apt_packages(self) -> None:
        sudo_calls: list[list[str]] = []

        def fake_sudo(cmd, check=True, capture=False):
            sudo_calls.append(list(cmd))
            return subprocess.CompletedProcess(cmd, 0, "", "")

        stdout = io.StringIO()
        with (
            mock.patch.object(otterlib, "apt_lock_holder", return_value=None),
            mock.patch.object(den_cli, "_has_flathub", return_value=True),
            mock.patch.object(otterlib, "sudo", side_effect=fake_sudo),
            mock.patch.object(otterlib, "log_journal", return_value=True),
            contextlib.redirect_stdout(stdout),
        ):
            code = den_cli.main(["update", "--yes"])

        self.assertEqual(code, 0)
        self.assertEqual(sudo_calls, [["apt-get", "update"], ["flatpak", "update", "-y"]])


class TestWhyAndMeta(unittest.TestCase):
    def test_why_reports_manual_and_rdeps(self) -> None:
        def fake_run(cmd, check=False, capture=False, **kwargs):
            if cmd[:2] == ["apt-mark", "showmanual"]:
                return subprocess.CompletedProcess(cmd, 0, "", "")
            if cmd[:2] == ["apt-cache", "rdepends"]:
                return subprocess.CompletedProcess(cmd, 0, "libzstd1\nReverse Depends:\n  apt\n  dpkg\n", "")
            return subprocess.CompletedProcess(cmd, 0, "", "")

        stdout = io.StringIO()
        with (
            mock.patch.object(den_cli, "_apt_installed", return_value=True),
            mock.patch.object(otterlib, "run", side_effect=fake_run),
            contextlib.redirect_stdout(stdout),
        ):
            code = den_cli.main(["why", "libzstd1"])

        self.assertEqual(code, 0)
        self.assertIn("installed automatically as a dependency", stdout.getvalue())
        self.assertIn("apt, dpkg", stdout.getvalue())

    def test_version_and_usage_error(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(den_cli.main(["--version"]), 0)
        self.assertEqual(stdout.getvalue().strip(), "otter-tools 1.0-dev")

        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as ctx:
            den_cli.main(["unknown"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_USAGE)


if __name__ == "__main__":
    unittest.main()
