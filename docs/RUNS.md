# Comparable runs

For the live 18-task Python function suite, see [the automated benchmark](BENCHMARK.md). This document covers the separate 24-task development study, which is being designed. The repository currently provides endpoint checks, a metadata planner and a paired scoring tool. It does not yet execute or grade arbitrary patches. The task harness must produce the decisions below.

## Data boundaries

Follow the [data separation protocol](DATA.md) before collecting data. Public commands accept versioned development suites under `benchmarks/` only. Keep repair examples and all related families out of evaluation. Only the independent offline custodian can freeze and check the pools. Keep private manifests, commands with private paths, task-level details and hashes offline. Public reporting instructions apply only to development runs.

## Freeze a run before collecting outputs

Copy [the run template](../examples/run-template.json) into an ignored directory. Replace every placeholder. Agree on a protocol ID tied to a frozen manifest of task IDs, families, environment digests, tool definitions, agent commit, prompt, grader and common limits. Record model-specific differences explicitly. Never include API keys, hostnames or private paths.

For distributed work, sort task IDs lexicographically within each track, number them from zero, and assign index modulo shard count. Agree on the shard count once. For example, shard 1 of 4 receives indices 1, 5, 9 and so on in each track. Assign both arms of a pair to the same worker where possible and randomize their order. If a worker times out, log the failure. A documented infrastructure outage can invalidate both sides before unblinding. Never drop only one side.

## Score

Submit one JSON object per line per model and training seed. Each task gets one attempt. A task is solved when it meets all frozen acceptance criteria. Count timeouts and empty submissions as false. Keep resource measurements and failure categories for analysis.

```json
{"model":"synthetic-base","protocol":"synthetic-only-v1","task":"web1","family":"web1","track":"web","passed":true}
```

Use globally unique family IDs. Related variants must stay together. Each family belongs to a single track under the current stratified analysis. A cross-track dependency requires a different sampling design.

```bash
python3 -m lab compare examples/base.jsonl examples/candidate.jsonl --draws 10000 --seed 42
```

The files in examples are **synthetic**. For real runs, check coverage of each file against the frozen manifest before comparing. The comparator checks corresponding IDs, tracks, family IDs, a shared protocol label, one model label per file, literal boolean outcomes and duplicate tasks. It cannot detect identical omissions in both files or verify what a worker actually ran.

For each track compute the fraction of solved tasks. Average these three fractions equally. Wins and losses count individual changed outcomes. Resample whole families with replacement independently within each track, preserving paired outcomes and the original number of families. Recompute the difference for each resample. The interval uses the 2.5th and 97.5th empirical percentiles. A single family in any track disables the interval. Few-family intervals are exploratory. Do not pool repeated training seeds as independent tasks.

## Endpoint check

`python3 -m lab smoke` appends `/chat/completions` to the supplied API base. Use only your own trusted endpoint. If required, supply a scoped key through the environment variable `LAB_API_KEY` and use HTTPS or loopback. The tool refuses redirects and does not print responses or keys. Exit code 0 means six exact JSON matches. Code 1 means a transport, response or content failure. Code 2 indicates an invalid command or setup. The public probes are intentionally tiny and excluded from experiments.

## Result report

For public development runs use the GitHub experiment issue template. Include the exact frozen run manifest, comparison command, paired coverage, per-track rates, wins/losses/ties, uncertainty, median latency, generated tokens, GPU-hours, cost, failure counts and deviations. Include the deployment check when applicable. Label synthetic, exploratory, replicated and confirmatory results clearly. Preserve null results. An independent reviewer should be able to reproduce a public development run without contacting you for undisclosed parameters.
