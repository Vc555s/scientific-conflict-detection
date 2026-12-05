"""Prompting strategies: each one is a template file in prompts/."""

from __future__ import annotations

import hashlib
from string import Template

from .data import ROOT, PaperPair
from .labels import label_definitions, label_list

PROMPTS_DIR = ROOT / "prompts"

STRATEGIES: dict[str, str] = {
    # name -> template file
    "zero_shot": "zero_shot.txt",
    "structured_analysis": "structured_analysis.txt",
    "few_shot": "few_shot.txt",
}

SYSTEM_PROMPT_FILE = "system.txt"


def system_prompt() -> str:
    return (PROMPTS_DIR / SYSTEM_PROMPT_FILE).read_text(encoding="utf-8").strip()


def build_prompt(strategy: str, pair: PaperPair) -> str:
    if strategy not in STRATEGIES:
        raise SystemExit(f"Unknown strategy '{strategy}'. Choose from: {', '.join(STRATEGIES)}")
    template = Template((PROMPTS_DIR / STRATEGIES[strategy]).read_text(encoding="utf-8"))
    return template.substitute(
        paper_a=pair.paper_a,
        paper_b=pair.paper_b,
        label_list=label_list(),
        label_definitions=label_definitions(),
    ).strip()


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
