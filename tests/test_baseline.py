import argparse
import json
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from lab import baseline, bench


class Baseline(unittest.TestCase):
    def test_four_workers_one_call_each(self):
        tasks = bench.validate(bench.SUITE)
        barrier = threading.Barrier(4, timeout=10)
        first = {task["id"] for task in tasks[:4]}
        args = argparse.Namespace(workers=4)

        def fake_request(task, arm, options):
            self.assertEqual(arm, "candidate")
            if task["id"] in first:
                barrier.wait()
            return task["id"], {"returned_model": "mock"}

        with patch.object(bench, "request", side_effect=fake_request) as mock:
            _, _, answers = baseline.measure(tasks, args)
        self.assertEqual(mock.call_count, len(tasks))
        self.assertEqual([a[0] for a in answers], [t["id"] for t in tasks])

    def test_model_switch_aborts(self):
        args = argparse.Namespace(workers=1)
        answers = [("sample", {"returned_model": model}) for model in ["a", "b"]]
        with patch.object(bench, "request", side_effect=answers):
            with self.assertRaises(ValueError):
                baseline.measure([{}, {}], args)

    def test_fence_diagnostic(self):
        from lab.diagnose import unwrap
        self.assertEqual(unwrap("```python\ncode\n```"), "code")
        self.assertIsNone(unwrap("text\n```python\ncode\n```"))
        self.assertIsNone(unwrap("```\na\n```\n```\nb\n```"))
        self.assertIsNone(unwrap("def solve(data): return 1"))

    def test_published_run(self):
        docs = Path(__file__).resolve().parents[1] / "docs"
        folder = docs / "results/2026-12-22-unbound"
        meta = json.loads((folder / "run.json").read_text())
        first = [json.loads(line) for line in (folder / "candidate.jsonl").read_text().splitlines()]
        second = json.loads((folder / "diagnostic.json").read_text())
        tasks = bench.validate(bench.SUITE)
        page = (docs / "index.html").read_text()
        self.assertEqual(meta["digest"], bench.make_protocol(tasks, "core-v1")["digest"])
        self.assertEqual(second["digest"], meta["digest"])
        self.assertIsNone(meta["reference"])
        self.assertEqual([r["task"] for r in first], [r["id"] for r in tasks])
        self.assertEqual([r["task"] for r in second["rows"]], [r["id"] for r in tasks])
        for task, row in zip(tasks, first):
            self.assertEqual(row["protocol"], meta["digest"])
            self.assertEqual(row["cases"], len(task["cases"]))
            self.assertEqual(row["passed"], row["outcome"] == "pass")
            label = 'Passed' if row['passed'] else 'Runtime error'
            self.assertIn(f'<tr data-task="{row["task"]}">', page)
            self.assertIn(f'<td>{label}</td><td>{row["output_tokens"]:,}</td>'
                          f'<td>{row["seconds"]:.3f} s</td>', page)
        self.assertEqual(sum(r["passed"] for r in first), 1)
        self.assertIn("16.7%", page)
        self.assertEqual(sum(r["strict"] == "pass" for r in second["rows"]), 0)
        self.assertEqual(sum(r["after_unwrap"] == "pass" for r in second["rows"]), 4)
        self.assertTrue(all(r["single_fence"] for r in second["rows"]))
