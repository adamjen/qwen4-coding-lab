# Credits and provenance

[aryan0078](https://github.com/aryan0078) initiated Qwen4 Coding Lab. Thanks to the [contributors](https://github.com/aryan0078/qwen4-coding-lab/graphs/contributors), maintainers, task authors, reviewers and people offering hardware. The initial tools, public exercises, research documentation and website were developed with assistance from [OpenAI Codex](https://openai.com/codex/). This independent project has no implied endorsement from the organizations below.

## Checkpoints and implementation references

| Credit | Role |
|---|---|
| [Qwen team, Alibaba Cloud](https://huggingface.co/Qwen/Qwen4-35B-A3B) | Qwen4-35B-A3B architecture, stock checkpoint and comparison reference |
| [nokeep / nokeepai](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound/tree/v1.4) | Unbound v1.4, the primary study model |
| [jfiekdjdk](https://huggingface.co/jfiekdjdk/Qwen4-35B-A3B-Unbound-v1.4-QEngine-AKF) | Third-party Unbound A-KF conversion on the reference machine |
| [bpx03 and QEngine contributors](https://github.com/bpx03/QEngine) | Serving runtime and conversion guidance. The reference setup uses v2.4.0. |
| [Hugging Face Hub](https://huggingface.co/) and [Transformers contributors](https://github.com/huggingface/transformers/blob/main/src/transformers/models/qwen4_moe/modeling_qwen4_moe.py) | Model metadata, tensor indexes and reference architecture used for the adapter planner |

The exact model revisions are in [models.json](models.json). These repositories list Apache-2.0 at the pinned revisions. No model weights are redistributed here. Retain each source's license, notices and change records when distributing a derivative. Check the [Unbound NOTICE](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound/blob/v1.4/NOTICE) and the selected revision before release.

## Measurements and tools in use

- [Artificial Analysis](https://artificialanalysis.ai/models/claude-opus-5-5) provides the published Opus comparison. [Stock Qwen4 results](https://artificialanalysis.ai/models/comparisons/qwen4-35b-a3b-vs-minimax-m4) supply four effort settings. The site displays selected results for [FrontierCode-AA 2.0](https://artificialanalysis.ai/evaluations/frontiercode-2-0), based on Cognition's FrontierCode, and [Terminal-Bench](https://www.tbench.ai/). The mean absolute gap is our descriptive calculation. No private benchmark data or official scores for our variants are included.
- [Anthropic](https://platform.claude.com/docs/en/models/opus-5-5/overview) supplies the optional paid Claude Opus 5.5 API reference. The local candidate uses an OpenAI-compatible Chat Completions interface. A working integration is distinct from a completed paid run.
- [Python and its community](https://www.python.org/), [Docker](https://www.docker.com/), [the official Python image maintainers](https://github.com/docker-library/python) and [Debian](https://www.debian.org/) provide the runtime and container foundations. The six original tasks and 12 additional core-v2 tasks ship under this project's license.
- [GitHub](https://github.com/) hosts code, Issues, Actions and Pages. CI uses [actions/checkout](https://github.com/actions/checkout) and [actions/setup-python](https://github.com/actions/setup-python). The site uses [upload-pages-artifact](https://github.com/actions/upload-pages-artifact) and [deploy-pages](https://github.com/actions/deploy-pages). Browser checks use [Playwright](https://playwright.dev/) and Chrome during development.
- The website bundles Latin variable fonts from [Geist](https://github.com/vercel/geist-font) by the Geist Project Authors, distributed by [Fontsource](https://fontsource.org/). See the included SIL Open Font License files for [Geist](docs/assets/geist-LICENSE.txt) and [Geist Mono](docs/assets/geist-mono-LICENSE.txt). Project artwork and particle rendering are original to the site.

- [HumanEval+](https://huggingface.co/datasets/evalplus/humanevalplus) by Liu et al. and the [EvalPlus](https://github.com/evalplus/evalplus) contributors provides the open test suite, under Apache 2.0. It extends [HumanEval](https://github.com/openai/human-eval) by Chen et al. at OpenAI, under MIT. The lab downloads a pinned copy and does not redistribute it.

## Research influences and proposed methods

These papers inform experimental design. Listing research here does not mean its code or datasets have been included, or that its reported gains have been reproduced.

| Authors and work | What it informs |
|---|---|
| Hu et al., [LoRA](https://arxiv.org/abs/2106.09685) | Low-rank updates and adapter controls |
| Li et al., [Counterfactual Rollout Replay](https://arxiv.org/abs/2609.33875) | Restoring a decision point and comparing continuations |
| Lv et al., [FailForge](https://arxiv.org/abs/2608.08570) | Recovering verified training examples from failures |
| He et al., [SWE-OPD](https://arxiv.org/abs/2611.21020) | Supervision at states visited by the learner |
| Liang et al., [SWE-Growth](https://arxiv.org/abs/2611.23876) | Selecting tasks by observed learning opportunities |
| Peng et al., [Orchard](https://arxiv.org/abs/2605.15040) | Distinguishing learning from inference-time selection |
| Cheng et al., [Engram](https://arxiv.org/abs/2601.07372) and Cheng et al., [Memory Grafting](https://arxiv.org/abs/2605.20948) | Conditional memory hypotheses |
| [Vardaan97’s community study](https://huggingface.co/blog/Vardaan97/qwen4-reads-deepseek-engram) | Shuffled-address and equal-parameter controls |
| Yang et al., [SWE-smith](https://arxiv.org/abs/2504.21798) | Executable repository tasks |
| He et al., [Vision2Web](https://arxiv.org/abs/2603.26648) | Browser and full-stack checks |
| Jain et al., [LiveCodeBench](https://arxiv.org/abs/2403.07974) | Fresh algorithm evaluations |
| Zhao et al., [SpecBench](https://arxiv.org/abs/2605.21384) | Independent checks of combined features |

Potential training tools include [Hugging Face PEFT](https://github.com/huggingface/peft), [PyTorch](https://pytorch.org/) and [Unsloth](https://github.com/unslothai/unsloth). They are not required by the current CLI. The optional [Colab notebook](docs/COLAB.md) uses PyTorch, PEFT, [Transformers](https://github.com/huggingface/transformers) and [Accelerate](https://github.com/huggingface/accelerate). Its small test model is [Qwen2.5-Coder-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct) from the Qwen team, under Apache 2.0.

## Adding or correcting credit

Include source links, versions, roles, license or notice requirements and public handles with permission in the PR. Credit compute, design, review, replication and data work as well as code. Link evidence for measured contributions. Open a documentation issue to correct a credit. The project [Apache 2.0 license](LICENSE) covers original project work. Upstream assets retain their respective licenses.


## Test bench contributors

- [@aryan0078](https://github.com/aryan0078) provided the hardware, project direction and approval for the [first core-v2 run](reports/aryan0078/20261222-core-v2/README.md). OpenAI Codex generated the additional exercises and separate checks, implemented the parser and ran the authorized tests. No independent human replication is claimed.
- The [author directory](https://aryan0078.github.io/qwen4-coding-lab/#runs) is built from each contributor's evidence. Individual task metadata retains the task creator. Use the [reporting guide](docs/REPORTING.md) to submit or update public credit.
