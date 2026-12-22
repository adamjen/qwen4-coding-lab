# Google Colab

[Open the notebook](https://colab.research.google.com/github/aryan0078/qwen4-coding-lab/blob/main/notebooks/qwen4_lab.ipynb) and choose **Runtime → Run all**. The default steps need no GPU, account token or model download.

| Step | Needs | What it shows |
|---|---|---|
| 1–3. Setup, public checks, tiny model | CPU | The code installs, the tests pass and gradients reach the adapter |
| 4. Qwen2.5-Coder-0.5B | GPU with 5 GiB free, 4 GiB disk | Memory and speed of one backward pass on a real model |
| 5. Qwen4-35B Unbound | One GPU with 120 GiB free VRAM and BF16, 125 GiB disk | The same check on the project's model, for the attention or memory adapter |
| 6. Fit an adapter | The hardware for the chosen model and a cleared file | A bounded run of 1 to 10 updates |

The memory limits are conservative checks made before a download. They are not measured requirements. Step 5 does not fit a standard Colab GPU. Colab chooses which GPUs are available and ends idle sessions, so save results before you disconnect.

## Fitting

No training file has been released. When the data custodian clears one for Colab, it will be published with a SHA-256 digest. The notebook accepts UTF-8 JSON Lines with 1 to 10 rows and exactly two fields per row, `prompt` and `completion`. It checks the digest, blocks overlap with public tasks and never shortens an example to make it fit.

Uploading a file sends it to Google. Never upload private evaluation tasks or an uncleared export. Do not fit on public benchmark tasks, failed submissions or anything derived from them. See [data separation](DATA.md).

## What Colab does not run

The [coding benchmark](BENCHMARK.md) grades generated code inside Docker, which Colab does not provide. Run live benchmarks on your own machine. A gradient check or a ten-update fit is not evidence of better coding.

## Share a measurement

Set `DOWNLOAD_RESULTS`, run the last cell and attach `metrics.json` to a [compute issue](https://github.com/aryan0078/qwen4-coding-lab/issues/new?template=compute.md). Include the commit, GPU name and any failure. Follow the [reporting guide](REPORTING.md). Keep adapters out of Git.
