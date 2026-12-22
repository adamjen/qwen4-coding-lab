"""Optional Colab LoRA pilot. No vault input, benchmark execution or publishing."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import shutil
import time

from . import memory, partitions, public_guard

PROXY = dict(id="Qwen/Qwen2.5-Coder-0.5B-Instruct",
             revision="ea3f2471cf1b1f0db85067f1ef93848e38e88c25")
GIB = 1024**3
# Conservative free space gates, not measured fit guarantees.
BUDGET = {"proxy": (5, 4), "unbound": (120, 125)}
LIMIT = 4 * 1024**2


def require(ok, message):
    if not ok:
        raise ValueError(message)


def resources(profile, free_gpu, free_disk, bf16):
    gpu, disk = BUDGET[profile]
    require(free_gpu >= gpu * GIB and free_disk >= disk * GIB,
            f"Need {gpu} GiB free VRAM and {disk} GiB free cache disk. Use a smaller profile.")
    require(profile != "unbound" or bf16, "Unbound requires native BF16 support.")


def release(data, expected):
    """Validate a minimized, explicitly cloud-cleared derivative of a training export."""
    require(0 < len(data) <= LIMIT and re.fullmatch("[0-9a-f]{64}", expected)
            and hashlib.sha256(data).hexdigest() == expected, "Check the approved file and digest.")
    index, _ = partitions.public_development()
    rows, seen = [], set()
    for line in data.decode("utf8").splitlines():
        row = json.loads(line, object_pairs_hook=partitions.unique_fields)
        require(isinstance(row, dict) and set(row) == {"prompt", "completion"}
                and all(isinstance(v, str) and 0 < len(v.strip()) <= len(v) <= 16384
                        and "<|" not in v for v in row.values()), "Invalid example.")
        public_guard.check_content("row", "\n".join(row.values()).encode())
        for value in row.values():
            index.text(value, partitions.SPLITS[0], prompt=True)
        key = partitions.normalized(row["prompt"])
        require(key not in seen and len(rows) < 1000, "Duplicate prompt or too many rows.")
        rows.append(row)
        seen.add(key)
    require(rows, "Empty release.")
    return rows


def encode(tokenizer, row, window):
    # Only the verified next action and end-of-message token contribute to loss.
    rendered = tokenizer.apply_chat_template(
        [{"role": "user", "content": row["prompt"]}], tokenize=False,
        add_generation_prompt=True, enable_thinking=False)
    prefix = tokenizer.encode(rendered, add_special_tokens=False)
    answer = tokenizer.encode(row["completion"], add_special_tokens=False)
    end = tokenizer.convert_tokens_to_ids("<|im_end|>")
    require(prefix and answer and end is not None and end != tokenizer.unk_token_id,
            "Check tokenizer and example.")
    answer = answer + [end]
    require(len(prefix) + len(answer) <= window, "Over context cap. No truncation or dropped rows.")
    return prefix + answer, [-100] * len(prefix) + answer


def attach(base, profile, target):
    from peft import LoraConfig, get_peft_model
    import torch

    require(target in ("attention", "memory"), "Unknown target.")
    real = profile == "unbound"
    require(real or target == "attention", "Memory targets require Unbound.")
    cfg = base.config.text_config if real else base.config
    root = "model.language_model.layers" if real else "model.layers"
    if target == "attention":
        names = []
        for i in range(cfg.num_hidden_layers):
            suffix = ("linear_attn.out_proj" if real and cfg.layer_types[i] == "linear_attention"
                      else "self_attn.o_proj")
            names.append(f"{root}.{i}.{suffix}")
    else:
        names = [f"{root}.1.ple.{which}_proj" for which in ("key", "value")]
    modules = [base.get_submodule(n) for n in names]
    require(all(isinstance(m, torch.nn.Linear) for m in modules), "Unsupported projection.")
    expected = sum(8 * (m.in_features + m.out_features) for m in modules)
    if target == "memory":
        require(expected == 114688 and [(m.in_features, m.out_features) for m in modules]
                == [(2048, 8192), (2048, 2048)], "Unexpected memory dimensions.")
    base.requires_grad_(False)
    model = get_peft_model(base, LoraConfig(r=8, lora_alpha=16, lora_dropout=0,
                                           target_modules=names, bias="none"))
    active = {n: p for n, p in model.named_parameters() if p.requires_grad}
    require(sum(p.numel() for p in active.values()) == expected and len(active) == 2 * len(names)
            and all(".lora_" in n for n in active), "Unexpected unfrozen parameters.")
    return model, active, names


def execute(profile="tiny", target="attention", steps=1, window=512, seed=42,
            allow_download=False, approved=False, digest="", source=None, output=None):
    """Run a disposable gradient check by default. Fit only on a cleared, checked file."""
    import resource
    import torch
    from transformers import (AutoTokenizer, Qwen2Config, Qwen2ForCausalLM,
                              Qwen4MoeForConditionalGeneration)
    import transformers, peft, accelerate
    require(profile in ("tiny", *BUDGET) and (target == "attention" or
            (target == "memory" and profile == "unbound")), "Check profile and target.")
    require(type(steps) is int and 1 <= steps <= 10 and window in (128, 512, 1024, 2048)
            and type(seed) is int and 0 <= seed < 2**31, "Check steps, window and seed.")
    require(output is not None and not Path(output).exists(), "Use a new output folder.")
    fit = source is not None
    require(fit == bool(approved) == bool(digest), "Check training consent and digest.")
    require(not fit or (profile in BUDGET and approved is True), "No training on synthetic inputs.")
    require(fit or steps == 1, "Gradient check uses one backward pass.")
    torch.manual_seed(seed)
    cuda = profile != "tiny"
    device = "cuda:0" if cuda else "cpu"
    dtype = torch.float32
    if cuda:
        from huggingface_hub.constants import HF_HUB_CACHE
        require(allow_download is True and torch.cuda.is_available(), "Opt in and choose a GPU runtime.")
        cache = Path(HF_HUB_CACHE)
        cache.mkdir(parents=True, exist_ok=True)
        bf16 = torch.cuda.is_bf16_supported(including_emulation=False)
        resources(profile, torch.cuda.mem_get_info(0)[0], shutil.disk_usage(cache).free, bf16)
        dtype = torch.bfloat16 if bf16 else torch.float32
        torch.cuda.reset_peak_memory_stats(0)
        ref = PROXY if profile == "proxy" else memory.MODELS["unbound"]
        options = dict(revision=ref["revision"], token=False, trust_remote_code=False)
        if fit:
            path = Path(source)
            partitions.regular(path)
            require(path.stat().st_size <= LIMIT, "Release too large.")
            rows = release(path.read_bytes(), digest)
            require(len(rows) == steps, "Supply exactly one reviewed example per update.")
            # Unbound keeps its standard tokenizer and Jinja template in this subdirectory.
            extra = {"subfolder": "tokenizer-compat"} if profile == "unbound" else {}
            tok = AutoTokenizer.from_pretrained(ref["id"], **options, **extra)
            batches = [encode(tok, row, window) for row in rows]
        cls = Qwen2ForCausalLM if profile == "proxy" else Qwen4MoeForConditionalGeneration
        base = cls.from_pretrained(ref["id"], dtype=dtype, device_map={"": 0},
                                   use_safetensors=True, **options)
    else:
        ref = {"id": "random-Qwen2", "revision": "synthetic"}
        base = Qwen2ForCausalLM(Qwen2Config(vocab_size=128, hidden_size=64, intermediate_size=128,
                                num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2))
    if not fit:
        tokens = torch.randint(1, 120, (window,)).tolist()
        batches = [(tokens, [-100] * (window // 2) + tokens[window // 2:])]
    model, active, names = attach(base, profile, target)
    model.train()
    if cuda:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    params = list(active.values())
    opt = torch.optim.AdamW(params, lr=5e-5, weight_decay=0) if fit else None
    if cuda:
        torch.cuda.synchronize()
    start = time.perf_counter()
    losses, norms = [], []
    for tokens, labels in batches:
        model.zero_grad(set_to_none=True)
        loss = model(input_ids=torch.tensor([tokens], device=device),
                     labels=torch.tensor([labels], device=device), use_cache=False).loss
        require(math.isfinite(loss.item()), "Nonfinite loss. Stop.")
        loss.backward()
        require(all(p.grad is not None for p in params), "Disconnected adapter.")
        norm = torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True).item()
        require(norm > 0, "Zero gradient. Stop.")
        if fit:
            opt.step()
        losses.append(loss.item())
        norms.append(norm)
    if cuda:
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - start
    directory = Path(output)
    directory.mkdir(mode=0o700)
    if fit:
        require(all(torch.isfinite(p).all().item() for p in params), "Nonfinite adapter.")
        model.save_pretrained(directory / "adapter", safe_serialization=True, save_embedding_layers=False)
    count = sum(len(t) for t, _ in batches)
    summary = dict(mode="fit" if fit else "synthetic gradient check", profile=profile, model=ref["id"],
                   revision=ref["revision"], seed=seed, targets=names, rank=8, alpha=16, window=window,
                   updates=len(losses) if fit else 0, learning_rate=5e-5 if fit else None,
                   trainable=sum(p.numel() for p in params), microbatch=1, dtype=str(dtype),
                   loss=losses, gradient_norm=norms, tokens=count, seconds=elapsed,
                   tokens_per_second=count / elapsed, supervised_tokens=sum(
                       v != -100 for _, labels in batches for v in labels),
                   peak_process_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                   * (1 if sys.platform == "darwin" else 1024),
                   peak_gpu_bytes=torch.cuda.max_memory_allocated(0) if cuda else 0,
                   device=torch.cuda.get_device_name(0) if cuda else "CPU",
                   versions={m.__name__: m.__version__ for m in (torch, transformers, peft, accelerate)})
    (directory / "metrics.json").write_text(json.dumps(summary, indent=2))
    return summary
