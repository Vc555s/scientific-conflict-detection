"""Extract the JSON answer from a model response and validate it against the required format."""

from __future__ import annotations

import json
import re

from .labels import LABELS

REQUIRED_KEYS = ("conflicting_claim", "conflict_type", "explanation")
MIN_SENTENCES, MAX_SENTENCES = 2, 4

_ANSWER_TAG = re.compile(r"<answer>\s*(.*?)\s*</answer>", re.DOTALL | re.IGNORECASE)
_CODE_FENCE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL | re.IGNORECASE)


def extract_json(text: str) -> tuple[dict | None, str]:
    """Return (parsed_object, method). method says where the JSON was found, or why parsing failed."""
    candidates: list[tuple[str, str]] = []
    tag = _ANSWER_TAG.search(text)
    if tag:
        candidates.append(("answer_tag", tag.group(1)))
    for m in _CODE_FENCE.finditer(text):
        candidates.append(("code_fence", m.group(1)))
    candidates.append(("whole_text", text.strip()))
    candidates.extend(("embedded_object", obj) for obj in _balanced_objects(text))

    for method, chunk in candidates:
        chunk = chunk.strip()
        inner = _CODE_FENCE.search(chunk)  # fenced JSON inside <answer> tags
        if inner:
            chunk = inner.group(1)
        try:
            obj = json.loads(chunk)
        except (json.JSONDecodeError, TypeError):
            continue
        if isinstance(obj, dict):
            return obj, method
    return None, "no_valid_json_object"


def _balanced_objects(text: str) -> list[str]:
    """All top-level {...} substrings, respecting strings and escapes."""
    objects, depth, start, in_str, esc = [], 0, None, False, False
    for i, ch in enumerate(text):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth > 0:
            depth -= 1
            if depth == 0 and start is not None:
                objects.append(text[start:i + 1])
    return objects


# Abbreviations and patterns whose full stop does not end a sentence.
_ABBREVIATIONS = [
    "et al.", "e.g.", "i.e.", "vs.", "cf.", "approx.", "etc.", "Fig.", "Figs.", "Sec.", "Eq.",
    "Tab.", "Dr.", "Prof.", "Inc.", "U.S.", "resp.",
]
_PLACEHOLDER = "․"  # one-dot leader, never produced by models in practice


def count_sentences(text: str) -> int:
    protected = text
    for abbr in sorted(_ABBREVIATIONS, key=len, reverse=True):
        protected = re.sub(re.escape(abbr), abbr.replace(".", _PLACEHOLDER), protected, flags=re.IGNORECASE)
    protected = re.sub(r"\bNo\.(?=\s*\d)", "No" + _PLACEHOLDER, protected)  # "No. 5", not "no."
    protected = re.sub(r"(?<=\d)\.(?=\d)", _PLACEHOLDER, protected)          # decimals: 12.47
    protected = re.sub(r"\b([A-Z])\.(?=\s?[A-Z]\.)", r"\1" + _PLACEHOLDER, protected)  # initials
    parts = re.split(r"(?<=[.!?])[\"'”’)\]]*\s+(?=[\"'“(\[]?[A-Z0-9])", protected.strip())
    return len([p for p in parts if p.strip()])


def validate(obj: dict | None) -> list[str]:
    """Return a list of format violations (empty list = valid)."""
    if obj is None:
        return ["no valid JSON object found in the response"]
    errors = []
    keys = set(obj)
    missing = [k for k in REQUIRED_KEYS if k not in keys]
    extra = sorted(keys - set(REQUIRED_KEYS))
    if missing:
        errors.append(f"missing keys: {', '.join(missing)}")
    if extra:
        errors.append(f"unexpected extra keys: {', '.join(extra)}")
    for k in REQUIRED_KEYS:
        if k in obj and (not isinstance(obj[k], str) or not obj[k].strip()):
            errors.append(f"'{k}' must be a non-empty string")
    ctype = obj.get("conflict_type")
    if isinstance(ctype, str) and ctype.strip() and ctype not in LABELS:
        errors.append(f"conflict_type '{ctype}' is not one of the allowed labels")
    expl = obj.get("explanation")
    if isinstance(expl, str) and expl.strip():
        n = count_sentences(expl)
        if not MIN_SENTENCES <= n <= MAX_SENTENCES:
            errors.append(f"explanation has {n} sentences (required: {MIN_SENTENCES}-{MAX_SENTENCES})")
    return errors
