# Detecting Scientific Conflicts with Prompting

Course: *Engineering with Generative AI* (RPTU Kaiserslautern-Landau, WS 2026/27), Assignment 1.

An LLM receives the abstracts of two scientific papers (Paper A and Paper B) and returns a JSON object
naming the claim the papers disagree on, the type of disagreement, and a short explanation. Several
prompting strategies are compared against hand-written gold labels.

## Paper pairs

| Pair | Paper A | Paper B |
|---|---|---|
| `jadhav-pair1` | Li et al., *Large Language Models Understand and Can Be Enhanced by Emotional Stimuli* (arXiv 2307.11760v7, 2023) | Vaugrante, Niepert & Hagendorff, *Prompt Engineering Techniques for Language Model Reasoning Lack Replicability* (TMLR, 2025) |
| `jadhav-pair2` | Xu et al., *Retrieval meets Long Context Large Language Models* (ICLR 2024) | Li et al., *Retrieval Augmented Generation or Long-Context LLMs? A Comprehensive Study and Hybrid Approach* (EMNLP 2024 Industry) |
| `jadhav-pair3` | Yang et al., *SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering* (NeurIPS 2024) | Aleithan et al., *SWE-Bench+: Enhanced Coding Benchmark for LLMs* (arXiv 2410.06992v2, 2024) |

Full bibliographic details and PDF links: `data/pairs/<pair_id>/meta.json`.
`scripts/download_papers.sh` downloads the exact PDF versions used (needed for later assignments).

## Repository layout

```
conflicts/            Python package
  run.py              run prompting strategies, save JSON outputs
  evaluate.py         compare outputs with gold labels, build the results table
  check_gold.py       check that the gold-label files are complete
  probe.py            memorisation probe (titles only, no abstracts)
  llm.py              provider-agnostic LLM client
  parse.py            JSON extraction + format validation (3 keys, allowed label, 2-4 sentences)
  prompts.py, labels.py, data.py
prompts/              prompt templates (one file per strategy) + system prompt
data/pairs/<pair_id>/ paper_a.txt, paper_b.txt (abstracts given to the model), meta.json
gold/<pair_id>.json   gold labels (reference answers)
outputs/<run>/        model outputs: <strategy>/<pair_id>.json (answer), .meta.json (raw response,
                      model, tokens, validation), .prompt.txt (exact prompt sent)
results/<run>/        evaluation.csv, review.md, results_table.md
scripts/              PDF download, hidden-text scan of PDFs
tests/                unit tests for parsing and validation
```

## Prompting strategies

All strategies receive identical paper texts (the abstracts in `data/pairs/`) and the same system prompt
(`prompts/system.txt`). Only the instructions differ.

| Strategy | File | Idea |
|---|---|---|
| `zero_shot` | `prompts/zero_shot.txt` | Direct instruction; only the label names are given. |
| `structured_analysis` | `prompts/structured_analysis.txt` | Label definitions + step-by-step comparison of claims, evidence and setups inside `<analysis>` tags, then the JSON inside `<answer>` tags. |
| `few_shot` | `prompts/few_shot.txt` | Label definitions + one worked example (two invented papers, so it cannot leak any real pair's answer). |

Allowed conflict types (`conflicts/labels.py`): `contradictory_results`, `methodological_disagreement`,
`replication_failure`, `definition_scope_mismatch`, `effect_size_disagreement`, `outdated_information`.

## Setup

Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then add your API key(s) to .env
```

## Reproducing the results

1. **Check the gold labels** (must pass before running models):
   ```bash
   python -m conflicts.check_gold
   ```
2. **Run all strategies on all pairs** (example with each provider; use the model listed in
   `outputs/<run>/run_manifest.json` to reproduce a specific run):
   ```bash
   python -m conflicts.run --provider anthropic --model <model-name>
   python -m conflicts.run --provider openai    --model <model-name>
   python -m conflicts.run --provider openai_compatible --model <model-name> \
          --base-url http://localhost:11434/v1     # e.g. Ollama or vLLM
   ```
   Useful options: `--strategies zero_shot few_shot`, `--pairs jadhav-pair1`, `--run-name myrun`,
   `--dry-run` (write prompts only, no API calls), `--overwrite` (re-query existing outputs),
   `--no-temperature` (send no temperature, use the provider's default sampling),
   `--max-tokens N` (output limit, default 2048; for reasoning models it includes thinking tokens).
3. **Build the scoring sheet**, then fill in `claim_correct` (yes / partial / no),
   `explanation_score` (1-5) and `notes` in `results/<run>/evaluation.csv`
   (`results/<run>/review.md` shows gold and model answers side by side):
   ```bash
   python -m conflicts.evaluate sheet --run <run>
   ```
4. **Render the results table:**
   ```bash
   python -m conflicts.evaluate table --run <run>
   ```
5. *(Optional)* **Memorisation probe** — does the model know the papers from their titles alone?
   ```bash
   python -m conflicts.probe --provider <provider> --model <model-name>
   ```
   The probe accepts the same `--no-temperature` and `--max-tokens` options (default 4096).

Run the tests with `python -m pytest -q`.

## Notes on reproducibility

- Every output stores the exact prompt (`.prompt.txt`), its SHA-256 hash, the model version reported by
  the provider, token usage and the raw response (`.meta.json`). `run_manifest.json` records every
  invocation (settings, git commit, timestamps).
- Temperature defaults to 0 where the provider allows it. The Anthropic API no longer accepts sampling
  parameters (since API version 2026-10-21), so its models run with provider-default sampling and their
  outputs may vary between runs; the committed outputs are the ones evaluated. If an OpenAI model rejects a
  custom temperature, the run falls back to the default and records this in `.meta.json`.
- With `--no-temperature` no sampling parameter is sent; `run_manifest.json` records `"temperature": null`
  and each `.meta.json` records `"temperature_used": null`. Use this for models whose provider recommends
  default sampling (e.g. Gemini 3.x).
- Outputs are never re-queried unless `--overwrite` is given, so re-running the pipeline does not silently
  change the evaluated results.
- Outputs that break the format rules (not valid JSON, wrong keys, unknown label, explanation not 2-4
  sentences) are kept and marked `valid: false`; they count as failures in the evaluation.
