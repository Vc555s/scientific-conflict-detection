"""Run prompting strategies on paper pairs and save the model's JSON answers.

Example:
    python -m conflicts.run --provider openai --model <model-name>
"""

from __future__ import annotations

import argparse
import json
import platform
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .data import ROOT, load_pairs
from .llm import PROVIDERS, LLMClient
from .parse import count_sentences, extract_json, validate
from .prompts import STRATEGIES, build_prompt, sha256, system_prompt

OUTPUTS_DIR = ROOT / "outputs"


def slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", text).strip("-").lower()


def git_commit() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def load_dotenv() -> None:
    """Load KEY=VALUE lines from .env into the environment (no extra dependency needed)."""
    import os
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--provider", choices=PROVIDERS, required=True)
    p.add_argument("--model", required=True, help="Model name as the provider expects it.")
    p.add_argument("--strategies", nargs="+", default=list(STRATEGIES), choices=list(STRATEGIES))
    p.add_argument("--pairs", nargs="+", default=None, help="Pair ids (default: all in data/pairs).")
    temp = p.add_mutually_exclusive_group()
    temp.add_argument("--temperature", type=float, default=0.0,
                      help="Sampling temperature (default 0 for reproducibility).")
    temp.add_argument("--no-temperature", action="store_true",
                      help="Send no temperature; the provider's default sampling is used.")
    p.add_argument("--max-tokens", type=int, default=2048,
                   help="Output token limit (includes thinking tokens for reasoning models).")
    p.add_argument("--base-url", default=None, help="Server URL for provider openai_compatible.")
    p.add_argument("--run-name", default=None, help="Output folder name (default: model name).")
    p.add_argument("--overwrite", action="store_true", help="Re-query even if an output already exists.")
    p.add_argument("--dry-run", action="store_true", help="Write the prompts only; do not call any model.")
    args = p.parse_args(argv)
    if args.no_temperature:
        args.temperature = None
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    load_dotenv()
    pairs = load_pairs(args.pairs)
    run_name = args.run_name or slug(args.model)
    run_dir = OUTPUTS_DIR / run_name
    run_dir.mkdir(parents=True, exist_ok=True)

    client = None if args.dry_run else LLMClient(
        provider=args.provider, model=args.model, temperature=args.temperature,
        max_tokens=args.max_tokens, base_url=args.base_url)
    sys_prompt = system_prompt()

    manifest = {
        "run_name": run_name,
        "provider": args.provider,
        "model_requested": args.model,
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "base_url": client.base_url if client else args.base_url,
        "strategies": args.strategies,
        "pairs": [p.pair_id for p in pairs],
        "system_prompt_sha256": sha256(sys_prompt),
        "git_commit": git_commit(),
        "package_version": __version__,
        "python": platform.python_version(),
        "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dry_run": args.dry_run,
    }

    n_valid = n_total = 0
    for strategy in args.strategies:
        out_dir = run_dir / strategy
        out_dir.mkdir(parents=True, exist_ok=True)
        for pair in pairs:
            prompt = build_prompt(strategy, pair)
            stem = out_dir / pair.pair_id
            (stem.with_suffix(".prompt.txt")).write_text(
                f"[SYSTEM]\n{sys_prompt}\n\n[USER]\n{prompt}\n", encoding="utf-8")
            if args.dry_run:
                print(f"[dry-run] {strategy:<20} {pair.pair_id}: prompt written")
                continue

            answer_path = stem.with_suffix(".json")
            meta_path = stem.with_suffix(".meta.json")
            if meta_path.exists() and not args.overwrite:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                print(f"[skip]    {strategy:<20} {pair.pair_id}: exists (use --overwrite to re-run)")
                n_total += 1
                n_valid += int(meta.get("valid", False))
                continue

            t0 = time.time()
            resp = client.complete(sys_prompt, prompt)
            latency = round(time.time() - t0, 2)
            obj, method = extract_json(resp.text)
            errors = validate(obj)

            if obj is not None:
                answer_path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            elif answer_path.exists():
                answer_path.unlink()  # remove a stale answer from an earlier run
            meta = {
                "pair_id": pair.pair_id,
                "strategy": strategy,
                "provider": args.provider,
                "model_requested": args.model,
                "model_reported": resp.model_reported,
                "temperature_used": resp.temperature_used,
                "prompt_sha256": sha256(prompt),
                "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "latency_s": latency,
                "usage": resp.usage,
                "stop_reason": resp.stop_reason,
                "json_found_via": method,
                "valid": not errors,
                "validation_errors": errors,
                "explanation_sentences": (count_sentences(obj["explanation"])
                                          if obj and isinstance(obj.get("explanation"), str) else None),
                "notes": resp.notes,
                "raw_response": resp.text,
            }
            meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            n_total += 1
            n_valid += int(not errors)
            status = "ok" if not errors else "INVALID: " + "; ".join(errors)
            print(f"[done]    {strategy:<20} {pair.pair_id}: {status}")

    manifest["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest_path = run_dir / "run_manifest.json"
    history = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"invocations": []}
    history["invocations"].append(manifest)
    manifest_path.write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")
    if not args.dry_run:
        print(f"\n{n_valid}/{n_total} outputs passed format validation. Results in {run_dir.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
