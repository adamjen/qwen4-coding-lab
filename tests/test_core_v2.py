import unittest
from unittest.mock import patch
from lab import bench


class V2(unittest.TestCase):
    def setUp(self):
        self.tasks = bench.validate(bench.CURRENT)
        self.protocol = bench.make_protocol(self.tasks, "core-v2")
        self.code = "def solve(data):\n    return data\n"

    def test_extract(self):
        self.assertEqual(bench.extract(self.code), (self.code, "raw"))
        for marker in ("```", "~~~", "````"):
            for label in ("python", "py", "Python3", "", " PYTHON "):
                wrapped = "Here\n" + marker + label + "\n" + self.code + marker + "\nDone"
                self.assertEqual(bench.extract(wrapped), (self.code, "fenced"))
        self.assertEqual(bench.extract("```py\r\nx\r\n```")[0], "x\r\n")

    def test_invalid(self):
        for code in [None, "", "```py\nx", "```py\nx\n~~~", "```js\nx\n```",
                     "```\nx\n```\n```\ny\n```", "x"*64001, "```\n\n```"]:
            self.assertIsNone(bench.extract(code)[0])

    @patch("lab.bench.grade")
    def test_same_answer_audit(self, grade):
        grade.side_effect = ["wrong","runtime_error"]
        original = "```py\n" + self.code + "```"
        status, audit = bench.evaluate(self.tasks[0], original, "stop", self.protocol)
        self.assertEqual((status,audit["strict_outcome"]), ("wrong","runtime_error"))
        self.assertEqual([c.args[1] for c in grade.call_args_list], [self.code,original])
        grade.reset_mock()
        self.assertEqual(bench.evaluate(self.tasks[0], original, "length", self.protocol)[0],"truncated")
        grade.assert_not_called()
        grade.side_effect = ["runtime_error"]
        bench.evaluate(self.tasks[0],original,"stop",{"version":"python-function-v1"})
        grade.assert_called_once_with(self.tasks[0],original)

    def test_unchanged_core(self):
        self.assertEqual(len(self.tasks),18)
        for t in bench.validate(bench.SUITE):
            self.assertIn(t,self.tasks)


class CatalogChecks(unittest.TestCase):
    def test_public_rows(self):
        from lab import catalog
        entries = catalog.build(catalog.ROOT / "reports")
        first = next(r for r in entries if r["author"] == "@aryan0078" and r["id"] == "20261222-core-v2")
        self.assertEqual((first["passed"], first["original"], first["hard"], first["strict"],
                          first["fenced"], first["opus"]), (14, 4, 10, 0, 17, None))
        self.assertEqual(first["tracks"], {"web": 6, "algo": 3, "repo": 5})
        self.assertEqual(catalog.DIGEST, "1aec42e44464c643256d7ecc567c100fe31f5a655144fffaafb5afb0fd30cef9")

    def test_reject_incomplete_or_forged(self):
        import tempfile
        import json
        from pathlib import Path
        from lab import catalog
        example = catalog.ROOT / "reports/aryan0078/20261222-core-v2/candidate.jsonl"
        lines = example.read_text().splitlines()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "rows.jsonl"
            for wrong in (lines[:-1], lines + [lines[0]],
                          [json.dumps(dict(json.loads(lines[0]), passed=True))]+lines[1:]):
                path.write_text("\n".join(wrong))
                with self.assertRaises(ValueError):
                    catalog.summary(path, "qwen4")
