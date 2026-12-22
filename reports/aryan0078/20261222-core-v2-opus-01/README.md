# Core-v2 · Unbound v1.4 A-KF against Opus 5.5

**Run author and hardware contributor** — [@aryan0078](https://github.com/aryan0078) · 22 December 2026 · 14:04 UTC

**Unbound passed 15 of 18 tasks (83.3%). Opus 5.5 passed 18 of 18 (100%).** The gap is 16.7 percentage points. Both models had one attempt at each task.

| Track | Unbound | Opus 5.5 |
|---|---:|---:|
| Repository logic | 4/6 | 6/6 |
| Web state | 6/6 | 6/6 |
| Algorithms | 5/6 | 6/6 |

## Limits

- **The real gap may be larger.** Opus solved every task, so this suite cannot show how much better it is.
- **Scores move between runs.** The same model scored 14/18 in an [earlier run](../20261222-core-v2/README.md). Three tasks changed from fail to pass and two from pass to fail. Do not read 15/18 as an improvement.
- **Opus ran through Claude Code, not the API.** Claude Code added its own text, about 700 tokens per task compared with the size of the same prompts on the local model. The two models count tokens differently, so that figure is approximate.
- **The suite is small.** The exploratory 95% interval for the difference runs from −33.3 to 0 points.
- This is a self-reported public development run without independent replication.

| Task | Unbound | Opus 5.5 | Unbound, earlier run | Unbound tokens | Opus tokens |
|---|---|---|---|---:|---:|
| alternating-route | pass | pass | wrong | 1106 | 624 |
| assignment-count | wrong | pass | pass | 2348 | 900 |
| build-impact | pass | pass | pass | 1048 | 591 |
| build-workers | wrong | pass | pass | 1133 | 791 |
| cache-pressure | pass | pass | pass | 829 | 496 |
| cursor-resume | pass | pass | pass | 1046 | 329 |
| cyclic-spacing | pass | pass | pass | 1564 | 947 |
| interval-replace | pass | pass | pass | 600 | 315 |
| layered-config | wrong | pass | wrong | 1160 | 736 |
| merge-bases | pass | pass | pass | 672 | 245 |
| nested-savepoints | pass | pass | pass | 519 | 401 |
| optimistic-cart | pass | pass | pass | 566 | 567 |
| range-count | pass | pass | wrong | 888 | 490 |
| request-window | pass | pass | pass | 686 | 570 |
| route-match | pass | pass | pass | 631 | 312 |
| shared-slot | pass | pass | pass | 2095 | 1098 |
| version-lock | pass | pass | pass | 854 | 841 |
| weighted-split | pass | pass | wrong | 2423 | 913 |

## Test bench

- **Lab commit:** [`2247b6f`](https://github.com/aryan0078/qwen4-coding-lab/commit/2247b6fefc72124cf6bbd52d17a929b2193862ae), clean clone. The paired script was a local file at the time. It is now [`lab/pair_claude_code.py`](../../../lab/pair_claude_code.py), tidied, with the same prompts, Claude Code options, limits and grading. [Settings](run.json) · [Unbound rows](candidate.jsonl) · [Opus rows](opus.jsonl) · [Comparison](report.json) · [Credits](credit.json)
- **Local model:** Qwen4-35B-A3B-Unbound v1.4, QEngine A-KF quant. The lab's reference copy is [`jfiekdjdk/Qwen4-35B-A3B-Unbound-v1.4-QEngine-AKF`](https://huggingface.co/jfiekdjdk/Qwen4-35B-A3B-Unbound-v1.4-QEngine-AKF/tree/9eae2a5b4eadf0dfc6f2eb7de31f2c6f9940424b) at revision `9eae2a5b4eadf0dfc6f2eb7de31f2c6f9940424b`. Unconfirmed: the loaded weights were not hash-checked against it. The checkpoint was read from the live process earlier the same day, and the server had not restarted since.
- **Engine:** QEngine v2.4.0 via llama-swap, as identified for the earlier run and not checked again. Requests also went through a small local proxy.
- **Hardware:** 2 × RTX 3060 12 GiB
- **Opus:** `claude-opus-5-5` through Claude Code 2.1.354 on a Claude subscription login. Medium effort, which is the API default. An empty system prompt, no tools, settings or project files, and a fresh session in an empty folder for each task. Every reply reported `claude-opus-5-5`.
- **Reasoning setting for the local model:** server default, no override
- **Limits:** 4,096 output tokens per reply for both. No reply was cut off. Four requests at a time for each model, with both models running at once.
- **Tokens:** Unbound 2,854 in and 20,168 out. Opus 15,148 in and 11,166 out, including the text Claude Code added.
- **Attempts:** one complete run. An earlier start stopped before either model saw a task, because Docker briefly could not find the grading image. Short unrelated test prompts were sent to Opus before the run. No retries or dropped answers by the script. Claude Code may retry failed connections itself.
- **AI assistance:** Claude Code, running Opus 5.6, wrote the script, operated the run and wrote this report. No independent human review claimed.

The equivalent command with the published script:

```bash
python3 -m lab.pair_claude_code --base-url http://127.0.0.1:11434/v1 --model qwen4 --author aryan0078 --out runs/pair-01
```
