"""Unit tests for the riffle CLI."""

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


def _load_riffle():
    riffle_path = str(SRC_DIR / "riffle")
    loader = SourceFileLoader("riffle_cli", riffle_path)
    spec = spec_from_loader("riffle_cli", loader)
    assert spec is not None
    mod = module_from_spec(spec)
    sys.modules["riffle_cli"] = mod
    loader.exec_module(mod)
    return mod


riffle_cli = _load_riffle()


class TestThemeNames(unittest.TestCase):
    def test_theme_names_for_modes_and_accents(self) -> None:
        light = riffle_cli.theme_names("light", "teal")
        self.assertEqual(light["gtk"], "Riverbend")
        self.assertEqual(light["icons"], "Papirus")

        clay = riffle_cli.theme_names("light", "clay")
        self.assertEqual(clay["gtk"], "Riverbend-Clay")

        dusk = riffle_cli.theme_names("dusk", "river")
        self.assertEqual(dusk["gtk"], "Riverbend-Dusk-River")
        self.assertEqual(dusk["icons"], "Papirus-Dark")


class TestConfigBackups(unittest.TestCase):
    def test_terminal_update_backs_up_existing_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            term_rc = Path(tmp) / "xfce4" / "terminal" / "terminalrc"
            term_rc.parent.mkdir(parents=True)
            term_rc.write_text("[Configuration]\nFontName=Monospace 10\nColorBackground=#000000\n", encoding="utf-8")

            with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}):
                self.assertTrue(riffle_cli._apply_terminal_theme("dusk"))

            bak = term_rc.with_name("terminalrc.otter.bak")
            self.assertTrue(bak.is_file())
            self.assertIn("ColorBackground=#000000", bak.read_text(encoding="utf-8"))
            updated = term_rc.read_text(encoding="utf-8")
            self.assertIn("FontName=Monospace 10", updated)
            self.assertIn("ColorBackground=#0d1413", updated)


class TestApplyAndCli(unittest.TestCase):
    def test_apply_requires_xfconf(self) -> None:
        stderr = io.StringIO()
        with (
            mock.patch.object(otterlib, "have", return_value=False),
            contextlib.redirect_stderr(stderr),
            self.assertRaises(SystemExit) as ctx,
        ):
            riffle_cli.main(["light"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_PREREQ)
        self.assertIn("Xfce session", stderr.getvalue())

    def test_dusk_and_accent_keep_mode_and_update_xfconf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            calls: list[list[str]] = []

            def fake_run(cmd, check=False, capture=False, **kwargs):
                calls.append(list(cmd))
                if cmd[:4] == ["xfconf-query", "-c", "xfce4-desktop", "-l"]:
                    return subprocess.CompletedProcess(
                        cmd,
                        0,
                        "/backdrop/screen0/monitor0/workspace0/last-image\n",
                        "",
                    )
                return subprocess.CompletedProcess(cmd, 0, "", "")

            stdout = io.StringIO()
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                mock.patch.object(otterlib, "have", side_effect=lambda c: c == "xfconf-query"),
                mock.patch.object(otterlib, "run", side_effect=fake_run),
                mock.patch.object(riffle_cli, "_theme_installed", return_value=True),
                mock.patch.object(otterlib, "log_journal", return_value=True),
                contextlib.redirect_stdout(stdout),
            ):
                self.assertEqual(riffle_cli.main(["dusk"]), 0)
                self.assertEqual(riffle_cli.main(["accent", "clay"]), 0)

            saved = otterlib.read_config(Path(tmp) / "otter" / "theme.conf")
            self.assertEqual(saved["MODE"], "dusk")
            self.assertEqual(saved["ACCENT"], "clay")
            self.assertIn(["xfconf-query", "-c", "xsettings", "-p", "/Net/ThemeName", "-s", "Riverbend-Dusk-Clay"], calls)
            self.assertIn(["xfconf-query", "-c", "xfwm4", "-p", "/general/theme", "-s", "Riverbend-Dusk-Clay"], calls)
            self.assertIn("Firefox, LibreOffice, and Thunar", stdout.getvalue())

    def test_missing_theme_falls_back_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            calls: list[list[str]] = []

            def fake_run(cmd, check=False, capture=False, **kwargs):
                calls.append(list(cmd))
                return subprocess.CompletedProcess(cmd, 0, "", "")

            stdout = io.StringIO()
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                mock.patch.object(otterlib, "have", side_effect=lambda c: c == "xfconf-query"),
                mock.patch.object(otterlib, "run", side_effect=fake_run),
                mock.patch.object(riffle_cli, "_theme_installed", return_value=False),
                mock.patch.object(otterlib, "log_journal", return_value=True),
                contextlib.redirect_stdout(stdout),
            ):
                code = riffle_cli.main(["light"])

            self.assertEqual(code, 0)
            self.assertEqual(calls, [])
            self.assertIn("missing package", stdout.getvalue())

    def test_auto_exits_prereq_and_bad_accent_exits_usage(self) -> None:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as ctx:
            riffle_cli.main(["auto"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_PREREQ)

        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as ctx:
            riffle_cli.main(["accent", "neon"])
        self.assertEqual(ctx.exception.code, otterlib.EXIT_USAGE)

    def test_version_and_status(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(riffle_cli.main(["--version"]), 0)
        self.assertEqual(stdout.getvalue().strip(), "otter-tools 1.0-dev")

        with tempfile.TemporaryDirectory() as tmp:
            stdout = io.StringIO()
            with (
                mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}),
                mock.patch.object(otterlib, "have", return_value=False),
                contextlib.redirect_stdout(stdout),
            ):
                self.assertEqual(riffle_cli.main(["status"]), 0)
            self.assertIn("mood        light / teal", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
