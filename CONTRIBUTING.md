# Contributing to Qwen4 Coding Lab

Start with [open issues](https://github.com/aryan0078/qwen4-coding-lab/issues). Anyone can propose an experiment, review a design, contribute an original development task or run an agreed workload. You control your hardware and spending.

## Protect the evaluation before you start

Read the [data separation and incident procedure](docs/DATA.md). Keep all private material out of Git, including forks and ignored folders. Work with public or synthetic data only. Install the reviewed hooks as described below before staging your first change. CI runs after the upload and cannot undo a leak.

Keep an upstream repository, its forks, template variants and related tasks in one partition. Never train on public development questions, failed submissions, solutions or their derivatives. The independent custodian alone releases checked training records. Only use that export for authorized training. Never ask for or send an example from the private evaluation pool. Report suspected overlap privately without posting a sample.

## Claim a small piece

Comment on the relevant issue before a large job. Include the experiment ID, proposed shard or task family, model revision, hardware class, approximate GPU-hour cap and what you can return. Check existing claims first. If plans change, release the shard in the same thread. Replications are welcome when labeled as such.

**Example claim**

> H1 / S versus R, independent seed 43. I can offer two 80 GB GPUs for eight hours each. I will start with the ten-step profile and publish aggregate throughput, memory, sanitized configs and failures. Waiting for a frozen data manifest before training.

A large GPU is useful for matched BF16 runs and long-context profiling. Multiple GPUs can split a frozen task list. Smaller machines can validate quantized deployment and write tests. Start with the smallest informative run. There is no shared remote job queue or requirement to host a public endpoint.

## Contribute an evaluation task

For a public project task, include a UTF-8 `brief.txt` and a reviewed `provenance.json` matching [the public schema](docs/DATA.md). Use one original task per PR under `tasks/dev/<track>/<task-id>/`. Track names are `repo`, `web` and `algo`.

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

## From a fork to a reviewed change

[Project goal](https://github.com/aryan0078/qwen4-coding-lab/issues/18) · [First milestone](https://github.com/aryan0078/qwen4-coding-lab/milestone/1) · [Task board](https://aryan0078.github.io/qwen4-coding-lab/#work) · [AI guide](docs/AI_GUIDE.md)

1. Fork the project on GitHub. Clone **your fork** and start a branch from current main. Replace YOUR-USER and the example issue number below.
2. Reproduce the issue, add a failing check and make the smallest change that passes it. Avoid unrelated refactors. Keep the 18 public function tasks separate from the planned 24 development tasks.
3. Run the commands below, inspect the diff and stage only your intended files. Push your branch to your fork and open a PR against this repository's main branch. Include the issue number, evidence and remaining limitations.

```bash
git clone https://github.com/YOUR-USER/qwen4-coding-lab.git
cd qwen4-coding-lab
# Review lab/public_guard.py and .githooks/ before installing in this clone
python3 -I -S lab/public_guard.py install
git switch -c issue-11-family-tests
python3 -m lab.partitions public
python3 -m lab.catalog
python3 -m unittest discover -s tests -v
python3 -m lab.bench check
git diff --check
# After staging only reviewed public files
python3 -I -S lab/public_guard.py staged
git status --short
```

### Choose the right path

- For Python function benchmarks, see [the benchmark standard](docs/BENCHMARK.md). For full repository, UI and algorithm projects, use the development layout above.
- For GPU runs, first post a plan using the [compute template](https://github.com/aryan0078/qwen4-coding-lab/issues/new?template=compute.md). State peak memory per device, precision, seed, shard and spending limit. Wait for a frozen manifest before a coordinated run.
- For Google Colab, follow [the Colab guide](docs/COLAB.md). Clear all outputs before committing the notebook and keep every GPU, fitting and download switch off by default.
- For the website, run `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs`. Test desktop and mobile, offline fallback, keyboard navigation and report loading. Run `python3 -m lab.catalog --write` first for the generated run history. The board reads open issues labeled “help wanted”. Use one hardware label per issue.
- For reviews, require the **Public data checks** job, verify the declared source lineage and inspect for derivatives. Reviewers must check independent evidence, failure handling, paired coverage and unchanged protocol settings. Flag possible licensing or data leakage issues before merging.

### Credit and review

Credit each contributor by their preferred public name or handle, with consent, and describe what they provided. Cite original publications, model revisions, datasets, software and applicable licenses. Update [CREDITS.md](CREDITS.md) when adding a resource. Explain any AI assistance and what you personally verified. Never imply endorsement or publish private identities. Do not merge a proposed experiment into the measured-results section without a reproducible run and independent review.

## Report the test bench

Use the [reporting standard](docs/REPORTING.md) for every PR, including AI-assisted changes. Name the public author and handle. Say what ran and what did not. For a model run, [record the harness commit, engine version, exact model file, quant and reasoning setting](docs/REPORTING.md#identify-the-run-exactly). One measured run goes in one contributor-owned folder. The Pages workflow builds the searchable index. No shared score file needs editing.
