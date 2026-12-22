# Core-v2 · Unbound v1.4 A-KF

**Run author and hardware contributor** — [@aryan0078](https://github.com/aryan0078) · 22 December 2026 · 11:27 UTC

**14 of 18 tasks passed (77.8%).** One response per task, four parallel slots. All tasks must pass their complete case set. The suite contains 189 cases. Individual cases are not separately scored. This is a public development run without an Opus comparison or independent replication.

| Track | Passed |
|---|---:|
| Repository logic | 5/6 |
| Web state | 6/6 |
| Algorithms | 3/6 |
| Original six | 4/6 |
| Twelve new tasks | 10/12 |

## Format audit

17 answers used one fenced block. We evaluated both the extracted body and the full response in separate Docker containers. The same 18 responses gave 0 passes as raw Python. The one unfenced response was incorrect. No second model calls, manual repairs, retries, dropped attempts or truncations. The [old 1/6 result](../../../docs/results/2026-12-22-unbound/README.md) used different responses and a smaller suite. This is a change in grading and task coverage, not evidence of improved weights.

| Task | Set | Response | Code | Strict | Output tokens | Seconds |
|---|---|---|---|---|---:|---:|
| alternating-route | New | fenced | wrong | runtime_error | 1170 | 15.228 |
| assignment-count | New | fenced | pass | runtime_error | 4075 | 51.688 |
| build-impact | Original | fenced | pass | runtime_error | 902 | 11.716 |
| build-workers | New | fenced | pass | runtime_error | 835 | 10.161 |
| cache-pressure | New | fenced | pass | runtime_error | 728 | 9.565 |
| cursor-resume | New | fenced | pass | runtime_error | 785 | 10.12 |
| cyclic-spacing | Original | fenced | pass | runtime_error | 1181 | 15.35 |
| interval-replace | New | fenced | pass | runtime_error | 455 | 5.95 |
| layered-config | Original | raw | wrong | wrong | 2750 | 39.848 |
| merge-bases | New | fenced | pass | runtime_error | 471 | 6.281 |
| nested-savepoints | New | fenced | pass | runtime_error | 895 | 11.924 |
| optimistic-cart | Original | fenced | pass | runtime_error | 836 | 9.725 |
| range-count | Original | fenced | wrong | runtime_error | 732 | 11.089 |
| request-window | New | fenced | pass | runtime_error | 710 | 10.68 |
| route-match | Original | fenced | pass | runtime_error | 484 | 6.729 |
| shared-slot | New | fenced | pass | runtime_error | 3448 | 30.899 |
| version-lock | New | fenced | pass | runtime_error | 1206 | 14.292 |
| weighted-split | New | fenced | wrong | runtime_error | 3975 | 33.889 |

## Test bench

- [Runner commit](https://github.com/aryan0078/qwen4-coding-lab/commit/d0c0811366990b7abe3994cee12bbe37b19e476d) · [Settings and digest](run.json) · [Scored rows](candidate.jsonl) · [Public credits](credit.json).
- Qwen4-35B-A3B-Unbound v1.4 QEngine A-KF identified from the live process and checkpoint folder. The [model pins](../../../models.json) give upstream references. No independent full-weight hash verification.
- QEngine v2.4.0 via llama-swap. 2 × RTX 3060 12 GiB, 61 GiB usable RAM, 262,144-token context. Process and profile checksum unchanged before and after. Existing sampling and reasoning defaults, no seed override. 4,096-token cap for each reply.
- 92.307 seconds of parallel inference excluding preflight and grading. Median request time 11.40 seconds. API totals of 2,854 input and 25,638 output tokens. No paid calls.
- Preflight passed every reference and rejected the negative control. No hidden reasoning or generated source stored. This measures Python function generation, not a full browser or multi-file agent.
- AI assistance from OpenAI Codex for generation, reference checks, running and reporting. The original six tasks are credited to Qwen4 Coding Lab contributors. The additions are credited to @aryan0078 with AI assistance. No independent human review claimed.

After the [Docker setup](../../../docs/BENCHMARK.md), use your own endpoint, account and fresh directory.

```bash
python3 -m lab.baseline --base-url http://127.0.0.1:8000/v1 --model qwen4 --workers 4 --author YOUR-HANDLE --out runs/core-v2-01
```
