"""Review gates for new public suites and published comparisons."""
import json
import re
import unittest
from pathlib import Path
from lab import bench


ROOT = Path(__file__).resolve().parents[1]
CORE = "778037159bf5ede16b5132469c6937abdd9c1a300a685b9ccf07777b12a7458c"


def validate_entries(entries):
    if not isinstance(entries, list):
        raise ValueError("Board must be an array")
    seen = set()
    for row in entries:
        keys = {"name", "hardware", "candidate", "opus", "issue", "digest"}
        if not isinstance(row, dict) or set(row) != keys or row["digest"] != CORE:
            raise ValueError("Unrecognized fields or protocol")
        for field in ("name", "hardware"):
            if not isinstance(row[field], str) or not 1 <= len(row[field].strip()) <= 120:
                raise ValueError("Configuration and hardware are required")
        if type(row["issue"]) is not int or row["issue"] <= 0 or row["issue"] in seen:
            raise ValueError("A unique public evidence issue is required")
        seen.add(row["issue"])
        for key in ("candidate", "opus"):
            value = row[key]
            if type(value) not in (int, float) or not 0 <= value <= 100:
                raise ValueError("Expected a percentage")
            if min(abs(value - n*100/6) for n in range(7)) > 0.00001:
                raise ValueError("Use full precision from the six-task report")


class Standards(unittest.TestCase):
    def test_versioned_suites(self):
        for folder in (ROOT / "benchmarks").iterdir():
            if folder.is_dir():
                self.assertRegex(folder.name, r"^[a-z][a-z0-9-]*-v[1-9][0-9]*$")
                bench.validate(folder)

    def test_frozen_core(self):
        tasks = bench.validate(bench.SUITE)
        self.assertEqual(bench.make_protocol(tasks, "core-v1")["digest"], CORE)
        self.assertEqual(sum(len(t["cases"]) for t in tasks), 31)

    def test_community(self):
        validate_entries(json.loads((ROOT / "docs/community.json").read_text()))

    def test_invalid_results(self):
        ok = dict(name="synthetic", hardware="fixture", candidate=100/6,
                  opus=50, issue=1, digest=CORE)
        validate_entries([ok])
        for rows in ([ok, ok], [dict(ok, opus=96)], [dict(ok, issue=-1)],
                     [dict(ok, hardware="")], [dict(ok, digest="unknown")]):
            with self.assertRaises(ValueError):
                validate_entries(rows)

    def test_local_links(self):
        for page in [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf8")):
                if not link.startswith(("https://", "#")):
                    self.assertTrue((page.parent / link.split("#")[0]).exists(), link)
