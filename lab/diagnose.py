"""Separate run. Score original replies and, only for one exact Markdown block,
its body. Never change the first run, retry a task or execute source on the host.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from . import baseline, bench

BLOCK = re.compile(r"```(?:python|py)?[ \t]*\r?\n(.*?)\r?\n```", re.I | re.S)


def unwrap(code):
    if not isinstance(code, str):
        return None
    match = BLOCK.fullmatch(code.strip())
    if match and "```" not in match[1]:
        return match[1]
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.workers, args.max_tokens = 4, 4096
    url = urlsplit(args.base_url)
    if (url.scheme not in ("http", "https") or url.hostname not in ("localhost", "127.0.0.1", "::1")
            or url.username is not None or url.query or url.fragment):
        parser.error("This diagnostic requires a local loopback endpoint")
    tasks = bench.public_tasks(bench.SUITE)
    args.out.mkdir(parents=True, exist_ok=False)
    bench.preflight(tasks)
    utc, wall, answers = baseline.measure(tasks, args)
    summary = dict(utc=utc, workers=args.workers, model=args.model,
                   inference_wall_seconds=wall, **bench.make_protocol(tasks, bench.SUITE.name))
    rows = []
    for task, (code, stats) in zip(tasks, answers):
        truncated = stats["finish"] in ("length", "max_tokens")
        strict = "truncated" if truncated else bench.grade(task, code)
        body = unwrap(code)
        stripped = strict if body is None or truncated else bench.grade(task, body)
        digest = hashlib.sha256(code.encode()).hexdigest() if isinstance(code, str) else None
        row = dict(task=task["id"], strict=strict, single_fence=body is not None,
                   after_unwrap=stripped, answer_sha256=digest, **stats)
        rows.append(row)
        print(task["id"], strict, body is not None, stripped, flush=True)
    (args.out / "diagnostic.json").write_text(json.dumps({**summary, "rows": rows}, indent=2)+"\n")


if __name__ == "__main__":
    main()
