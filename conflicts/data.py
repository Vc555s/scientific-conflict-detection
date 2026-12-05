"""Loading paper pairs (input texts + metadata) and gold labels."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAIRS_DIR = ROOT / "data" / "pairs"
GOLD_DIR = ROOT / "gold"


@dataclass(frozen=True)
class PaperPair:
    pair_id: str
    paper_a: str  # input text given to the model (abstract)
    paper_b: str
    meta: dict    # bibliographic details


def load_pairs(pair_ids: list[str] | None = None) -> list[PaperPair]:
    pairs = []
    for d in sorted(p for p in PAIRS_DIR.iterdir() if p.is_dir()):
        if pair_ids and d.name not in pair_ids:
            continue
        pairs.append(PaperPair(
            pair_id=d.name,
            paper_a=(d / "paper_a.txt").read_text(encoding="utf-8").strip(),
            paper_b=(d / "paper_b.txt").read_text(encoding="utf-8").strip(),
            meta=json.loads((d / "meta.json").read_text(encoding="utf-8")),
        ))
    if pair_ids:
        missing = set(pair_ids) - {p.pair_id for p in pairs}
        if missing:
            raise SystemExit(f"Unknown pair id(s): {', '.join(sorted(missing))}")
    if not pairs:
        raise SystemExit(f"No paper pairs found in {PAIRS_DIR}")
    return pairs


def load_gold(pair_id: str) -> dict | None:
    path = GOLD_DIR / f"{pair_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
