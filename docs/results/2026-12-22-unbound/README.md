# First Qwen4 Unbound baseline · 22 December 2026

**1 of 6 tasks passed (16.7%)** in the first strict run of [core-v1](../../../benchmarks/core-v1). This public single-turn test covers small Python functions. It does not establish general coding ability or the gap to Opus. No Opus calls, model training or engine changes were made.

[Run settings](run.json) · [First-run rows](candidate.jsonl) · [Separate diagnostic](diagnostic.json) · [Website](https://aryan0078.github.io/qwen4-coding-lab/#baseline)

| Task | Track | Strict first run | Cases in task | Output tokens | Request time |
|---|---|---|---:|---:|---:|
| Build impact | Repo logic | Runtime error | 5 | 865 | 13.076 s |
| Cyclic spacing | Algorithms | Pass | 6 | 2,239 | 23.603 s |
| Layered config | Repo logic | Runtime error | 5 | 659 | 10.237 s |
| Optimistic cart | Web state | Runtime error | 5 | 603 | 8.788 s |
| Range count | Algorithms | Runtime error | 5 | 443 | 5.866 s |
| Route match | Web state | Runtime error | 5 | 679 | 7.157 s |

Each task requires all its cases to pass. The grader compares complete output arrays. Case counts describe coverage, not individual pass counts. The score is the equal-weight mean of repo logic (0/2), web state (0/2) and algorithms (1/2). No requests were retried or discarded. All six ended with a normal stop. A runtime error means the isolated runner failed to produce a successful execution. It does not identify a particular Python exception.

## Conditions

- Qwen4-35B-A3B-Unbound v1.4 A-KF identified from the serving process and checkpoint folder. [Model references](../../../models.json). The weights were not independently byte-verified.
- QEngine v2.4.0 behind llama-swap, 262,144-token context, four available slots. Two NVIDIA GeForce RTX 3060 cards with 12 GiB each and 61 GiB usable host RAM.
- One request per task, up to four concurrently. Existing server defaults for sampling and reasoning. No seed override. Each request used the frozen prompt and 4,096-token output cap.
- First run at 11:15 UTC. 23.604 s for parallel inference, excluding Docker grading and preflight. Median request time 9.51 s. The endpoint reported 822 input tokens and 5,488 output tokens in total.
- Frozen [grader revision](https://github.com/aryan0078/qwen4-coding-lab/blob/1c51e7635a5b81a577e3b59a628dec8dd5299036/lab/bench.py) with [parallel orchestration](../../../lab/baseline.py). All six reference implementations passed and a known bad solution failed on the same host. Raw model output and private reasoning were not saved. SHA-256 hashes identify the individual answers.

## Follow-up format diagnostic

A second complete sample was taken at 11:15:53 UTC after the first run. All six new answers contained exactly one fenced code block. The strict grader rejected all six. Removing only the surrounding fence from those same responses resulted in four passes. Build impact and layered config ran but returned incorrect results. This follow-up does not replace the first score. All six response hashes differed from their first-run counterparts, so the first five failures cannot be confidently attributed to formatting.

The [diagnostic wrapper](../../../lab/diagnose.py) uses the same generation protocol and records a separate relaxed result per answer. No model settings changed. Treat this as a reason to measure output formatting separately from solution logic in future paired experiments.

## Reproduce

Follow the [Docker setup](../../BENCHMARK.md). Replace the loopback URL and alias with your local server. Run from the project root and use new output folders. These are separate six-request runs. An unseeded deployment may produce different results.

```bash
python3 -m lab.baseline --base-url http://127.0.0.1:8000/v1 --model qwen4 --workers 4 --out runs/first
python3 -m lab.diagnose --base-url http://127.0.0.1:8000/v1 --model qwen4 --out runs/format
```
