"""Checks the two-answer rule without calling a real AI.  Run:  python -m pytest -q"""
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "coco_guard_mobile"))
import two_answers as ta  # noqa: E402

PART = {"condition_title": "T", "possibility_score": "95%", "symptoms_analysis": "S",
        "cure_and_medication": "CUT IT", "fun_fact": "F", "suggested_next_step": "N"}


def look(seen):
    return {"most_likely": seen, "visible_signs": "brown tips", "most_likely_ta": "த", "visible_signs_ta": "அ"}


def check(yes, title="Leaf Rot"):
    return {"is_target_matched": yes, "en": {**PART, "condition_title": title}, "ta": {**PART}}


def client(first, second):
    def reply(model, contents, config):
        answer = first if contents[1] == ta.FIRST_LOOK_PROMPT else second
        if isinstance(answer, Exception):
            raise answer
        return SimpleNamespace(text=answer if isinstance(answer, str) else json.dumps(answer))
    return SimpleNamespace(models=SimpleNamespace(generate_content=reply))


def test_both_apps_use_the_same_rule():
    assert (ROOT / "coco_guard/two_answers.py").read_bytes() == (ROOT / "coco_guard_mobile/two_answers.py").read_bytes()


def test_treatment_only_when_both_agree():
    card = ta.combine("LEAF", look("Leaf rot"), check(True))
    assert card["source"] == "agree"
    assert card["en"]["cure_and_medication"].endswith("CUT IT") and card["ta"]["cure_and_medication"].endswith("CUT IT")


@pytest.mark.parametrize("seen", ["Cannot tell", "Bud rot", "Rhinoceros beetle damage", "Leaf rot or bud rot", "Not leaf rot"])
def test_disagreement_shows_both_answers_and_no_treatment(seen):
    card = ta.combine("LEAF", look(seen), check(True))
    assert card["source"] == "differ"
    for lang in ("en", "ta"):
        assert "CUT IT" not in card[lang]["cure_and_medication"]
        assert "KVK" in card[lang]["cure_and_medication"]
    told = "could not name a condition" if seen == "Cannot tell" else seen
    assert told in card["en"]["symptoms_analysis"] and "Leaf Rot" in card["en"]["symptoms_analysis"]


def test_no_to_the_button():
    same = ta.combine("LEAF", look("Stem bleeding"), check(False, "Not Leaf Rot: Stem Bleeding"))
    assert same["source"] == "not_seen" and same["en"]["cure_and_medication"].endswith("CUT IT")
    other = ta.combine("LEAF", look("Cannot tell"), check(False, "Not Leaf Rot: Stem Bleeding"))
    assert "KVK" in other["en"]["cure_and_medication"]


def test_stated_confidence_is_never_shown():
    for card in (ta.combine("BUD", look("Bud rot"), check(True)), ta.combine("BUD", look("x"), check(True)),
                 ta.combine("BUD", look("x"), check(False)), ta.single(check(True))):
        assert "95%" not in json.dumps(card["en"]["possibility_score"] + card["ta"]["possibility_score"])


def test_first_look_is_not_told_the_suspicion():
    """Whatever the button, the first look gets the same words, so it cannot know the choice."""
    for disease_id in ta.CONDITIONS:
        sent = []

        def reply(model, contents, config):
            sent.append(contents[1])
            return SimpleNamespace(text=json.dumps(look("x") if contents[1] == ta.FIRST_LOOK_PROMPT else check(True)))

        ta.examine(SimpleNamespace(models=SimpleNamespace(generate_content=reply)), b"jpeg", disease_id)
        assert sorted(sent) == sorted([ta.FIRST_LOOK_PROMPT, ta.check_prompt(disease_id)])


def test_first_look_is_the_wording_that_was_measured():
    """Test 3 measured this exact text. If you change it, test again and update this fingerprint."""
    assert hashlib.sha256(ta.FIRST_LOOK_PROMPT.encode()).hexdigest() == "bd84978ee57270e6f72a8f073026ee21d6e278b36ed8e2ed6ee374d1fc3ac630"


