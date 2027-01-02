"""Checks the two-answer rule without calling a real AI.  Run:  python -m pytest -q"""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "coco_guard_mobile"))
import two_answers as ta  # noqa: E402

PART = {"condition_title": "T", "possibility_score": "95%", "symptoms_analysis": "S",
        "cure_and_medication": "CUT IT", "fun_fact": "F", "suggested_next_step": "N"}


def stored_guide(path):
    """Reads the app's own guide without opening the app."""
    for node in ast.parse((ROOT / path).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.AnnAssign) and node.target.id == "FALLBACK_DISEASE_DB":
            return ast.literal_eval(node.value)


GUIDE = stored_guide("coco_guard_mobile/main.py")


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
    card = ta.combine("LEAF", look("Leaf rot"), check(True), GUIDE)
    assert card["source"] == "agree"
    for lang in ("en", "ta"):
        assert card[lang]["cure_and_medication"].endswith(GUIDE["LEAF"][lang]["cure_and_medication"])


@pytest.mark.parametrize("seen", ["Cannot tell", "Bud rot", "Rhinoceros beetle damage", "Leaf rot or bud rot", "Not leaf rot"])
def test_disagreement_shows_both_answers_and_no_treatment(seen):
    card = ta.combine("LEAF", look(seen), check(True), GUIDE)
    assert card["source"] == "differ"
    for lang in ("en", "ta"):
        assert "CUT IT" not in card[lang]["cure_and_medication"]
        assert "KVK" in card[lang]["cure_and_medication"]
    told = "could not name a condition" if seen == "Cannot tell" else seen
    assert told in card["en"]["symptoms_analysis"] and "Leaf Rot" in card["en"]["symptoms_analysis"]


def test_no_to_the_button():
    same = ta.combine("LEAF", look("Stem bleeding"), check(False, "Not Leaf Rot: Stem Bleeding"), GUIDE)
    assert same["source"] == "not_seen" and same["en"]["cure_and_medication"].endswith(GUIDE["STEM"]["en"]["cure_and_medication"])
    other = ta.combine("LEAF", look("Cannot tell"), check(False, "Not Leaf Rot: Stem Bleeding"), GUIDE)
    assert "KVK" in other["en"]["cure_and_medication"]


def test_stated_confidence_is_never_shown():
    for card in (ta.combine("BUD", look("Bud rot"), check(True), GUIDE), ta.combine("BUD", look("x"), check(True), GUIDE),
                 ta.combine("BUD", look("x"), check(False), GUIDE), ta.single(check(True))):
        assert "95%" not in json.dumps(card["en"]["possibility_score"] + card["ta"]["possibility_score"])


def test_first_look_is_not_told_the_suspicion():
    """Whatever the button, the first look gets the same words, so it cannot know the choice."""
    for disease_id in ta.CONDITIONS:
        sent = []

        def reply(model, contents, config):
            sent.append(contents[1])
            return SimpleNamespace(text=json.dumps(look("x") if contents[1] == ta.FIRST_LOOK_PROMPT else check(True)))

        ta.examine(SimpleNamespace(models=SimpleNamespace(generate_content=reply)), b"jpeg", disease_id, GUIDE)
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
        ta.examine(client(first, second), b"jpeg", "BUD", GUIDE)


def test_whole_path_and_unknown_button():
    assert ta.examine(client(look("Bud rot"), check(True)), b"jpeg", "BUD", GUIDE)["source"] == "agree"
    assert ta.examine(client(AssertionError("not needed"), check(True)), b"jpeg", "UNKNOWN", GUIDE)["source"] == "one"


@pytest.mark.parametrize("seen", ["Stem bleeding disease", "Stem bleed", "Bleeding disease", "Stem gummosis",
                                  "Trunk sap oozing", "Stem bleeding (Thielaviopsis paradoxa)"])
def test_other_names_for_stem_bleeding_count_as_the_same(seen):
    assert ta.combine("STEM", look(seen), check(True), GUIDE)["source"] == "agree"


def test_unsure_card_helps_the_farmer_compare():
    told = ta.combine("LEAF", look("Rhinoceros beetle damage"), check(True), GUIDE)
    assert told["en"]["condition_title"] == "Leaf Rot, or Rhinoceros beetle damage?"
    assert "Rhinoceros beetle damage" in told["ta"]["symptoms_analysis"]   # English name kept beside the Tamil
    blank = ta.combine("LEAF", look("Cannot tell"), check(True), GUIDE)
    assert blank["en"]["condition_title"] == "Leaf Rot? Not confirmed"
    for card in (told, blank):
        for lang in ("en", "ta"):
            assert GUIDE["LEAF"][lang]["symptoms_analysis"] in card[lang]["symptoms_analysis"] and card[lang]["fun_fact"] == ""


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
    card = ta.combine(button, look(seen), check(yes, title), GUIDE)
    for lang in ("en", "ta"):
        text = card[lang]["cure_and_medication"]
        for key in ("leaf_weak", "leaf_lookalike"):
            assert (ta.TEXT[lang][key] in text) == (key == warning)


@pytest.mark.parametrize("title,button", [("Bud Rot", "BUD ROT"), ("Stem bleeding", "STEM BLEED"), ("Cannot tell", None)])
def test_unknown_button_names_but_never_treats(title, button):
    card = ta.single(check(True, title))
    for lang in ("en", "ta"):
        steps = card[lang]["cure_and_medication"]
        assert "KVK" in steps and (button in steps if button else "4." not in steps)
    assert ta.TEXT["ta"]["leaf_weak"] in ta.single(check(True, "Leaf Rot"))["ta"]["cure_and_medication"]


@pytest.mark.parametrize("button", list(ta.CONDITIONS))
@pytest.mark.parametrize("seen", ["Bud rot", "Leaf rot", "Stem bleeding", "Gray leaf spot", "Healthy palm", "Cannot tell"])
@pytest.mark.parametrize("yes", [True, False])
def test_no_ai_treatment_or_fact_on_any_card(button, seen, yes):
    """PART holds the AI's treatment ("CUT IT"), fact ("F") and next step ("N")."""
    for card in (ta.combine(button, look(seen), check(yes, f"Not that: {seen}"), GUIDE), ta.single(check(True, seen))):
        for lang in ("en", "ta"):
            assert "CUT IT" not in json.dumps(card[lang])
            assert card[lang]["fun_fact"] != "F" and "suggested_next_step" not in card[lang]


def test_both_apps_give_the_same_doses_in_both_languages():
    windows = stored_guide("coco_guard/app.py")
    for disease_id in ta.CONDITIONS:
        en, tamil = (GUIDE[disease_id][lang]["cure_and_medication"] for lang in ("en", "ta"))
        assert windows[disease_id]["en"]["cure_and_medication"] == en
        assert windows[disease_id]["ta"]["cure_and_medication"] == tamil
        assert re.findall(r"\d+", en) == re.findall(r"\d+", tamil)
        # A bare "கி" can be read as grams or kilograms, so units are written out.
        assert not re.search(r"\d\s*கி(?!ராம்|லோ)", tamil)


def test_button_names_match_both_apps():
    for path in ("coco_guard/app.py", "coco_guard_mobile/main.py"):
        code = (ROOT / path).read_text(encoding="utf-8")
        assert all(f'"label": "{name}"' in code for name in ta.BUTTONS.values())
