# Run 20261223-core-v2-trial-01 — adamjen

Candidate-only core-v2 run on a local single-GPU box. One attempt per task, stock protocol.

## Result

**11/18 passed (61.1%)** — repo logic 3/6 · web state 6/6 · algorithms 2/6.
Formats: 16 fenced, 2 raw. Failed tasks: assignment-count, cyclic-spacing, layered-config, merge-bases, range-count, version-lock, weighted-split.

## Reproduce

```bash
git clone https://github.com/aryan0078/qwen4-coding-lab.git
cd qwen4-coding-lab
python3 -m unittest discover -s tests -v          # 28 tests, OK on Python 3.12.9
python3 -m lab.bench check                        # 18 tasks, digest 1aec42e44464c643256d7ecc567c100fe31f5a655144fffaafb5afb0fd30cef9
python3 -m lab.baseline \
  --base-url <local OpenAI-compatible endpoint>/v1 \
  --model Swift-Qwen4-35B-A3B-Q4_K_M \
  --workers 2 --out runs/adam-trial-02
```

Requires Docker (`python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14`, pulled fresh for the preflight).

## Settings

- Suite core-v2, 4,096 max tokens per call, single-python-fence-v1 extraction, workers 2 (engine batch slots), temperature default.
- Model: [ukisai/Swift-Qwen4-35B-A3B](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) (UD-Q4_K_M GGUF, swift trunk40 build) on Strata q4-lite 0.1.77 via llama-swap, 1x RTX 3090.
- Engine thinking: chat-template default (no reasoning_effort override in this run).
- Inference wall: 147.4 s.

## Deviations and experimental variant

- None for this run: frozen protocol, default thinking.
- Experimental (NOT on the comparison board): same endpoint at `reasoning_effort=xhigh` scored **13/18 (72.2%)**, 3m22s, via a one-line payload override (`thinking: true` + `reasoning_effort` added to the request; default runs unchanged). Evidence kept locally; submitted here for disclosure only.

## Retry history

- First baseline attempt failed preflight (Docker image not present locally); image pulled, rerun succeeded.
- First output directory was consumed by the failed preflight; official run uses `runs/adam-trial-02`.

## Limitations

- Single attempt per task; no paired Opus comparison; hardware and model variant differ from the lab reference machine (2x RTX 3060, QEngine, Unbound v1.4 A-KF), so this is not a matched replication. Our candidate is the Swift derivative [ukisai/Swift-Qwen4-35B-A3B](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B), not stock Qwen4 or Unbound.
- Exact model comparison: **ours** = ukisai/Swift-Qwen4-35B-A3B, UD-Q4_K_M GGUF (swift trunk40 build), Strata q4-lite 0.1.77, 1x RTX 3090. **Lab reference (14/18)** = jfiekdjdk/Qwen4-35B-A3B-Unbound-v1.4-QEngine-AKF, GPTQ 8-bit, QEngine v2.4.0, 2x RTX 3060 (per that checkpoint's HF tags: gptq, 8-bit, qengine). Quant, runtime and weight variant all differ; base architecture (Qwen4-35B-A3B MoE) and suite/token budget are identical.
- Workers 2 vs the reference's 4 (engine slot limit).

## Credits

Suite, tasks and grader: @aryan0078 and task authors (see CREDITS.md). Report prepared with AI assistance as disclosed in credit.json.