@pytest.mark.parametrize("first,second", [
    ("", check(True)), ("sorry", check(True)), ('{"most_likely": "Bud rot"', check(True)), ({"most_likely": "Bud rot"}, check(True)),
    (look("Bud rot"), ""), (look("Bud rot"), {"is_target_matched": "true", "en": PART, "ta": PART}),
    (look("Bud rot"), {"is_target_matched": True, "en": PART}), (ConnectionError(), check(True)), (look("Bud rot"), TimeoutError()),
])
def test_half_an_answer_is_rejected(first, second):
    with pytest.raises(Exception):
        ta.examine(client(first, second), b"jpeg", "BUD")


def test_whole_path_and_unknown_button():
    assert ta.examine(client(look("Bud rot"), check(True)), b"jpeg", "BUD")["source"] == "agree"
    assert ta.examine(client(AssertionError("not needed"), check(True)), b"jpeg", "UNKNOWN")["source"] == "one"


@pytest.mark.parametrize("seen", ["Stem bleeding disease", "Stem bleed", "Bleeding disease", "Stem gummosis",
                                  "Trunk sap oozing", "Stem bleeding (Thielaviopsis paradoxa)"])
def test_other_names_for_stem_bleeding_count_as_the_same(seen):
    assert ta.combine("STEM", look(seen), check(True))["source"] == "agree"


def test_unsure_card_helps_the_farmer_compare():
    guide = {"en": {"symptoms_analysis": "GUIDE SIGNS"}, "ta": {"symptoms_analysis": "GUIDE SIGNS"}}
    told = ta.combine("LEAF", look("Rhinoceros beetle damage"), check(True), guide)
    assert told["en"]["condition_title"] == "Leaf Rot, or Rhinoceros beetle damage?"
    assert "Rhinoceros beetle damage" in told["ta"]["symptoms_analysis"]   # English name kept beside the Tamil
    blank = ta.combine("LEAF", look("Cannot tell"), check(True), guide)
    assert blank["en"]["condition_title"] == "Leaf Rot? Not confirmed"
    for card in (told, blank):
        for lang in ("en", "ta"):
            assert "GUIDE SIGNS" in card[lang]["symptoms_analysis"] and card[lang]["fun_fact"] == ""


@pytest.mark.parametrize("button,seen,yes,title,warning", [
    ("LEAF", "Leaf rot", True, "Leaf Rot", "leaf_weak"),
    ("LEAF", "Leaf blight", True, "Leaf Rot", "leaf_weak"),
    ("LEAF", "Healthy palm", False, "Not Leaf Rot: Healthy", "leaf_weak"),
    ("BUD", "Bud rot", True, "Bud Rot", "leaf_lookalike"),
    ("LEAF", "Bud rot", False, "Not Leaf Rot: Bud Rot", "leaf_lookalike"),
    ("GRAY", "Gray leaf spot", True, "Gray Leaf Spot", "leaf_lookalike"),
    ("STEM", "Stem bleeding", True, "Stem Bleeding", None),
    ("BUD", "Cannot tell", True, "Bud Rot", None),       # already sent to an expert
])
def test_leaf_rot_warnings(button, seen, yes, title, warning):
    card = ta.combine(button, look(seen), check(yes, title))
    for lang in ("en", "ta"):
        text = card[lang]["cure_and_medication"]
        for key in ("leaf_weak", "leaf_lookalike"):
            assert (ta.TEXT[lang][key] in text) == (key == warning)


def test_unknown_button_warns_too():
    assert ta.TEXT["ta"]["leaf_lookalike"] in ta.single(check(True, "Bud Rot"))["ta"]["cure_and_medication"]
    assert ta.single(check(True, "Stem Bleeding"))["en"]["cure_and_medication"] == "CUT IT"
