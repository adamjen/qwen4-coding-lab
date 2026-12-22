import argparse
import json
from . import compare, memory, smoke


def main():
    parser = argparse.ArgumentParser(description="Qwen4 Coding Lab")
    sub = parser.add_subparsers(dest="cmd", required=True)
    plan = sub.add_parser("plan", help="Check HF metadata and list LoRA targets")
    plan.add_argument("model", choices=["unbound", "stock"])
    plan.add_argument("--rank", default=8, type=int)
    probe = sub.add_parser("smoke", help="Send six public prompts to a chat endpoint")
    probe.add_argument("--base-url", required=True)
    probe.add_argument("--model", required=True)
    score = sub.add_parser("compare", help="Compare paired one-attempt JSONL files")
    score.add_argument("base")
    score.add_argument("candidate")
    score.add_argument("--draws", type=int, default=10000)
    score.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    try:
        if args.cmd == "smoke":
            return smoke.run(args.base_url, args.model)
        if args.cmd == "plan":
            result = memory.inspect(args.model, args.rank)
        else:
            result = compare.compare(compare.load(args.base), compare.load(args.candidate),
                                     args.draws, args.seed)
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
