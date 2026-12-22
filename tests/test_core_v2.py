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
