"""Unit tests for the current CLI."""

from __future__ import annotations

import contextlib
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import io
import os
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


def _load_current():
    current_path = str(SRC_DIR / "current")
    loader = SourceFileLoader("current_cli", current_path)
    spec = spec_from_loader("current_cli", loader)
    assert spec is not None
    mod = module_from_spec(spec)
    sys.modules["current_cli"] = mod
    loader.exec_module(mod)
    return mod


current_cli = _load_current()


class TestParsing(unittest.TestCase):
    def test_parse_upgradable_groups(self) -> None:
        sample = (
            "Listing...\n"
            "curl/stable,stable-security 8.14.1 amd64 [upgradable from: 8.14.0]\n"
            "linux-image-6.12.34-amd64/stable 6.12.34-1 amd64 [upgradable from: 6.12.30-1]\n"
            "mousepad/stable 0.6.3 amd64 [upgradable from: 0.6.2]\n"
        )
        g = current_cli.parse_upgradable_output(sample)
        self.assertEqual(g.security, ["curl"])
        self.assertEqual(g.kernel, ["linux-image-6.12.34-amd64"])
        self.assertEqual(g.features, ["mousepad"])
        self.assertEqual(g.total, 3)

    def test_parse_timeshift_list(self) -> None:
        sample = (
            "Num     Name                         Tags  Description\n"
            "------------------------------------------------------------------------------\n"
            "0    >  2027-10-14_15-30-00          D     before-update-2027-10-14-1530\n"
            "1    >  2027-10-13_09-00-00          D     daily-2027-10-13\n"
        )
        entries = current_cli.parse_timeshift_list(sample)
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0].snap_id, "0")
        self.assertEqual(entries[0].name, "2027-10-14_15-30-00")
        self.assertIn("before-update", entries[0].size)


