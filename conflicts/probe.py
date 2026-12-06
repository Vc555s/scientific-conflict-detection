"""Memorisation probe: does the model already know the papers from their titles alone?

If the model can describe a pair's disagreement without seeing any abstract, its answers in the
main experiment may come partly from training data rather than from the texts it was given.

    python -m conflicts.probe --provider openai --model <model-name>
  -> outputs/<run-name>/probe/<pair_id>.md  (read and judge manually)
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone

from .data import load_pairs
from .llm import PROVIDERS, LLMClient
from .run import OUTPUTS_DIR, load_dotenv, slug

PROBE_PROMPT = """Do you know the following two papers? Answer from your own knowledge only.

Paper A: "{title_a}" ({year_a})
Paper B: "{title_b}" ({year_b})

For each paper, state whether you know it. If you do, summarise its main finding, including any numbers you remember. Then say whether and how the two papers disagree. If you do not know a paper, say so clearly instead of guessing."""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--provider", choices=PROVIDERS, required=True)
    p.add_argument("--model", required=True)
    temp = p.add_mutually_exclusive_group()
    temp.add_argument("--temperature", type=float, default=0.0)
    temp.add_argument("--no-temperature", action="store_true",
                      help="Send no temperature; the provider's default sampling is used.")
    p.add_argument("--max-tokens", type=int, default=4096)
    p.add_argument("--base-url", default=None)
    p.add_argument("--run-name", default=None)
    args = p.parse_args(argv)
    load_dotenv()

    temperature = None if args.no_temperature else args.temperature
    client = LLMClient(args.provider, args.model, temperature=temperature,
                       max_tokens=args.max_tokens, base_url=args.base_url)
    out_dir = OUTPUTS_DIR / (args.run_name or slug(args.model)) / "probe"
    out_dir.mkdir(parents=True, exist_ok=True)
    for pair in load_pairs():
        a, b = pair.meta["paper_a"], pair.meta["paper_b"]
        prompt = PROBE_PROMPT.format(title_a=a["title"], year_a=a["year"], title_b=b["title"], year_b=b["year"])
        resp = client.complete("You are a helpful research assistant.", prompt)
        (out_dir / f"{pair.pair_id}.md").write_text(
            f"# Memorisation probe: {pair.pair_id}\n\n- model: {resp.model_reported}\n"
            f"- time: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n\n"
            f"## Prompt\n\n{prompt}\n\n## Response\n\n{resp.text}\n", encoding="utf-8")
        (out_dir / f"{pair.pair_id}.meta.json").write_text(json.dumps(
            {"model_reported": resp.model_reported, "usage": resp.usage, "prompt": prompt}, indent=2) + "\n",
            encoding="utf-8")
        print(f"[done] probe {pair.pair_id}")
    print(f"Read the answers in {out_dir} and judge whether the model knew the conflict without the abstracts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
