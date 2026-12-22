"""Network-free tests. CI verifies reference programs separately in Docker."""
import argparse
import io
import json
import os
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lab import bench


class Benchmark(unittest.TestCase):
    def setUp(self):
        self.tasks = bench.validate(bench.SUITE)
        self.args = argparse.Namespace(model="local", base_url="http://localhost:5000/v1",
                                       with_opus=True, max_tokens=4096)

    def test_standards(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            for t in self.tasks:
                (folder / (t["id"] + ".json")).write_text(json.dumps(t))
            self.assertEqual(bench.validate(folder), self.tasks)
            t = self.tasks[0]
            path = folder / (t["id"] + ".json")
            for change in ({"author": ""}, {"license": "unknown"}, {"cases": t["cases"][:3]},
                           {"cases": [t["cases"][0]] * 5}, {"family": self.tasks[1]["family"]},
                           {"track": "web"}, {"command": "forbidden"}):
                path.write_text(json.dumps(dict(t, **change)))
                with self.assertRaises(ValueError):
                    bench.validate(folder)

    @patch.dict(os.environ, {"LAB_API_KEY": "test-local", "ANTHROPIC_API_KEY": "test-remote"})
    @patch("lab.bench.build_opener")
    def test_payloads(self, opener):
        prompts = []
        for arm, response in [
            ("candidate", {"model": "local", "choices": [{"message": {"content": "code"}}]}),
            ("opus", {"model": bench.OPUS, "content": [{"type": "thinking", "thinking": "skip"},
                                                      {"type": "text", "text": "code"}]})]:
            client = opener.return_value
            client.open.return_value = io.BytesIO(json.dumps(response).encode())
            code, _ = bench.request(self.tasks[0], arm, self.args)
            self.assertEqual(code, "code")
            req = client.open.call_args.args[0]
            body = json.loads(req.data)
            self.assertEqual(body["max_tokens"], 4096)
            prompts.append(body["messages"])
            self.assertNotIn(self.tasks[0]["reference"], body["messages"][0]["content"])
            self.assertNotIn("test-local" if arm == "opus" else "test-remote", str(req.headers))
        self.assertEqual(prompts[0], prompts[1])
        client.open.return_value = io.BytesIO(b'{"model":"other"}')
        with self.assertRaises(ValueError):
            bench.request(self.tasks[0], "opus", self.args)

    @patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test"})
    @patch("lab.bench.preflight")
    @patch("lab.bench.request")
    @patch("lab.bench.sandbox")
    def test_paired_run(self, sandbox, request, preflight):
        def answer(task, arm, args):
            sandbox.return_value = ("ok", [c["expected"] for c in task["cases"]])
            return "fake", {"returned_model": arm, "finish": "stop" if arm == "opus" else "length"}

        request.side_effect = answer
        with TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            self.args.out = Path(d) / "compare"
            bench.run(self.tasks, self.args, {"digest": "fixture"})
            report = json.loads((self.args.out / "report.json").read_text())
            self.assertEqual(report["comparison"]["delta_points"], -100)
            self.assertEqual(request.call_count, len(self.tasks)*2)
            with self.assertRaises(ValueError):
                bench.run(self.tasks, self.args, {"digest": "fixture"})
            self.args.out = Path(d) / "broken"
            request.side_effect = TimeoutError()
            with self.assertRaises(RuntimeError):
                bench.run(self.tasks, self.args, {"digest": "fixture"})
            self.assertFalse((self.args.out / "report.json").exists())

    @patch("lab.bench.sandbox")
    def test_wrong_answers(self, sandbox):
        task = self.tasks[0]
        sandbox.return_value = ("ok", [None])
        self.assertEqual(bench.grade(task, "sample"), "wrong")
        self.assertEqual(bench.grade(task, ""), "invalid_submission")
        sandbox.return_value = ("timeout", None)
        self.assertEqual(bench.grade(task, "sample"), "timeout")
