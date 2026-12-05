"""Compare model outputs with the gold labels.

Step 1 - build the scoring sheet (automatic type check + empty manual columns):
    python -m conflicts.evaluate sheet --run <run-name>
  -> results/<run-name>/evaluation.csv   (fill in claim_correct, explanation_score, notes)
  -> results/<run-name>/review.md        (gold vs. model side by side, to help you score)

Step 2 - after scoring, render the results table for the report:
    python -m conflicts.evaluate table --run <run-name>
  -> results/<run-name>/results_table.md

Re-running `sheet` keeps any manual scores already entered.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from statistics import mean

from .data import ROOT, load_gold, load_pairs
from .prompts import STRATEGIES

OUTPUTS_DIR = ROOT / "outputs"
RESULTS_DIR = ROOT / "results"

COLUMNS = ["pair_id", "strategy", "valid_format", "format_errors", "gold_type", "predicted_type",
           "type_correct", "gold_claim", "predicted_claim", "claim_correct", "explanation_score", "notes"]
MANUAL = ["claim_correct", "explanation_score", "notes"]
CLAIM_VALUES = {"yes", "partial", "no"}


def resolve_run(name: str | None) -> str:
    runs = sorted(d.name for d in OUTPUTS_DIR.iterdir() if d.is_dir()) if OUTPUTS_DIR.exists() else []
    if name:
        if name not in runs:
            raise SystemExit(f"Run '{name}' not found in outputs/. Available: {', '.join(runs) or 'none'}")
        return name
    if len(runs) == 1:
        return runs[0]
    raise SystemExit(f"Please choose a run with --run. Available: {', '.join(runs) or 'none'}")


def _gold_ready(gold: dict | None) -> bool:
    return bool(gold) and "TODO" not in json.dumps(gold)


def build_rows(run: str) -> list[dict]:
    run_dir = OUTPUTS_DIR / run
    strategies = [s for s in STRATEGIES if (run_dir / s).is_dir()]
    rows = []
    for pair in load_pairs():
        gold = load_gold(pair.pair_id)
        ready = _gold_ready(gold)
        for strategy in strategies:
            meta_path = run_dir / strategy / f"{pair.pair_id}.meta.json"
            if not meta_path.exists():
                continue
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            answer_path = run_dir / strategy / f"{pair.pair_id}.json"
            answer = json.loads(answer_path.read_text(encoding="utf-8")) if answer_path.exists() else {}
            pred_type = answer.get("conflict_type", "")
            rows.append({
                "pair_id": pair.pair_id,
                "strategy": strategy,
                "valid_format": "yes" if meta.get("valid") else "no",
                "format_errors": "; ".join(meta.get("validation_errors", [])),
                "gold_type": gold["conflict_type"] if ready else "TODO",
                "predicted_type": pred_type,
                "type_correct": ("yes" if pred_type == gold["conflict_type"] else "no") if ready else "",
                "gold_claim": gold["conflicting_claim"] if ready else "TODO",
                "predicted_claim": answer.get("conflicting_claim", ""),
                "claim_correct": "",
                "explanation_score": "",
                "notes": "",
                "_pred_expl": answer.get("explanation", ""),
                "_gold_expl": gold["explanation"] if ready else "TODO",
            })
    return rows


def cmd_sheet(run: str) -> int:
    rows = build_rows(run)
    if not rows:
        raise SystemExit(f"No outputs found in outputs/{run}/")
    out_dir = RESULTS_DIR / run
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "evaluation.csv"

    existing = {}
    if csv_path.exists():
        with csv_path.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                existing[(r["pair_id"], r["strategy"])] = r
    for r in rows:
        old = existing.get((r["pair_id"], r["strategy"]))
        if old:
            for col in MANUAL:
                r[col] = old.get(col, "")

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    lines = [f"# Review sheet: {run}", "",
             "Score each row in `evaluation.csv`: `claim_correct` = yes / partial / no, "
             "`explanation_score` = 1 (wrong) to 5 (as good as the gold explanation).", ""]
    for r in rows:
        lines += [f"## {r['pair_id']} / {r['strategy']}", "",
                  f"- **Format valid:** {r['valid_format']}" + (f" ({r['format_errors']})" if r["format_errors"] else ""),
                  f"- **Type:** gold `{r['gold_type']}` | model `{r['predicted_type']}`"
                  + (f" -> {r['type_correct']}" if r["type_correct"] else ""),
                  f"- **Gold claim:** {r['gold_claim']}",
                  f"- **Model claim:** {r['predicted_claim']}",
                  f"- **Gold explanation:** {r['_gold_expl']}",
                  f"- **Model explanation:** {r['_pred_expl']}", ""]
    (out_dir / "review.md").write_text("\n".join(lines), encoding="utf-8")

    todo_gold = sorted({r["pair_id"] for r in rows if r["gold_type"] == "TODO"})
    print(f"Wrote {csv_path.relative_to(ROOT)} and review.md ({len(rows)} rows).")
    if todo_gold:
        print(f"Note: gold labels not filled in yet for {', '.join(todo_gold)}; type_correct left empty.")
    return 0


def cmd_table(run: str) -> int:
    csv_path = RESULTS_DIR / run / "evaluation.csv"
    if not csv_path.exists():
        raise SystemExit(f"{csv_path.relative_to(ROOT)} not found. Run `sheet` first.")
    with csv_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    problems = []
    for r in rows:
        where = f"{r['pair_id']}/{r['strategy']}"
        if r["claim_correct"].strip().lower() not in CLAIM_VALUES:
            problems.append(f"{where}: claim_correct must be yes/partial/no")
        if r["explanation_score"].strip() not in {"1", "2", "3", "4", "5"}:
            problems.append(f"{where}: explanation_score must be 1-5")
        if not r["type_correct"]:
            problems.append(f"{where}: gold label missing (type_correct empty)")
    if problems:
        print("Scoring incomplete - the table will show '?' for these:")
        for p in problems:
            print(f"  - {p}")

    def short(s: str, n: int = 70) -> str:
        s = " ".join(s.split())
        return s if len(s) <= n else s[: n - 1] + "…"

    md = [f"## Results: {run}", "",
          "| Pair | Strategy | Format valid | Type (model) | Type correct | Claim correct | Explanation (1-5) |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['pair_id']} | {r['strategy']} | {r['valid_format']} | `{r['predicted_type'] or '-'}` | "
                  f"{r['type_correct'] or '?'} | {r['claim_correct'] or '?'} | {r['explanation_score'] or '?'} |")

    md += ["", "### Summary per strategy", "",
           "| Strategy | Valid format | Type correct | Claim yes / partial / no | Mean explanation score |",
           "|---|---|---|---|---|"]
    for strategy in dict.fromkeys(r["strategy"] for r in rows):
        rs = [r for r in rows if r["strategy"] == strategy]
        n = len(rs)
        valid = sum(r["valid_format"] == "yes" for r in rs)
        typ = sum(r["type_correct"] == "yes" for r in rs)
        claims = [r["claim_correct"].strip().lower() for r in rs]
        scores = [int(r["explanation_score"]) for r in rs
                  if r["explanation_score"].strip() in {"1", "2", "3", "4", "5"}]
        mean_s = f"{mean(scores):.2f}" if scores else "?"
        md.append(f"| {strategy} | {valid}/{n} | {typ}/{n} | {claims.count('yes')} / {claims.count('partial')} / "
                  f"{claims.count('no')} | {mean_s} |")

    md += ["", "### Gold vs. model conflict types", "", "| Pair | Gold | " +
           " | ".join(dict.fromkeys(r["strategy"] for r in rows)) + " |",
           "|---|---|" + "---|" * len(dict.fromkeys(r["strategy"] for r in rows))]
    for pair_id in dict.fromkeys(r["pair_id"] for r in rows):
        rs = {r["strategy"]: r for r in rows if r["pair_id"] == pair_id}
        gold = next(iter(rs.values()))["gold_type"]
        md.append(f"| {pair_id} | `{gold}` | " +
                  " | ".join(f"`{rs[s]['predicted_type'] or '-'}`" if s in rs else "-"
                             for s in dict.fromkeys(r["strategy"] for r in rows)) + " |")

    out = RESULTS_DIR / run / "results_table.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"\nWrote {out.relative_to(ROOT)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["sheet", "table"])
    p.add_argument("--run", default=None, help="Run name (folder in outputs/).")
    args = p.parse_args(argv)
    run = resolve_run(args.run)
    return cmd_sheet(run) if args.command == "sheet" else cmd_table(run)


if __name__ == "__main__":
    sys.exit(main())
