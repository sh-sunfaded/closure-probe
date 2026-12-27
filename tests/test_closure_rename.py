"""2026-12-27 の配布名・(import)名・(CLI)名の検査。"""
import contextlib
import importlib
import io
import pathlib
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class TestClosureRename(unittest.TestCase):
    def test_distribution_metadata(self):
        with (ROOT / "pyproject.toml").open("rb") as fh:
            data = tomllib.load(fh)
        self.assertEqual(data["project"]["name"], "closure-probe")
        self.assertEqual(data["project"]["dependencies"], ["closure-scorer>=0.1.0"])
        self.assertEqual(data["project"]["scripts"], {"closure-probe": "closure_probe.cli:main"})
        self.assertEqual(data["tool"]["setuptools"]["packages"]["find"]["include"], ["closure_probe*"])

    def test_package_import(self):
        package = importlib.import_module("closure_probe")
        self.assertTrue(hasattr(package, "MLPSubject"))
        self.assertTrue(hasattr(package, "classify"))

    def test_cli_uses_closure_probe_name(self):
        cli = importlib.import_module("closure_probe.cli")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as raised:
            cli.main(["--help"])
        self.assertEqual(raised.exception.code, 0)
        self.assertIn("closure-probe", out.getvalue())
        demo_out = io.StringIO()
        with contextlib.redirect_stdout(demo_out):
            cli.run_demo(steps=1, batch=1, seed=61, thetas=(0.05,))
        self.assertIn("Closure Probe", demo_out.getvalue())


if __name__ == "__main__":
    unittest.main()
