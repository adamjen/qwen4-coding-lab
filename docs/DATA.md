# Data separation and private evaluation

The [18 public tasks](BENCHMARK.md) are for development. The public 14/18 score is a baseline. No private evaluation result has been claimed. The repository contains checks and synthetic tests. A custodian must independently source, vet and freeze real unseen projects.

## Everyone working in Git

1. Use a public-only checkout. **Never put an evaluation vault inside a checkout**, even under an ignored path, in a fork or on a private branch. Never send private material to issue trackers, AI assistants, remote inference APIs, CI, Pages, training jobs or shared logs.
2. Review [the publication checker](../lab/public_guard.py) and the two scripts in [.githooks](../.githooks). From the root of your clone, install them before your first commit. The installation pins a copy in the local Git hooks directory. It refuses to replace existing hooks. If you use a hook manager, integrate the same staged and outgoing checks with a reviewed copy. Recheck the installed copy when the guard changes.
3. Run the public checks below. Review all staged changes and outgoing history locally. Push only public development material. Do not bypass a block. Never paste a private failure, even a filename, into a PR.

```bash
python3 -I -S lab/public_guard.py install
python3 -m lab.partitions public
python3 -m unittest discover -s tests -v
python3 -m lab.bench check
python3 -m lab.catalog
git diff --cached --stat
python3 -I -S lab/public_guard.py staged
```

Push a feature branch and wait for **Public data checks** before merging to main. A successful check validates public inputs and synthetic test cases only.

The commit hook scans Git's index, including forcibly staged files. The push hook checks outgoing commits, including files removed in later commits. It checks all reachable history on new branches. The guard rejects reserved paths, private record markers, non-development split labels, archives, unrecognized binary data, links, large blobs over 8 MiB and unexpected report files. The two bundled web fonts have a binary exception. Use a full clone. GitHub Actions checks the submitted tree **after upload**. The Pages build ships an explicit list of assets and the validated public board only. Neither CI nor Git can recognize every disguised secret. The primary control is keeping private data on a separate offline system.

## What belongs where

| Pool | Who can use it | Permitted use |
|---|---|---|
| Training | Authorized training workers | Verified ordinary and repair demonstrations, including all teacher inputs and generated variants |
| Development | Contributors | Debugging, prompt tuning, model selection, evaluation tooling and public scores |
| Holdout | Independent custodian only | One preregistered final comparison after all model choices are fixed |

Assign the entire repository family before generating a single repair. Forks, templates, upstream snapshots, translated and renamed versions, generated variants and related algorithm problems stay in one pool. Include prior trials, failed examples, teacher demonstrations and retrieval sources in the inventory. A private pool cannot be made from a subset of already published fixtures. Unknown origin or suspected overlap blocks the run pending human review.

### Open tests from other projects

HumanEval+ is development data. It is downloaded at run time and is not stored here, so the automatic overlap checks do not cover it. Never put its problems, answers or model replies into training data. Custodians must check training and holdout pools against it separately.

### Public development tasks

Keep versioned Python suites in [benchmarks](../benchmarks) under the [existing schema](BENCHMARK.md). Each new repository or UI development task goes in `tasks/dev/<track>/<id>/` with a UTF-8 `brief.txt`, text sources, checks, and `provenance.json`. The following is a synthetic format example. Replace the example values with independently reviewed public provenance.

```json
{
  "partition": "dev",
  "track": "repo",
  "id": "map-sort",
  "family": "stable-map-order",
  "lineage": "map-editor-root",
  "upstream": "example.invalid/lab/map-editor",
  "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "author": "example-author",
  "reviewer": "example-reviewer",
  "license": "Apache-2.0",
  "notices": "Retain upstream copyright notice",
  "method": "Synthetic example for documentation"
}
```

Use a stable lowercase original host/owner/repository without protocol or .git suffix. For original work without a repository use an assigned unique organizational source and a 64-character SHA-256 of the source snapshot. Otherwise pin the full lowercase 40- or 64-character upstream revision. Use stable lowercase slugs for ID, family and root lineage. A reviewer distinct from the author verifies the actual fork history and the [credits and licensing requirements](../CREDITS.md).

