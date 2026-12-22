"""Resolve LoRA targets from pinned HF metadata without loading tensor data."""
import json
from pathlib import Path
from urllib.request import urlopen

MODELS = json.loads((Path(__file__).resolve().parents[1] / "models.json").read_text())


def plan(config, weights, rank=8):
    c = config["text_config"]
    if type(rank) is not int or rank < 1:
        raise ValueError("rank must be a positive integer")
    targets = {}
    for layer in c["ple_layer_ids"]:
        prefix = f"model.language_model.layers.{layer - 1}.ple."
        for name, streams in [("key_proj", c["hc_count"]), ("value_proj", 1)]:
            target = prefix + name
            if target + ".weight" not in weights:
                raise ValueError(f"Missing weight for {target}")
            width, out = c["ple_embed_dim"], c["hidden_size"] * streams
            if rank > min(width, out):
                raise ValueError("rank exceeds projection dimension")
            targets[target] = {"in": width, "out": out, "parameters": rank * (width + out)}
    if not targets:
        raise ValueError("No PLE layers found")
    return {"rank": rank, "targets": targets,
            "trainable_parameters": sum(v["parameters"] for v in targets.values())}


def inspect(model, rank):
    ref = MODELS[model]
    if ref["format"] != "HF":
        raise ValueError("Use an HF source for the training plan")
    root = "https://huggingface.co/{id}/resolve/{revision}/".format(**ref)

    def read(filename):
        with urlopen(root + filename, timeout=30) as response:
            return json.load(response)

    return {"source": ref, **plan(read("config.json"),
                                  read("model.safetensors.index.json")["weight_map"], rank)}
