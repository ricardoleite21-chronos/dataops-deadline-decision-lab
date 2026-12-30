"""Regression tests for the published command-line entry point and its outputs."""
import contextlib
import csv
import io
import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

class CliTests(unittest.TestCase):
    def invoke(self, root, *extra):
        target = root / "reports"
        dashboard = root / "report.html"
        args = [str(ROOT / "src/replay.py"), "--out", str(target),
                "--dashboard", str(dashboard), *extra]
        with patch.object(sys, "argv", args), contextlib.redirect_stdout(io.StringIO()) as out:
            runpy.run_path(str(ROOT / "src/replay.py"), run_name="__main__")
        return target, dashboard, out.getvalue()

    def test_default_cli_reproduces_all_published_outputs_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as path:
            target, dashboard, summary = self.invoke(Path(path))
            for name in ["scorecard.json", "event-replay.csv"]:
                self.assertEqual((target / name).read_bytes(), (ROOT / "results" / name).read_bytes())
            self.assertEqual(dashboard.read_bytes(), (ROOT / "dashboard.html").read_bytes())
            self.assertEqual(summary.splitlines(), [
                "handoff warn baseline", "transient retry baseline", "shared-source upstream baseline"])

    def test_alternative_seed_generates_consistent_new_artifacts(self):
        with tempfile.TemporaryDirectory() as path:
            target, dashboard, _ = self.invoke(Path(path), "--seed", "41108")
            scores = json.loads((target / "scorecard.json").read_text())
            self.assertNotEqual(scores, json.loads((ROOT / "results/scorecard.json").read_text()))
            with (target / "event-replay.csv").open(newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 1920)
            for scenario, policies in scores.items():
                for policy, metrics in policies.items():
                    group = [r for r in rows if r["scenario"] == scenario and r["policy"] == policy]
                    self.assertEqual(len(group), 160)
                    self.assertEqual(sum(int(r["final"]) > int(r["due"]) for r in group), metrics["late"])
            html = dashboard.read_text()
            self.assertIn('"seed":41108', html)
            self.assertNotIn("___DATA___", html)