A renamed fork that changes its author, ID, prompt, revision and URL but retains the same root lineage as a training example is rejected from the holdout. See [the executable synthetic tests](../tests/test_partitions.py).

## Independent custodian only

Use a restricted offline POSIX machine, a dedicated account, encrypted local storage and a reviewed, pinned, clean source snapshot. Disable network, cloud backup, indexing, telemetry and assistant access. Do not run contributor branches or unreviewed code there. Keep the vault off machines used to push to GitHub. Do not share the location. Read every command before use.

Set `QCL_VAULT` privately to a new absolute directory on that machine, outside any Git tree. Never put real paths in shell history or in this repository. The CLI refuses CI environments. No model is contacted.

```bash
umask 077
python3 -m lab.partitions init
```

The command makes empty train, dev and holdout directories with mode 0700. They must all contain independently supplied data before freezing. Put one owner-only UTF-8 JSON record per task in its assigned directory, named by its ID with a .json extension and mode 0600. Use the same metadata fields as above with the correct partition. Add these three fields **only offline**.

- `schema` equals the constant `FORMAT` from [the checker](../lab/partitions.py). This marks private data for blocking even after a file rename.
- `prompt` is the complete task brief.
- `files` maps relative names to actual nonempty text contents. Include relevant source, reference, tests, scaffolding and training traces where applicable. External paths or links do not provide coverage. Review binary or unsupported material separately before admitting any pool. The checker never extracts or executes these files.

```bash
python3 -m lab.partitions freeze
python3 -m lab.partitions check
```

Freeze before training. Archive the read-only seal independently on protected offline storage. The seal binds all records, contents, paths, and public development fixtures in the pinned snapshot. It cannot be overwritten through the CLI. Compare with the independent copy before each release. A local file alone cannot protect against a custodian with write access. Any change requires a new study version and independent review. Check all later public additions for overlap before reusing a result, and retire any exposed family.

The checker compares IDs, families, lineage, canonical upstream, revision, normalized prompts and substantive file contents across pools. It checks all public benchmark versions and development projects. Text normalization handles Unicode, case and spacing. Exact matching covers all prompts and files with at least five tokens. For at least 20 tokens and eight distinct five-token windows, it blocks a Jaccard similarity of 80% or containment of 90% of the smaller set. Shared boilerplate can cause false positives. Investigate privately. Semantic rewrites, unreported ancestry and pretraining exposure require separate review. No automated check proves complete novelty.

For the training release, privately set `QCL_TRAIN_OUT` to another new absolute directory on the offline machine outside the vault and Git. After a successful export, give authorized workers only that directory by a separately approved secure route. Do not copy a partial export.

```bash
python3 -m lab.partitions export-train
```

Export rechecks every partition and the seal, then writes only the validated training records. No command exports the holdout. Never use the public benchmark runner for private evaluation. After the model, tools, budget, metrics and stop rules are locked, the custodian rechecks the seal and scores locally in an isolated environment. A final repo-level evaluator and the real tasks must be independently provided. No per-task feedback may be used to tune another candidate. If a model cannot be evaluated without sending private material off the machine, mark that comparison unavailable.

## Release checklist

- Verify rights, lineage, full coverage, human review and no cross-pool reuse. Check permissions and an independently retained seal before releasing training data or scoring.
- Public test reports may contain reviewed public evidence only. For a private evaluation, keep all raw data, IDs, per-task outcomes, manifests, seals, hashes, logs, counts of small groups and even machine paths confidential. Release only independently approved, non-identifying, sufficiently aggregated findings. Never put private evaluations on the public development board.
- On a suspected leak stop the run and publication, notify the custodian privately, isolate the data and retire the affected families. Deleting a file or post cannot undo disclosure. Use a fresh holdout for future claims.
