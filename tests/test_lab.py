import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from threading import Thread
from unittest.mock import patch

from lab import compare, memory, smoke


class Comparisons(unittest.TestCase):
    def setUp(self):
        self.a = compare.load("examples/base.jsonl")
        self.b = compare.load("examples/candidate.jsonl")

    def test_pairing(self):
        out = compare.compare(self.a, self.b)
        self.assertEqual((out["wins"], out["losses"], out["ties"]), (2, 1, 3))
        self.assertAlmostEqual(out["delta_points"], 100/6)
        self.assertEqual(out, compare.compare(self.a, self.b))

    def test_equal_track_weights(self):
        for rows in (self.a, self.b):
            rows["extra"] = dict(rows["repo1"], task="extra", family="repo3")
        self.assertAlmostEqual(compare.compare(self.a, self.b)["delta_points"], 100*2/9)

    def test_different_protocol(self):
        self.b["web1"]["protocol"] = "other"
        with self.assertRaises(ValueError):
            compare.compare(self.a, self.b)

    def test_missing(self):
        del self.b["repo1"]
        with self.assertRaises(ValueError):
            compare.compare(self.a, self.b)

    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "bad"
            r = self.a["algo1"]
            for rows in ([r, r], [dict(r, passed=1)], [r, dict(r, model="z", task="x")]):
                path.write_text("\n".join(map(json.dumps, rows)))
                with self.assertRaises(ValueError):
                    compare.load(path)

    def test_shared_family(self):
        for row in (self.a, self.b):
            row["web1"]["family"] = row["repo1"]["family"]
        with self.assertRaises(ValueError):
            compare.compare(self.a, self.b)


class Metadata(unittest.TestCase):
    def test_targets(self):
        cfg = {"text_config": {"ple_layer_ids": [2], "hc_count": 4, "hidden_size": 2048,
                               "ple_embed_dim": 2048}}
        names = ["model.language_model.layers.1.ple." + x + ".weight"
                 for x in ("key_proj", "value_proj")]
        self.assertEqual(memory.plan(cfg, names)["trainable_parameters"], 114688)
        with self.assertRaises(ValueError):
            memory.plan(cfg, names[:1])
        with self.assertRaises(ValueError):
            memory.plan(cfg, names, 0)


class Smoke(unittest.TestCase):
    def test_json_types(self):
        self.assertFalse(smoke.check_answer("[1]", [True]))
        self.assertFalse(smoke.check_answer("Here is [1]", [1]))
        self.assertTrue(smoke.check_answer("[ 1, false ]", [1, False]))

    def test_endpoint(self):
        seen = []

        class Fake(BaseHTTPRequestHandler):
            def do_POST(self):
                prompt = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                seen.append(prompt["messages"][0]["content"])
                expected = smoke.PROBES[len(seen)-1]["expected"]
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"choices": [{"message": {
                    "content": json.dumps(expected)}}]}).encode())

            def log_message(self, *_):
                pass

        with HTTPServer(("127.0.0.1", 0), Fake) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with redirect_stdout(io.StringIO()), patch.dict("os.environ", {"LAB_API_KEY": ""}):
                    self.assertEqual(smoke.run(f"http://127.0.0.1:{server.server_port}/v1", "fake"), 0)
            finally:
                server.shutdown()
                thread.join()
        self.assertEqual(len(seen), 6)


if __name__ == "__main__":
    unittest.main()
