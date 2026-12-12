"""Unit tests for otterlib.py."""

from __future__ import annotations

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


class TestConfig(unittest.TestCase):
    def test_read_config_missing_returns_defaults(self) -> None:
        defaults = {"SNAPSHOT": "yes", "SNAPSHOT_KEEP": "5"}
        got = otterlib.read_config("/nonexistent/otter/missing.conf", defaults=defaults)
        self.assertEqual(got, defaults)
        got["SNAPSHOT"] = "no"
        self.assertEqual(defaults["SNAPSHOT"], "yes")

    def test_read_and_write_config_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "nested" / "current.conf"
            otterlib.write_config(
                cfg,
                {"SNAPSHOT": "yes", "COMMENT": "before update", "QUOTE": "x#y"},
                header="otter test config",
            )
            loaded = otterlib.read_config(cfg, defaults={"EXTRA": "1"})
            self.assertEqual(
                loaded,
                {
                    "EXTRA": "1",
                    "SNAPSHOT": "yes",
                    "COMMENT": "before update",
                    "QUOTE": "x#y",
                },
            )

    def test_read_config_ignores_comments_and_strips_quotes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "os-release"
            cfg.write_text(
                '# comment\n\nPRETTY_NAME="Debian GNU/Linux 13"\nID=debian\nINVALID_LINE\n',
                encoding="utf-8",
            )
            loaded = otterlib.read_config(cfg)
            self.assertEqual(loaded["PRETTY_NAME"], "Debian GNU/Linux 13")
            self.assertEqual(loaded["ID"], "debian")
            self.assertNotIn("INVALID_LINE", loaded)


class TestFormatting(unittest.TestCase):
    def test_human_size(self) -> None:
        self.assertEqual(otterlib.human_size(0), "0 B")
        self.assertEqual(otterlib.human_size(512), "512 B")
        self.assertEqual(otterlib.human_size(1536), "1.5 KB")
        self.assertEqual(otterlib.human_size(1024**3 * 1.25), "1.2 GB")

    def test_human_time(self) -> None:
        self.assertEqual(otterlib.human_time(0), "0 seconds")
        self.assertEqual(otterlib.human_time(1), "1 second")
        self.assertEqual(otterlib.human_time(125), "2 minutes")
        self.assertEqual(otterlib.human_time(3 * 86400 + 4 * 3600 + 300), "3 days, 4 hours")


class TestConfirm(unittest.TestCase):
    def test_yes_flag_bypasses_prompt(self) -> None:
        self.assertTrue(otterlib.confirm("Proceed?", default=False, yes=True))

    def test_empty_uses_default(self) -> None:
        with mock.patch("sys.stdin", io.StringIO("\n")), mock.patch("sys.stdout", io.StringIO()):
            self.assertFalse(otterlib.confirm("Proceed?", default=False))
        with mock.patch("sys.stdin", io.StringIO("\n")), mock.patch("sys.stdout", io.StringIO()):
            self.assertTrue(otterlib.confirm("Proceed?", default=True))

    def test_explicit_yes_and_no(self) -> None:
        with mock.patch("sys.stdin", io.StringIO("yes\n")), mock.patch("sys.stdout", io.StringIO()):
            self.assertTrue(otterlib.confirm("Proceed?", default=False))
        with mock.patch("sys.stdin", io.StringIO("n\n")), mock.patch("sys.stdout", io.StringIO()):
            self.assertFalse(otterlib.confirm("Proceed?", default=True))

    def test_eof_cancels(self) -> None:
        with mock.patch("sys.stdin", io.StringIO("")), mock.patch("sys.stdout", io.StringIO()):
            self.assertFalse(otterlib.confirm("Proceed?", default=True))


class TestRunAndSudo(unittest.TestCase):
    def test_run_missing_command_raises_prereq(self) -> None:
        with self.assertRaises(otterlib.OtterError) as ctx:
            otterlib.run(["definitely-not-a-real-otter-cmd-xyz"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_PREREQ)

    def test_run_missing_command_unchecked_returns_127(self) -> None:
        proc = otterlib.run(["definitely-not-a-real-otter-cmd-xyz"], check=False, capture=True)
        self.assertEqual(proc.returncode, 127)
        self.assertIn("command not found", proc.stderr)

    def test_run_timeout_unchecked_returns_124(self) -> None:
        with mock.patch("subprocess.run", side_effect=subprocess.TimeoutExpired(["sleep", "5"], 0.1)):
            proc = otterlib.run(["sleep", "5"], check=False, capture=True, timeout=0.1)
        self.assertEqual(proc.returncode, 124)
        self.assertIn("timed out", proc.stderr)

    def test_sudo_prefixes_when_not_root(self) -> None:
        with (
            mock.patch.object(otterlib, "is_root", return_value=False),
            mock.patch.object(otterlib, "have", return_value=True),
            mock.patch.object(otterlib, "run") as m_run,
        ):
            otterlib.sudo(["apt", "update"])
            m_run.assert_called_once_with(["sudo", "apt", "update"], check=True, capture=False)

    def test_sudo_omits_prefix_when_root(self) -> None:
        with (
            mock.patch.object(otterlib, "is_root", return_value=True),
            mock.patch.object(otterlib, "run") as m_run,
        ):
            otterlib.sudo(["apt", "update"])
            m_run.assert_called_once_with(["apt", "update"], check=True, capture=False)


class TestExitCodes(unittest.TestCase):
    def test_exit_codes_match_spec(self) -> None:
        self.assertEqual(otterlib.EXIT_OK, 0)
        self.assertEqual(otterlib.EXIT_ERROR, 1)
        self.assertEqual(otterlib.EXIT_USAGE, 2)
        self.assertEqual(otterlib.EXIT_CANCELLED, 3)
        self.assertEqual(otterlib.EXIT_PREREQ, 4)
        self.assertEqual(otterlib.EXIT_REBOOT, 10)


if __name__ == "__main__":
    unittest.main()
