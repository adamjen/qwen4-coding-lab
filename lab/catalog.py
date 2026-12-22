"""Validate independent contributor folders and build a compact public index."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
from . import bench, compare

ROOT = Path(__file__).resolve().parents[1]
TASKS = {t["id"]: t for t in bench.public_tasks(bench.CURRENT)}
ORIGINAL = {t["id"] for t in bench.public_tasks(bench.SUITE)}
DIGEST = bench.make_protocol(list(TASKS.values()), bench.CURRENT.name)["digest"]
STATES = {"pass", "wrong", "truncated", "invalid_submission", "invalid_output",
          "runtime_error", "timeout"}
FORMATS = {"raw", "fenced", "truncated", "invalid", "ambiguous"}


def require(check, message):
    if not check:
        raise ValueError(message)


def summary(file, model):
    rows = compare.load(file)
    require(rows.keys() == TASKS.keys(), "Missing or extra tasks")
    ids = set()
    for key, row in rows.items():
        task = TASKS[key]
        standard = {"task", "family", "track", "model", "protocol", "outcome",
                    "passed", "seconds", "strict_outcome", "format", "finish",
                    "returned_model", "input_tokens", "output_tokens"}
        require(set(row) in (standard, standard | {"answer_sha256", "cases"}),
                "Unexpected public result fields")
        require(row["protocol"] == DIGEST and row["model"] == model, "Wrong model or protocol")
        require(all(row[k] == task[k] for k in ("track", "family")), "Task metadata mismatch")
        require(row["outcome"] in STATES and row["passed"] == (row["outcome"] == "pass"),
                "Inconsistent task outcome")
        require(row["format"] in FORMATS and row["strict_outcome"] in STATES, "Missing format audit")
        if row["format"] != "fenced":
            require(row["strict_outcome"] == row["outcome"], "Unexplained change in outcome")
        if row["finish"] in ("length", "max_tokens"):
            require(row["outcome"] == "truncated", "Truncation excluded")
        require(isinstance(row["returned_model"], str) and row["returned_model"].strip(), "Missing returned model")
        ids.add(row["returned_model"])
        require(isinstance(row["seconds"], (int, float)) and 0 <= row["seconds"] < 86400, "Invalid latency")
    require(len(ids) == 1 and (model != bench.OPUS or ids == {bench.OPUS}), "Unexpected response model")
    return dict(passed=sum(r["passed"] for r in rows.values()),
                strict=sum(r["strict_outcome"] == "pass" for r in rows.values()),
                fenced=sum(r["format"] == "fenced" for r in rows.values()),
                original=sum(rows[k]["passed"] for k in ORIGINAL),
                hard=sum(rows[k]["passed"] for k in TASKS.keys()-ORIGINAL),
                tracks={t: sum(r["passed"] for r in rows.values() if r["track"] == t)
                        for t in compare.TRACKS})


def entry(folder):
    run = json.loads((folder / "run.json").read_text())
    info = json.loads((folder / "credit.json").read_text())
    fields = {"version", "suite", "image", "max_tokens", "extraction", "digest", "author",
              "utc", "candidate", "reference", "task_count"}
    require(set(run) == (fields if run.get("reference") else
                         fields | {"workers", "inference_wall_seconds"}), "Unexpected run fields")
    author = bench.public_author(run["author"])
    require(folder.parent.name == author[1:].lower(), "Folder must match the credited account")
    require(re.fullmatch("[a-z0-9][a-z0-9-]{1,79}", folder.name), "Invalid run ID")
    require(run["version"] == "python-function-v2" and run["suite"] == "core-v2"
            and run["task_count"] == len(TASKS) and run["digest"] == DIGEST
            and run["max_tokens"] == 4096 and run["image"] == bench.IMAGE
            and run["extraction"] == "single-python-fence-v1", "Wrong suite or limits")
    require(run["reference"] in (None, bench.OPUS), "Unsupported comparison")
    require(isinstance(run["candidate"], str) and run["candidate"].strip(), "Missing model")
    time = datetime.fromisoformat(run["utc"])
    require(time.utcoffset() is not None and time.utcoffset().total_seconds() == 0, "Expected UTC")
    require(set(info) == {"name", "model", "hardware", "runtime", "commit", "ai_assistance"},
            "Use the credit.json template")
    require(all(isinstance(s, str) and s.strip() and len(s) <= 200 for s in info.values()), "Invalid credit")
    require(re.fullmatch("[0-9a-f]{40}", info["commit"]), "Use full git commit")
    result = summary(folder/"candidate.jsonl", run["candidate"])
    pair = run["reference"] is not None
    require((folder/"opus.jsonl").exists() == pair, "Reference arm mismatch")
    opus = summary(folder/"opus.jsonl", bench.OPUS)["passed"] if pair else None
    return dict(author=author, name=info["name"], hardware=info["hardware"], model=info["model"],
                utc=run["utc"], id=folder.name, opus=opus, **result)


def build(root):
    data = []
    seen = set()
    for folder in sorted(root.glob("*/*")):
        require(folder.is_dir() and not folder.is_symlink(), "Expected author/run directories")
        row = entry(folder)
        key = (row["author"].lower(), row["utc"])
        require(key not in seen, "Duplicate author and time")
        seen.add(key)
        data.append(row)
    return sorted(data, key=lambda r: r["utc"], reverse=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Build the ignored website index")
    args = parser.parse_args()
    data = build(ROOT / "reports")
    print("Validated", len(data), "core-v2 reports")
    if args.write:
        (ROOT/"docs/board.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf8")
