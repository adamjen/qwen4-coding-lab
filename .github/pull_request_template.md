## What changed and why?

## Data separation
- [ ] Used only public development material or synthetic fixtures and reviewed source families
- [ ] Checked staged files and outgoing history with the local hooks in docs/DATA.md
- [ ] Ran `python3 -m lab.partitions public` and `python3 -m lab.catalog`
- [ ] Included no private samples, manifests, hashes, identifiers, logs, paths or per-task results
- Independent offline audit status, if authorized, or unavailable

## Evidence
- [ ] Ran the relevant checks and included commands and outcomes
- [ ] Documented sources, licenses, limitations and any protocol deviations
- [ ] Excluded secrets, private data, hidden evaluation content and weights

For task PRs, show the starter failing and the reference passing. For experiments, link the preregistered issue and include negative results.

## Issue, credits and review
- Related issue and scope
- Authors, reviewers and compute contributors who agreed to public credit
- AI assistance and independent checks
- For suites, include the new digest and a counterexample to a plausible wrong solution
- For results, include the exact settings, complete coverage, cost, failures and evidence issue

## Test bench
- Public author name and @handle, AI role, separate task and reviewer credits
- Git commit, commands, test outcomes, failures and skipped checks
- Live benchmark or reason skipped
- For public development runs, link the report folder and give suite, digest, GPU, generation cap, concurrency, all outcomes, strict audit, timing and aborts
- For a model run:
  - Public harness commit that ran the benchmark (`git rev-parse HEAD`):
  - Engine and exact version:
  - Model file repository, revision and filename:
  - Quant:
  - Reasoning setting (`default` or the exact value):
- [ ] Opened the commit and model file links to check they work, or marked them unconfirmed
- [ ] Checked attribution, provenance and privacy against docs/REPORTING.md
