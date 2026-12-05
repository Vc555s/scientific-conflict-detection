"""Fixed set of conflict types (from the assignment's category table)."""

LABELS: dict[str, str] = {
    "contradictory_results": "The studies report opposing findings for the same question.",
    "methodological_disagreement": "Differences in methods, data, or experimental setups lead to different conclusions.",
    "replication_failure": "A later study cannot reproduce a result reported by an earlier study.",
    "definition_scope_mismatch": "The apparent conflict may come from different definitions, populations, or conditions.",
    "effect_size_disagreement": "Both studies find an effect in the same direction but estimate very different magnitudes.",
    "outdated_information": "A claim from an earlier paper is challenged by more recent evidence.",
}


def label_list() -> str:
    """Comma-separated label names, quoted, for use inside prompts."""
    return ", ".join(f'"{name}"' for name in LABELS)


def label_definitions() -> str:
    """One line per label: name and definition."""
    return "\n".join(f"- {name}: {definition}" for name, definition in LABELS.items())
