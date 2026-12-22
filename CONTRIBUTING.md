# Contributing to Qwen4 Coding Lab

Start with [open issues](https://github.com/aryan0078/qwen4-coding-lab/issues). Anyone can propose an experiment, review a design, contribute an original development task or run an agreed workload. You control your hardware and spending.

## Claim a small piece

Comment on the relevant issue before a large job. Include the experiment ID, proposed shard or task family, model revision, hardware class, approximate GPU-hour cap and what you can return. Check existing claims first. If plans change, release the shard in the same thread. Replications are welcome when labeled as such.

**Example claim**

> H1 / S versus R, independent seed 43. I can offer two 80 GB GPUs for eight hours each. I will start with the ten-step profile and publish aggregate throughput, memory, sanitized configs and failures. Waiting for a frozen data manifest before training.

A large GPU is useful for matched BF16 runs and long-context profiling. Multiple GPUs can split a frozen task list. Smaller machines can validate quantized deployment and write tests. Start with the smallest informative run. There is no shared remote job queue or requirement to host a public endpoint.

## Contribute an evaluation task

Use one original task per PR under `tasks/dev/<track>/<task-id>/`. Track names are `repo`, `web` and `algo`.

- Include a precise user-facing brief, starter files or a pinned licensed source, environment recipe, documented public checks and an independently verified reference solution.
- Provide separate development grading checks. Show a clean starter failing the intended behavior and a clean reference passing it. Include an edge case that a plausible shortcut misses.
- Document provenance, redistribution rights, family ID, resource limits, expected runtime and flakiness checks. Exclude network dependencies during grading.
- Everything in a public PR counts as development data. Never submit a sealed evaluation task, answer key, proprietary code or private reasoning. Keep final evaluation materials separate.

## Contribute code or results

1. Fork, branch and make a focused change. Use Python 3.10+ and run `python3 -m unittest discover -s tests -v`.
2. Explain what changed, how it was checked and what could invalidate the result. Include negative outcomes. For experiments, use the [run protocol](docs/RUNS.md).
3. Open a pull request. Submissions should be original or properly licensed. Identify third-party material and retain its notices. The project uses Apache 2.0.
4. Keep generated outputs in ignored `runs/` until reviewed. Share only sanitized, redistributable summaries. Large weight files belong outside Git. A future adapter release needs a model card, exact base, training provenance, limitations and reproducibility evidence.

## Execution boundaries

Run untrusted code only in disposable isolated environments with no host credentials, network, production mounts, Docker socket or access to the grader. Limit CPU, memory, disk, processes and runtime. Inspect third-party code before running it. Never post tokens, SSH details, private paths, personal data or raw private traces. Do not connect contributor machines as self-hosted runners for untrusted pull requests. The included CI runs unit tests on GitHub-hosted runners without model credentials.
