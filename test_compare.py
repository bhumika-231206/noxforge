"""Contract tests for the public two-pass experiment."""
import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import noxforge as nx

ROOT = Path(__file__).resolve().parent


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.a, self.b = [
            nx.read_report(ROOT / "examples" / f"{side}.json")
            for side in ("forward", "reverse")
        ]

    def render(self):
        with redirect_stdout(io.StringIO()) as out:
            nx.compare(self.a, self.b)
        return out.getvalue()

    def test_demo_runs_outside_repo(self):
        with tempfile.TemporaryDirectory() as d:
            output = subprocess.check_output(
                [sys.executable, str(ROOT / "noxforge.py"), "demo"], cwd=d, text=True)
        self.assertIn("Synthetic", output)
        self.assertIn(self.render(), output)
        self.assertIn("| 4 | 16.00 | 15.00 | -6.2% |", output)

    def test_works_with_bench_output(self):
        def fake(name, history, prompt, options):
            return dict(eval_count=options["num_thread"], eval_duration=10**9)
        with (patch.object(nx, "models", return_value={"m": {"digest": "private"}}),
              patch.object(nx, "api", return_value={"version": "test"}),
              patch.object(nx, "ask", side_effect=fake),
              redirect_stdout(io.StringIO())):
            self.a = nx.bench("m", [2, 4], 3)
            self.b = nx.bench("m", [4, 2], 3)
        self.assertIn("Clear lead in both passes: 4", self.render())

    def test_cli_no_server_or_identifiers(self):
        with tempfile.TemporaryDirectory() as d:
            paths = [Path(d) / name for name in ("a.json", "b.json")]
            for path, data in zip(paths, (self.a, self.b)):
                data.update(model="private", prompt="private", digest="private")
                path.write_text(json.dumps(data), encoding="utf-8")
            before = [p.read_bytes() for p in paths]
            with (patch("sys.argv", ["noxforge", "compare", *map(str, paths)]),
                  patch.object(nx, "request", side_effect=AssertionError),
                  redirect_stdout(io.StringIO()) as out):
                nx.main()
            self.assertNotIn("private", out.getvalue())
            self.assertEqual(before, [p.read_bytes() for p in paths])

    def test_order_changes_leader(self):
        x, y, _ = self.b["profiles"]
        x["threads"], y["threads"] = y["threads"], x["threads"]
        self.b["profiles"][0:2] = [y, x]
        self.assertIn("lead changed", self.render())

    def test_touching_ranges(self):
        self.b["profiles"][0]["samples"][-1] = self.b["profiles"][1]["samples"][0]
        self.assertIn("Inconclusive", self.render())

    def test_reverse_required(self):
        with self.assertRaisesRegex(ValueError, "reverse order"):
            nx.compare(self.a, self.a)

    def test_mismatch_before_output(self):
        for key in ("runtime", "digest", "arch", "logical_cpus", "os", "prompt", "options"):
            other = copy.deepcopy(self.b)
            other[key] = {"logical_cpus": 4, "options": dict(other["options"], num_ctx=4096)}.get(key, "changed")
            with (self.subTest(key=key), redirect_stdout(io.StringIO()) as out,
                  self.assertRaisesRegex(ValueError, key)):
                nx.compare(self.a, other)
            self.assertEqual(out.getvalue(), "")

    def test_bad_rows(self):
        for data in ({"threads": True}, {"threads": 4}, {"samples": []},
                     {"samples": [None] * 3}, {"median_tps": float("nan")},
                     {"median_tps": 123}):
            other = copy.deepcopy(self.b)
            other["profiles"][0].update(data)
            with self.subTest(data=data), self.assertRaises(ValueError):
                nx.compare(self.a, other)

    def test_bad_counters(self):
        for key, value in (("tps", 77), ("tokens", -1), ("eval_ns", 0), ("tokens", 10**320)):
            other = copy.deepcopy(self.b)
            other["profiles"][0]["samples"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                nx.compare(self.a, other)

    def test_unbalanced_passes(self):
        row = self.b["profiles"][0]
        row["samples"].append(row["samples"][1])
        with self.assertRaisesRegex(ValueError, "same sample count"):
            self.render()
