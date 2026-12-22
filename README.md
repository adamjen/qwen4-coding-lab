# Qwen4 Coding Lab

**Can Qwen4 learn to recover from bad edits, and does its built-in n-gram memory help?**

An independent, open-source research project for Qwen4-35B-A3B-Unbound v1.4. We study multi-file repository changes, frontend and full-stack applications, and algorithms. We want more correct solutions on unfamiliar tasks at the same inference budget.

[Research plan](docs/PLAN.md) · [Contribute GPU time or tasks](CONTRIBUTING.md) · [Open experiments](https://github.com/aryan0078/qwen4-coding-lab/issues) · [Run protocol](docs/RUNS.md)

**Status — collecting baselines.** The tools below are ready. The evaluation suite, training runs and adapted weights are proposed work. No measured improvement or Opus parity claim yet. The example results are synthetic.

## Model links

| Hugging Face checkpoint | Role |
|---|---|
| [nokeepai / Unbound v1.4](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound/tree/51d1db697eb4613ba5aa478d485f0df0feb06190) | Training reference. Pin this revision so future releases do not silently change the baseline. |
| [Qwen / Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/c93e56b88723044caa5fb44d752795e41f7a0cc8) | Stock control at equivalent precision and budget |
| [jfiekdjdk / Unbound v1.4 QEngine A-KF](https://huggingface.co/jfiekdjdk/Qwen4-35B-A3B-Unbound-v1.4-QEngine-AKF/tree/9eae2a5b4eadf0dfc6f2eb7de31f2c6f9940424b) | Third-party quantized deployment control, specific to QEngine |

[Machine-readable pins](models.json) · [Upstream model card](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound/blob/v1.4/README.md) · [QEngine conversion guide](https://github.com/bpx03/QEngine/blob/v2.4.0/docs/convert.md)

## Start in two minutes

Use Python 3.10+ from the repository root. The lab tools use the standard library.

```bash
git clone https://github.com/aryan0078/qwen4-coding-lab.git
cd qwen4-coding-lab
python3 -m unittest discover -s tests -v
python3 -m lab compare examples/base.jsonl examples/candidate.jsonl
```

**No GPU needed.** Inspect both Hugging Face configs and tensor indexes. Only metadata is fetched.

```bash
python3 -m lab plan unbound --rank 8
python3 -m lab plan stock --rank 8
```

The expected projection adapter has 114,688 trainable parameters. The command infers sizes from configuration and checks weight names. Full tensor shape and gradient validation is a separate GPU experiment.

**Already serving a model?** Substitute your local OpenAI-compatible endpoint and served model ID.

```bash
python3 -m lab smoke --base-url http://127.0.0.1:8000/v1 --model qwen4
```

This sends six short public code-reading prompts, with up to 1,024 generated tokens each. It prints per-prompt timing and exact JSON checks. It never runs returned code. Treat failures as a signal to check formatting, reasoning budgets and the endpoint. These public probes do not measure coding ability.

## Where we need help

| Available resources | Best first contribution |
|---|---|
| Laptop or CPU | Build an original task with a failing starter, passing reference solution and independent checks. Review leakage and grading. |
| Consumer GPU or existing endpoint | Check the serving stack. Contribute matched baseline runs once the pilot pack is frozen. |
| Large-memory GPU or multi-GPU host | Validate BF16 against quantized inference, profile a ten-step training run, or produce independently verified recovery examples. |
| Cluster | Replicate seeds and matched controls, run paired task shards, or train the memory reader against a capacity-matched control. |

[Pick a work item](https://github.com/aryan0078/qwen4-coding-lab/issues). Comment with the experiment, hardware class, time budget and proposed shard. Keep control of your own machines. We do not need access credentials or an internet-facing model server.

## How we judge progress

Compare one submitted solution per task using fixed tools, context, token and time limits. Score each track separately and average the three rates equally. Publish regressions, timeouts, cost and uncertainty. Compare extra sampling and inference tricks separately. A future matched comparison with Claude Opus 5.5 is a research goal. Our scores cannot be substituted for [Artificial Analysis' private FrontierCode-AA evaluation](https://artificialanalysis.ai/evaluations/frontiercode-2-0).

## License and attribution

Original code and documentation are licensed under [Apache 2.0](LICENSE). No weights or third-party training sets are included. Follow the upstream model and data licenses and preserve required attribution and notices when distributing derivatives. This community project is independent of Qwen, nokeep, QEngine, Anthropic and Artificial Analysis.
