# HumanEval+ · Unbound v1.4 A-KF

**Run author and hardware contributor** — [@aryan0078](https://github.com/aryan0078) · 22 December 2026 · 13:35 UTC

**149 of 164 tasks passed (90.9%).** One response per task, four parallel requests. This is a public development run with no Opus comparison and no independent replication.

These problems have been public since 2021, so the model may have trained on them. Do not compare this score with core-v2, or directly with the EvalPlus leaderboard: the prompt and sandbox differ, and we [corrected one task](../../../docs/BENCHMARK.md#run-the-open-humaneval-tests).

## Tasks that failed

11 answers were wrong and 4 raised an error. No reply was truncated. Generated answers are not stored, so the cause of each failure is not known. `HumanEval/32` is the task whose published check we corrected.

| Task | Outcome | Response | Output tokens | Seconds |
|---|---|---|---:|---:|
| HumanEval/1 | wrong | raw | 303 | 5.733 |
| HumanEval/32 | runtime_error | raw | 824 | 13.693 |
| HumanEval/48 | wrong | fenced | 327 | 4.426 |
| HumanEval/76 | wrong | fenced | 602 | 8.395 |
| HumanEval/91 | wrong | fenced | 385 | 5.01 |
| HumanEval/93 | wrong | fenced | 552 | 7.43 |
| HumanEval/99 | runtime_error | fenced | 589 | 8.124 |
| HumanEval/108 | wrong | fenced | 576 | 7.7 |
| HumanEval/114 | wrong | fenced | 417 | 8.466 |
| HumanEval/132 | wrong | fenced | 666 | 11.266 |
| HumanEval/141 | wrong | fenced | 480 | 8.026 |
| HumanEval/145 | wrong | fenced | 1309 | 20.084 |
| HumanEval/151 | wrong | fenced | 517 | 7.364 |
| HumanEval/160 | runtime_error | fenced | 1075 | 9.684 |
| HumanEval/163 | runtime_error | fenced | 503 | 4.831 |

## Test bench

- **Lab commit:** [`6a7eb69`](https://github.com/aryan0078/qwen4-coding-lab/commit/6a7eb69096d93794a8bd899499c8b20686af7e1d), clean clone, recorded by the runner. [Settings and digest](run.json) · [Scored rows](candidate.jsonl) · [Credits](credit.json)
- **Model:** Qwen4-35B-A3B-Unbound v1.4, QEngine A-KF quant. The lab's reference copy is [`jfiekdjdk/Qwen4-35B-A3B-Unbound-v1.4-QEngine-AKF`](https://huggingface.co/jfiekdjdk/Qwen4-35B-A3B-Unbound-v1.4-QEngine-AKF/tree/9eae2a5b4eadf0dfc6f2eb7de31f2c6f9940424b) at revision `9eae2a5b4eadf0dfc6f2eb7de31f2c6f9940424b`. Unconfirmed: the loaded weights were not hash-checked against that revision.
- **How the model was identified:** the checkpoint was read from the live process earlier the same day. The server had not restarted between then and the end of this run. It is the same process that served the [core-v2 run](../20261222-core-v2/README.md). Its status page still shows an older label, `qwen4-heretic`.
- **Engine:** QEngine v2.4.0 via llama-swap, as identified for the core-v2 run and not checked again. Requests also went through a small local proxy that forwards them to llama-swap. 262,144-token context, four slots.
- **Hardware:** 2 × RTX 3060 12 GiB
- **Reasoning setting:** server default, no override. Default sampling, no seed. 4,096-token cap for each reply.
- **Time and tokens:** 213.615 seconds of parallel inference, excluding grading. Median request time 4.25 seconds. 34,111 input and 60,803 output tokens. No paid calls.
- **Attempts:** one complete run. An earlier start stopped before contacting the model because Docker was not running. A one-line test message was sent to the model before the run. No retries or dropped answers.
- **AI assistance:** Claude Code wrote the suite, operated the run and wrote this report. No independent human review claimed.

The exact command, run from the lab folder:

```bash
python3 -u -m lab.open_tests run --base-url http://127.0.0.1:11434/v1 --model qwen4 --workers 4 --author aryan0078 --out runs/open-01
```

To run it yourself, follow the [setup guide](../../../docs/BENCHMARK.md#run-the-open-humaneval-tests) and use your own endpoint, account and output folder.
