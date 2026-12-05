"""Check that every gold-label file is complete and well-formed.

    python -m conflicts.check_gold
"""

from __future__ import annotations

import json
import sys

from .data import GOLD_DIR
from .labels import LABELS

TOP_KEYS = ["pair_id", "domain", "paper_a", "paper_b", "conflicting_claim", "conflict_type",
            "evidence_a", "evidence_b", "explanation"]
PAPER_KEYS = ["title", "authors", "year", "doi_or_url"]


def check_file(path) -> list[str]:
    try:
        gold = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        return [f"invalid JSON: {err}"]
    errors = []
    for key in TOP_KEYS:
        if key not in gold:
            errors.append(f"missing key '{key}'")
    extra = set(gold) - set(TOP_KEYS)
    if extra:
        errors.append(f"unexpected keys: {', '.join(sorted(extra))}")
    if gold.get("pair_id") != path.stem:
        errors.append(f"pair_id '{gold.get('pair_id')}' does not match file name '{path.stem}'")
    for side in ("paper_a", "paper_b"):
        paper = gold.get(side, {})
        for key in PAPER_KEYS:
            if key not in paper:
                errors.append(f"{side}: missing '{key}'")
        if "year" in paper and not isinstance(paper["year"], int):
            errors.append(f"{side}: 'year' must be an integer, not {type(paper['year']).__name__}")

    def walk(obj, where=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{where}.{k}" if where else k)
        elif isinstance(obj, str) and (not obj.strip() or "TODO" in obj or obj.strip() == "..."):
            errors.append(f"'{where}' is not filled in")
    walk(gold)

    ctype = gold.get("conflict_type")
    if isinstance(ctype, str) and "TODO" not in ctype and ctype not in LABELS:
        errors.append(f"conflict_type '{ctype}' is not one of: {', '.join(LABELS)}")
    return errors


def main() -> int:
    files = sorted(GOLD_DIR.glob("*.json"))
    if not files:
        print(f"No gold files in {GOLD_DIR}")
        return 1
    all_ok = True
    for path in files:
        errors = check_file(path)
        all_ok &= not errors
        print(f"{'OK  ' if not errors else 'FAIL'} {path.name}")
        for e in errors:
            print(f"      - {e}")
    print("\nAll gold labels complete." if all_ok else "\nSome gold labels are incomplete.")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
