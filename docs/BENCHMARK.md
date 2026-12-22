# Compare your model with Claude Opus 5.5

[Project website](https://aryan0078.github.io/qwen4-coding-lab/#benchmark) · [Suite files](../benchmarks/core-v1) · [Model revisions](../models.json) · [Protocol for larger studies](RUNS.md)

`core-v1` is a public, single-turn Python function benchmark. Six original tasks contain 31 cases. A model must solve all cases of a task in one submission. The tracks cover dependency and configuration logic, web application state and routing, and algorithms. There are no repository tools or browser sessions in this suite. The [24-task study](PLAN.md) is separate. A public development score has a ceiling, can be contaminated and cannot demonstrate broad parity.

## Preview and verify

Use Python 3.10+ and Docker with Linux containers on an isolated, disposable worker. Review task sources before running them. Run from the repository root. The first command validates the suite and prints the call count and protocol digest without contacting any model.

```bash
python3 -m lab.bench check --with-opus
docker pull "$(python3 -c 'from lab.bench import IMAGE; print(IMAGE)')"
python3 -m lab.bench verify
```

The worker runs one fresh container for each submission. The pinned Python image has no network, a read-only filesystem, an unprivileged user, no host mounts, dropped capabilities, resource limits and a wall timeout. Only code and case inputs are sent to it. Expected answers stay outside. [Docker isolation](https://docs.docker.com/engine/security/) has limits. Use a disposable VM without sensitive data for untrusted workloads. Avoid privileged daemons on shared production machines.

## Run locally or choose a paid comparison

Start a trusted OpenAI-compatible chat endpoint. Substitute its actual base URL and model ID. Set a scoped `LAB_API_KEY` only if your endpoint requires one. Use HTTPS or loopback with credentials. The candidate endpoint can itself be billable. A preflight checks every reference and a known wrong solution before sending any model calls.

```bash
python3 -m lab.bench run --base-url http://127.0.0.1:8000/v1 --model qwen4 --out runs/local-01
```

For the **paid** comparison, set `ANTHROPIC_API_KEY` privately in your environment or secret manager. Do not include a key in an issue, CLI argument or committed file. The following sends six calls to each endpoint. At the default cap, each arm can generate at most 24,576 output tokens plus input costs. Review [current Anthropic pricing and access](https://platform.claude.com/docs/en/models/opus-5-5/overview) before running.

```bash
python3 -m lab.bench run --base-url http://127.0.0.1:8000/v1 --model qwen4 --with-opus --out runs/pair-01
python3 -m lab compare runs/pair-01/opus.jsonl runs/pair-01/candidate.jsonl
```

The runner uses Anthropic Messages with model ID `claude-opus-5-5` and provider-default effort. It checks the returned ID and never silently substitutes another model. The candidate endpoint must return a consistent model ID. Confirm any alias manually. The common limit is 4,096 generated tokens per request including reasoning as enforced by the provider. Changing `--max-tokens` changes the digest. Tokenizers, default effort and compute may differ. There is no claim of equal inference FLOPs or of matching Artificial Analysis settings.

Both arms see the exact same task brief, with no cases or reference code in the request. Order alternates by task. Only Python source defining `solve(data)` is accepted. Fenced code and extra stdout may fail. Truncation, invalid submissions and execution timeouts count as failures. Transport errors abort the comparison. Do not selectively retry failed tasks. Document aborted attempts and start a complete new run in a fresh directory. No generated source or hidden reasoning is persisted by the runner.

## Read and publish results

- `run.json` records the UTC run time, model labels, image, cap, task count and protocol digest. The digest covers suite content, prompt prefix, wrapper, version and limits. Also record the git commit, runtime, exact checkpoint and any engine-side settings.
- `candidate.jsonl` and, when paired, `opus.jsonl` have one outcome per task with duration, model ID and token usage when provided. Inspect them for identifiers before sharing.
- `report.json` is written only for a completed pair. Open it in [the local report viewer](https://aryan0078.github.io/qwen4-coding-lab/#benchmark). Positive delta means the candidate scored higher. A single additional pass changes the six-task average by 16.67 points. Treat the interval as exploratory.
- For the public board, submit an [experiment report](https://github.com/aryan0078/qwen4-coding-lab/issues/new?template=benchmark.yml) with sanitized rows, report, commit, model revision, precision, effort, accelerator and RAM summary, and all deviations. Include attribution and the independent reviewer's reproduction or audit. Do not upload credentials, endpoint addresses, private logs or proprietary outputs.
- Reviewers check six unique task IDs against the frozen suite, exact digest at default cap, a complete matched pair, returned IDs and recomputed scores. Only after review add a record to [community.json](community.json) with fields `name`, `hardware`, `candidate`, `opus`, `issue` and `digest`. Use percentage values from the recomputed report and the evidence issue number. The site sorts by absolute gap. Rounding and ties do not establish a winner. Different suites and caps stay separate.

## Add a benchmark

1. Propose what ability the suite isolates and why existing tasks miss it. Check for overlap. Use a new version directory such as `benchmarks/my-suite-v1/`. Keep published versions immutable. For one proposed task, submit it to a draft suite issue until enough tasks exist to balance all tracks.
2. Follow [a working example](../benchmarks/core-v1/route-match.json). Submit one JSON file per task. Its name without extension must equal its ID. Use lowercase ASCII IDs and family IDs starting with a letter, 2–64 characters, with digits and hyphens allowed. Each family appears once. Supply equally many tasks for `repo`, `web` and `algo`, at least two each.
3. Require exactly `id`, `family`, `track`, `author`, `license`, `origin`, `prompt`, `reference`, `cases`. Use original Apache-2.0 contributions with verifiable provenance. Disclose AI help. No scraped benchmarks, answer leakage, secrets, external services, runtime dependencies or model-specific hints.
4. Write a deterministic, self-contained brief of up to 4,000 characters defining input, output, bounds, ties and edge behavior. Use a standard-library Python reference up to 16,000 characters. Every case has only `input` and `expected`. Supply 5–100 distinct inputs with at least two distinct outputs. The canonical cases JSON must fit 32,000 characters. Exact JSON comparison ignores object key order and distinguishes booleans, integers and decimal forms. Avoid floating tolerances.
5. Show a plausible wrong solution caught by a case, a manually checked boundary and an independent reference review. Automated validation checks structure. Human review checks correctness, licensing, novelty, difficulty and shortcuts. Keep AI-generated task variants in their original family.

```bash
python3 -m lab.bench check --suite benchmarks/my-suite-v1
python3 -m lab.bench verify --suite benchmarks/my-suite-v1
python3 -m unittest discover -s tests -v
```

Name the directory with lowercase letters, digits and hyphens ending in `-v1`, `-v2` or the next positive integer version. CI validates the structure of every suite on PRs and verifies references in Docker on pushes to main. Use the same `--suite` with `run`. Cross-suite comparisons are invalid. Open a PR with the digest, validation outputs and credit details. Keep sealed research tasks off GitHub.
