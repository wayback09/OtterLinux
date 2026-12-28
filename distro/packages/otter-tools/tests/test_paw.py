"""Unit tests for the paw welcome wizard."""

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


def _load_paw():
    paw_path = str(SRC_DIR / "paw")
    loader = SourceFileLoader("paw_cli", paw_path)
    spec = spec_from_loader("paw_cli", loader)
    assert spec is not None
    mod = module_from_spec(spec)
    sys.modules["paw_cli"] = mod
    loader.exec_module(mod)
    return mod


paw_cli = _load_paw()


class TestPawMarkersAndCli(unittest.TestCase):
    def test_autostart_opens_only_once_when_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                mock.patch.object(paw_cli, "_can_use_gtk", return_value=True),
                mock.patch.object(
                    paw_cli, "run_gtk_wizard", return_value=otterlib.EXIT_CANCELLED
                ) as wizard,
            ):
                self.assertEqual(paw_cli.main(["--autostart"]), 0)
                self.assertEqual(paw_cli.main(["--autostart"]), 0)
                wizard.assert_called_once()

    def test_autostart_offers_install_in_live_session(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                mock.patch.object(paw_cli, "LIVE_MEDIUM_PATH", Path(tmp)),
                mock.patch.object(paw_cli, "_can_use_gtk", return_value=True),
                mock.patch.object(paw_cli, "run_live_welcome", return_value=0) as live,
                mock.patch.object(paw_cli, "run_gtk_wizard") as wizard,
            ):
                self.assertEqual(paw_cli.main(["--autostart"]), 0)
                live.assert_called_once()
                wizard.assert_not_called()

    def test_autostart_without_gtk_is_quiet_and_retries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                mock.patch.object(paw_cli, "_can_use_gtk", return_value=False),
                mock.patch.object(paw_cli, "run_cli_wizard") as wizard,
            ):
                self.assertEqual(paw_cli.main(["--autostart"]), 0)
                wizard.assert_not_called()
                self.assertFalse(paw_cli.marker_path().exists())

    def test_skip_writes_marker_and_autostart_exits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(paw_cli.main(["--skip"]), 0)
                marker = Path(tmp) / "otter" / "paw-done"
                self.assertTrue(marker.is_file())
                self.assertEqual(otterlib.read_config(marker)["STATUS"], "skipped")

                with mock.patch.object(paw_cli, "run_cli_wizard") as m_cli:
                    self.assertEqual(paw_cli.main(["--autostart"]), 0)
                    m_cli.assert_not_called()

    def test_reset_removes_marker_and_runs_wizard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "otter" / "paw-done"
            marker.parent.mkdir(parents=True)
            marker.write_text("STATUS=skipped\n", encoding="utf-8")

            calls: list[list[str]] = []

            def fake_run(cmd, check=False, capture=False, **kwargs):
                calls.append(list(cmd))
                return subprocess.CompletedProcess(cmd, 0, "", "")

            stdout = io.StringIO()
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                mock.patch.object(otterlib, "run", side_effect=fake_run),
                mock.patch.object(otterlib, "log_journal", return_value=True),
                mock.patch.object(paw_cli, "_network_state", return_value=(True, "connected")),
                contextlib.redirect_stdout(stdout),
            ):
                code = paw_cli.main(["--reset", "--cli", "--yes"])

            self.assertEqual(code, 0)
            self.assertEqual(otterlib.read_config(marker)["STATUS"], "completed")
            self.assertTrue(any(Path(c[0]).name == "riffle" and c[1] == "light" for c in calls))
            self.assertTrue(any(Path(c[0]).name == "current" and "--snapshot-only" in c for c in calls))
            self.assertFalse(any(Path(c[0]).name == "den" for c in calls))
            self.assertIn("Type 'otter' any time", stdout.getvalue())

    def test_interactive_cli_handles_opt_ins_and_continues_on_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            calls: list[list[str]] = []

            def fake_run(cmd, check=False, capture=False, **kwargs):
                calls.append(list(cmd))
                if Path(cmd[0]).name == "current":
                    return subprocess.CompletedProcess(cmd, 4, "", "not btrfs")
                return subprocess.CompletedProcess(cmd, 0, "", "")

            sudo_calls: list[list[str]] = []

            def fake_sudo(cmd, check=False, capture=False):
                sudo_calls.append(list(cmd))
                return subprocess.CompletedProcess(cmd, 0, "", "")

            # Answers: theme=dusk, flathub=y, keepassxc=n, mpv=n, steam=n, snapshot=y
            stdin = io.StringIO("dusk\ny\nn\nn\nn\ny\n")
            stdout = io.StringIO()
            stderr = io.StringIO()
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                mock.patch.object(otterlib, "have", return_value=True),
                mock.patch.object(otterlib, "run", side_effect=fake_run),
                mock.patch.object(otterlib, "sudo", side_effect=fake_sudo),
                mock.patch.object(otterlib, "log_journal", return_value=True),
                mock.patch.object(paw_cli, "_network_state", return_value=(False, "offline")),
                mock.patch("sys.stdin", stdin),
                contextlib.redirect_stdout(stdout),
                contextlib.redirect_stderr(stderr),
            ):
                code = paw_cli.main(["--cli"])

            self.assertEqual(code, 0)
            self.assertTrue(any(Path(c[0]).name == "riffle" and c[1] == "dusk" for c in calls))
            self.assertEqual(len(sudo_calls), 1)
            self.assertEqual(sudo_calls[0][:3], ["flatpak", "remote-add", "--if-not-exists"])
            self.assertTrue((Path(tmp) / "otter" / "paw-done").is_file())
            self.assertIn("Continuing without a snapshot", stdout.getvalue())

    def test_version_and_invalid_flag_combination(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(paw_cli.main(["--version"]), 0)
        self.assertEqual(stdout.getvalue().strip(), "otter-tools 1.0-dev")

        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as ctx:
            paw_cli.main(["--skip", "--reset"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_USAGE)


if __name__ == "__main__":
    unittest.main()
