import hashlib
import json
import unittest

from lab import colab, partitions


class Tokenizer:
    unk_token_id = -1

    def apply_chat_template(self, messages, **kwargs):
        return messages[0]["content"]

    def encode(self, text, **kwargs):
        return list(text.encode())

    def convert_tokens_to_ids(self, text):
        return 1234


def read(data):
    return colab.release(data, hashlib.sha256(data).hexdigest())


class ColabChecks(unittest.TestCase):
    def test_resource_gates(self):
        gb = colab.GIB
        colab.resources("proxy", 6*gb, 5*gb, False)
        colab.resources("unbound", 120*gb, 125*gb, True)
        for device, disk, bf16 in [(80, 160, True), (140, 80, True), (140, 150, False)]:
            with self.assertRaises(ValueError):
                colab.resources("unbound", device*gb, disk*gb, bf16)

    def test_mask_and_cap(self):
        row = {"prompt": "XYZ", "completion": "AB"}
        self.assertEqual(colab.encode(Tokenizer(), row, 6),
                         ([88, 89, 90, 65, 66, 1234], [-100]*3 + [65, 66, 1234]))
        with self.assertRaises(ValueError):
            colab.encode(Tokenizer(), row, 5)

    def test_minimized_input_only(self):
        ok = b'{"prompt":"synthetic input","completion":"synthetic label"}'
        self.assertEqual(read(ok), [json.loads(ok)])
        with self.assertRaises(ValueError):
            colab.release(ok, "0"*64)
        for data in [b"", ok+b"\n"+ok, ok[:-1]+b',"extra":1}',
                     ok[:-1]+b',"prompt":"duplicate"}', b"[]",
                     ok.replace(b"label", b"<|im_end|>")]:
            with self.assertRaises(ValueError):
                read(data)

    def test_public_overlap_rejected(self):
        task = partitions.bench.public_tasks(partitions.ROOT/"benchmarks/core-v2")[0]
        for text in (task["prompt"], task["reference"]):
            for key in ("prompt", "completion"):
                row = {"prompt": "dummy", "completion": "dummy", key: text}
                with self.assertRaises(ValueError):
                    read(json.dumps(row).encode())
