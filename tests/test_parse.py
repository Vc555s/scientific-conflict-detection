from conflicts.parse import count_sentences, extract_json, validate

GOOD = {
    "conflicting_claim": "Method X improves accuracy on benchmark Y.",
    "conflict_type": "replication_failure",
    "explanation": "Paper A reports a 12.47% gain, e.g. on Y. Paper B (Smith et al.) finds no gain.",
}


def test_plain_json():
    import json
    obj, how = extract_json(json.dumps(GOOD))
    assert obj == GOOD and how == "whole_text"
    assert validate(obj) == []


def test_answer_tag_with_fence_and_analysis_braces():
    text = ('<analysis>Paper A says {x}. Paper B disagrees.</analysis>\n<answer>\n```json\n'
            '{"conflicting_claim": "c", "conflict_type": "outdated_information", '
            '"explanation": "One. Two."}\n```\n</answer>')
    obj, how = extract_json(text)
    assert how == "answer_tag"
    assert obj["conflict_type"] == "outdated_information"


def test_json_embedded_in_prose():
    text = 'Sure! Here is the result: {"conflicting_claim": "c", "conflict_type": "x", "explanation": "a {b}."} Hope it helps.'
    obj, how = extract_json(text)
    assert how == "embedded_object" and obj["explanation"] == "a {b}."


def test_no_json():
    obj, how = extract_json("I cannot answer that.")
    assert obj is None
    assert validate(obj) == ["no valid JSON object found in the response"]


def test_validation_errors():
    bad = dict(GOOD, conflict_type="contradiction", extra="x", explanation="Only one sentence.")
    errors = validate(bad)
    assert any("extra keys" in e for e in errors)
    assert any("not one of the allowed labels" in e for e in errors)
    assert any("1 sentences" in e for e in errors)


def test_sentence_counter():
    assert count_sentences("Paper A finds X (Li et al., 2023). Paper B, i.e. the replication, finds 3.97%.") == 2
    assert count_sentences("One. Two! Three? Four.") == 4
    assert count_sentences("The gain drops from 12.47% to 3.97%. This differs vs. Fig. 2 results.") == 2
    assert count_sentences('He said "no." Then he left.') == 2
    five = "A one. B two. C three. D four. E five."
    assert count_sentences(five) == 5 and validate(dict(GOOD, explanation=five))