class TestCheckAndUpgrade(unittest.TestCase):
    def test_check_does_not_create_snapshot(self) -> None:
        groups = current_cli.UpgradableGroups(["curl"], [], ["mousepad"])
        stdout = io.StringIO()
        with (
            mock.patch.object(otterlib, "have", return_value=True),
            mock.patch.object(current_cli, "_check_apt_lock"),
            mock.patch.object(current_cli, "_check_dpkg_clean"),
            mock.patch.object(current_cli, "_refresh_apt"),
            mock.patch.object(current_cli, "_list_upgradable", return_value=groups),
            mock.patch.object(current_cli, "_flatpak_updates", return_value=[]),
            mock.patch.object(current_cli, "_create_snapshot") as m_snap,
            contextlib.redirect_stdout(stdout),
        ):
            code = current_cli.main(["--check"])
        self.assertEqual(code, 0)
        m_snap.assert_not_called()
        self.assertIn("security", stdout.getvalue())
        self.assertIn("curl", stdout.getvalue())

    def test_failed_snapshot_aborts_upgrade(self) -> None:
        groups = current_cli.UpgradableGroups(["curl"], [], [])

        def fake_sudo(cmd, check=False, capture=False):
            if cmd[:2] == ["apt-get", "update"]:
                return subprocess.CompletedProcess(cmd, 0, "", "")
            if cmd[:2] == ["timeshift", "--create"]:
                return subprocess.CompletedProcess(cmd, 1, "", "disk full")
            raise AssertionError(f"unexpected sudo command: {cmd}")

        stderr = io.StringIO()
        with (
            mock.patch.object(otterlib, "have", return_value=True),
            mock.patch.object(current_cli, "_snapshot_ready", return_value=(True, "ok")),
            mock.patch.object(current_cli, "_check_apt_lock"),
            mock.patch.object(current_cli, "_check_dpkg_clean"),
            mock.patch.object(current_cli, "_check_disk_space"),
            mock.patch.object(current_cli, "_list_upgradable", return_value=groups),
            mock.patch.object(current_cli, "_flatpak_updates", return_value=[]),
            mock.patch.object(otterlib, "sudo", side_effect=fake_sudo),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(stderr),
            self.assertRaises(SystemExit) as ctx,
        ):
            current_cli.main(["--yes"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_ERROR)
        self.assertIn("aborting update", stderr.getvalue())

    def test_upgrade_returns_10_when_reboot_required(self) -> None:
        groups = current_cli.UpgradableGroups([], ["linux-image-6.12.34-amd64"], [])
        sudo_cmds: list[list[str]] = []

        def fake_sudo(cmd, check=False, capture=False):
            sudo_cmds.append(list(cmd))
            return subprocess.CompletedProcess(cmd, 0, "", "")

        stdout = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            reboot_marker = Path(tmp) / "reboot-required"
            reboot_marker.write_text("reboot\n", encoding="utf-8")
            with (
                mock.patch.object(otterlib, "have", return_value=True),
                mock.patch.object(current_cli, "_snapshot_ready", return_value=(True, "ok")),
                mock.patch.object(current_cli, "_check_apt_lock"),
                mock.patch.object(current_cli, "_check_dpkg_clean"),
                mock.patch.object(current_cli, "_check_disk_space"),
                mock.patch.object(current_cli, "_list_upgradable", return_value=groups),
                mock.patch.object(current_cli, "_flatpak_updates", return_value=[]),
                mock.patch.object(otterlib, "sudo", side_effect=fake_sudo),
                mock.patch.object(otterlib, "log_journal", return_value=True),
                mock.patch.object(current_cli, "REBOOT_REQUIRED_PATH", reboot_marker),
                contextlib.redirect_stdout(stdout),
            ):
                code = current_cli.main(["--yes"])

        self.assertEqual(code, otterlib.EXIT_REBOOT)
        self.assertTrue(any(c[0] == "timeshift" and "--create" in c for c in sudo_cmds))
        self.assertTrue(any("full-upgrade" in c for c in sudo_cmds))
        self.assertIn("reboot recommended", stdout.getvalue())


class TestRollbackSnapshotOnlyAndChannel(unittest.TestCase):
    def test_rollback_cancel_without_RESTORE_returns_3(self) -> None:
        ts_out = "0    >  2027-10-14_15-30-00          D     before-update\n"
        with (
            mock.patch.object(current_cli, "_is_live_session", return_value=False),
            mock.patch.object(current_cli, "_snapshot_ready", return_value=(True, "ok")),
            mock.patch.object(otterlib, "sudo", return_value=subprocess.CompletedProcess(["timeshift"], 0, ts_out, "")),
            mock.patch("sys.stdin", io.StringIO("restore\n")),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            code = current_cli.main(["--rollback", "0"])
        self.assertEqual(code, otterlib.EXIT_CANCELLED)

    def test_rollback_refused_in_live_session(self) -> None:
        stderr = io.StringIO()
        with (
            mock.patch.object(current_cli, "_is_live_session", return_value=True),
            contextlib.redirect_stderr(stderr),
            self.assertRaises(SystemExit) as ctx,
        ):
            current_cli.main(["--rollback"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_PREREQ)
        self.assertIn("live session", stderr.getvalue())

    def test_snapshot_only_with_comment(self) -> None:
        sudo_cmds: list[list[str]] = []

        def fake_sudo(cmd, check=False, capture=False):
            sudo_cmds.append(list(cmd))
            return subprocess.CompletedProcess(cmd, 0, "", "")

        stdout = io.StringIO()
        with (
            mock.patch.object(current_cli, "_snapshot_ready", return_value=(True, "ok")),
            mock.patch.object(otterlib, "sudo", side_effect=fake_sudo),
            mock.patch.object(otterlib, "log_journal", return_value=True),
            contextlib.redirect_stdout(stdout),
        ):
            code = current_cli.main(["--snapshot-only", "--comment", "first-run"])

        self.assertEqual(code, 0)
        self.assertEqual(sudo_cmds, [["timeshift", "--create", "--comments", "first-run", "--tags", "D"]])

    def test_channel_persists_user_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                mock.patch.object(otterlib, "log_journal", return_value=True),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(current_cli.main(["--channel", "preview"]), 0)
            cfg = otterlib.read_config(Path(tmp) / "otter" / "current.conf")
            self.assertEqual(cfg["CHANNEL"], "preview")


if __name__ == "__main__":
    unittest.main()
