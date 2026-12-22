# Reporting a test bench

Every contributor, including one working with AI, should leave enough evidence for another person to repeat the work. Use a public handle if you prefer. The project credits the operator, task authors, reviewers and AI tools separately. Never obtain a display name from a local path, API credential or private chat.

## Public reports only

[Data boundaries](DATA.md) take precedence over every evidence request below. Never submit a private result folder, split manifest, hash, private path, task ID or per-task outcome. The board accepts public core-v2 runs only. Record the public file guard, development validation and independent audit status separately. Only the custodian can authorize a non-identifying aggregate statement outside this board.

## A report for every change

Copy this into the PR or handoff. When you only ran unit tests, write **Model benchmark not run** and say why. No GPU or paid call is required for documentation, review or unit tests.

```text
Test bench
Author and GitHub handle
Task authors, reviewers and compute credits (with permission)
AI assistance and independent checks
Git commit and commands
Public file and data checks, independent audit status or unavailable
Unit tests, reference verification and failures
Live benchmark or reason skipped
Suite, digest, model revision, precision, runtime and hardware
Workers, generation limit, reasoning setting, other defaults or overrides, elapsed time
All tasks, per-track passes, strict audit, errors, truncations and aborted runs
Evidence folder, limitations and reproducibility notes
```

## Submit a measured run

1. Review [benchmark setup](BENCHMARK.md). Use a fresh output folder and run the complete frozen core-v2 suite. Use the public account you want credited. Replace the example alias and port. The local command makes 18 requests to your chosen endpoint. Only select four workers if the endpoint can handle them.

```bash
python3 -m lab.bench check
python3 -m lab.baseline --base-url http://127.0.0.1:8000/v1 --model qwen4 --workers 4 --author YOUR-HANDLE --out runs/trial-01
```

2. Keep raw files in ignored `runs/`. Inspect the output for private identifiers. Create `reports/your-handle/20261222-trial-01/` on your branch using your lowercase GitHub handle and a unique lowercase run ID. Copy the complete sanitized `run.json` and `candidate.jsonl` there. For a paid paired comparison also include `opus.jsonl` and `report.json`. Never include secrets, logs, endpoint URLs, private paths, weights, full responses or reasoning.
3. Add `credit.json` using the [template](../examples/credit-template.json). Use the exact 40-character harness commit, hardware, model revision, runtime and short AI disclosure. Use a preferred public display name or handle. Add a short README with the reproducible commands, reasoning setting, independent checks, all deviations, retry history and credit to task creators and reviewers.
4. Run `python3 -m lab.catalog` and `python3 -m unittest discover -s tests -v`. For a local preview run `python3 -m lab.catalog --write` before serving docs. The website index is generated during deployment. Do not commit it or update anyone else's folder.
5. Submit one PR per run. Link the issue and complete the test bench section. A reviewer checks authorship, permissions, task coverage, declared settings, evidence and any claimed replication. Public reports are self-reported unless explicitly replicated. A green test verifies structure, not honesty.

## Same protocol, separate authors

Every run gets its own folder so hundreds of contributors can submit without editing a shared file. Search the website by name, handle, hardware, model or run ID. Each row links to the full evidence. It is a history of experiments, not a ranking of people. Missing Opus results stay blank. The default board uses only core-v2 at the standard 4,096-token cap. Report other experimental protocols or different caps in their own issues.

**Extra thinking is allowed.** You can submit a core-v2 run with a non-default reasoning setting, such as `xhigh`. State the exact setting and how you applied it in the report README and the PR. Write "default" if you did not change it. Submit runs with different settings as separate reports, each in its own folder. The suite, prompts, grader and 4,096-token cap stay the same.

The board, `run.json` and protocol digest do not record the reasoning setting, so check each README before comparing runs. Do not present runs with different settings as a matched comparison.

The index recalculates results from individual outcomes. An incomplete or inconsistent run must be explained in the issue and kept out of the comparison board. Do not publish a partial result as a complete run. To correct credit, update only the associated report with the contributor's consent and explain the change in a PR.
