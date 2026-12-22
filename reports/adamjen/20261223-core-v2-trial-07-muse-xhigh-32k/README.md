# Run 20261223-core-v2-trial-07-muse-xhigh-32k — adamjen

Candidate-only core-v2 run on a local single-GPU box. One attempt per task. Experimental protocol: extra thinking (`reasoning_effort=xhigh`) at a 32,768-token output cap. Not a frozen-protocol board run.

## Result

**18/18 passed (100%)** — repo logic 6/6 · web state 6/6 · algorithms 6/6.
Formats: 18 raw. No truncations (all finishes `stop`). Average 4,997 output tokens, max 19,559. version-lock passed in 120.8 s at 11,440 output tokens.

## Reproduce

```bash
git clone https://github.com/aryan0078/qwen4-coding-lab.git
cd qwen4-coding-lab
python3 -m unittest discover -s tests -v          # 67 tests, OK on Python 3.12.9
python3 -m lab.bench check --max-tokens 32768     # 18 tasks, digest 39660e81bffeeb16f033dc9064d77c4aae350d088ac079f339558100f806267a
LAB_REASONING_EFFORT=xhigh LAB_MAX_TOKENS=32768 python3 -m lab.baseline \
  --base-url <local OpenAI-compatible endpoint>/v1 \
  --model Muse-Glimmer-1.5-30B-Parallel \
  --workers 2 --author adamjen --out runs/adam-trial-07-muse-xhigh-32k
```

This run was executed as two parallel 9-task shards (one subagent per shard, workers 1 each, merged in suite order) instead of a single `--workers 2` call; the requests, cap, thinking setting and grading were identical. Requires Docker (`python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14`, pulled fresh for the preflight).

## Settings

- Suite core-v2, **32,768 max tokens per call** (raised from the frozen 4,096), single-python-fence-v1 extraction, workers 2 (two engine slots), temperature default.
- Model: Muse-Glimmer-1.5-30B-Parallel (Strata, local; exact GGUF revision unconfirmed) on 1x RTX 3090.
- Engine thinking: `reasoning_effort=xhigh` via the disclosed `LAB_REASONING_EFFORT` override in `lab/bench.py` (adds `thinking: true` + `reasoning_effort` to the request; default runs unchanged).
- Cap override: `LAB_MAX_TOKENS` env override in `lab/baseline.py` (default 4096 unchanged). Because `max_tokens` is part of the protocol digest, this run's digest (`39660e81…`) differs from the frozen run's (`1aec42e4…`).
- Per-request HTTP timeout raised locally from 300 s to 7,200 s so long xhigh thinking could finish; no task hit it.
- Harness commit: `8339f0adf3073bdab7e82af6ad82af9a7b700ed8`.
- Shard walls: 8m 50s and 8m 24s (parallel).

## Deviations and retry history

- Deviations: 32,768 output cap and `xhigh` reasoning (above). Suite, tasks, extraction, hardware and grading unchanged.
- No retries: single attempt per task, first pass. This supersedes the earlier cap ladder on this model: 11/18 @4k, 15/18 @8k, 2/3 rescues @16k retry, 18/18 @32k full run.

## Limitations

- Single attempt per task; no paired Opus comparison. Muse is a different model family from the lab's Qwen4 reference (Unbound v1.4 A-KF, QEngine, 2x RTX 3060), so this is not a matched replication of the reference run.
- All 18 answers were raw (unfenced) Python; the grader's single-python-fence extraction handled them.

## Credits

Suite, tasks and grader: @aryan0078 and task authors (see CREDITS.md). Report prepared with AI assistance as disclosed in credit.json.
