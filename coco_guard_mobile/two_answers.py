"""Two separate looks at one photo, so the button a grower presses cannot decide the answer.

First look:  the AI sees the photo and is NOT told what the grower suspects.
Check:       the AI is asked about the suspected condition, as before.

Treatment is shown only when both name the same condition. Otherwise the card shows both
answers and points to an expert. The code compares them, not the AI.

This file is the same in coco_guard/ and coco_guard_mobile/. Change both together.
"""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict

MODEL = "gemini-3.5-flash-lite"

PRIVACY_EN = (
    "🔒 Your photo is sent to Google for the check. With a free key, Google may use the photo and the answer "
    "to improve its products. Location details are removed first. Do not include people in the photo. "
    "Coco-Guard itself does not collect or store your photos."
)
PRIVACY_TA = (
    "🔒 உங்கள் படம் ஆய்வுக்காக Google-க்கு அனுப்பப்படும். இலவச Key என்றால், படத்தையும் பதிலையும் Google தன் "
    "சேவைகளை மேம்படுத்தப் பயன்படுத்தலாம். இருப்பிட விவரங்கள் முதலில் நீக்கப்படும். படத்தில் ஆட்கள் இருக்க வேண்டாம். "
    "Coco-Guard உங்கள் படங்களைச் சேகரிக்கவோ சேமிக்கவோ செய்யாது."
)

CONDITIONS = {
    "BUD": ("Bud Rot", "மொட்டு அழுகல்", "Phytophthora palmivora", r"bud\s*rot|phytophthora"),
    "LEAF": ("Leaf Rot", "இலை அழுகல்", "Colletotrichum gloeosporioides", r"leaf\s*rot"),
    "STEM": ("Stem Bleeding", "தண்டு இரத்தக்கசிவு", "Ceratocystis paradoxa",
             r"bleed|gummosis|thielaviopsis|ceratocystis|(stem|trunk)\s+(sap\s+)?(ooz|leak|exud|gumm)"),
    "GRAY": ("Gray Leaf Spot", "சாம்பல் இலைப் புள்ளி", "Pestalotiopsis palmarum",
             r"gr[ae]y\s*(leaf|blight)|leaf\s*spot|pestalotiopsis"),
    "HEALTHY": ("Healthy Coconut Palm", "ஆரோக்கியமான தென்னை மரம்", "None", r"\bhealthy\b"),
}

# Disease and pest signs follow the TNAU Agritech Portal coconut pages. This exact text was measured on 80 new photos
# (2 Jan 2027), so changing it means testing again.
FIELD_GUIDE = (
    "FIELD GUIDE. First decide which part of the palm is shown, then compare the signs.\n"
    "Trunk:\n"
    "- Stem bleeding: dark reddish-brown liquid from cracks in the bark, running down and drying black.\n"
    "- Tanjore wilt (basal stem rot): similar liquid starting at the very base of the trunk, with soft or "
    "flaking bark or bracket fungus there.\n"
    "- Red palm weevil: bored holes with chewed fibre sticking out, sometimes with reddish-brown liquid.\n"
    "Crown and young leaves:\n"
    "- Bud rot: spear leaf pale, withered, broken or hanging, with a soft rotting base. It is a disease of "
    "the crown, so liquid on the trunk is not a sign of it.\n"
    "- Rhinoceros beetle: clean V-shaped or diamond-shaped cuts in opened leaves, or holes with chewed fibre.\n"
    "- Leaf rot: brown water-soaked spots that join and rot the spear and young leaves; the rotted ends dry "
    "and blow away, leaving ragged, fan-like leaves.\n"
    "Older leaves:\n"
    "- Gray leaf spot: small yellow spots that turn greyish-white with a darker or yellow border and may join.\n"
    "- Leaf blight: leaflets dry from the tip down and look burnt, mostly on the lower leaves.\n"
    "- Yellowing or dry tips alone can be poor nutrition, lack of water or age.\n"
    "The photo may show none of these, or a healthy palm. Name a condition only if its signs can be seen; "
    "otherwise say that you cannot tell.\n"
    "Tamil words to use: bark பட்டை, trunk தண்டு, frond stalk மட்டை, leaf ஓலை, spear leaf குருத்து.\n\n"
)
FIRST_LOOK_PROMPT = (
    "You are an agricultural plant pathologist specializing in coconut palms (Cocos nucifera).\n"
    "Look at this photo and report only what you can see in it. Do not give any treatment.\n"
    "If the photo is not enough to name a condition, say that you cannot tell.\n\n"
    + FIELD_GUIDE +
    "Respond STRICTLY in valid JSON format with this exact structure:\n"
    "{\n"
    '  "part_shown": "which part of the palm is in the photo",\n'
    '  "visible_signs": "1 to 3 signs that can be seen",\n'
    '  "most_likely": "the most likely condition, or Cannot tell",\n'
    '  "could_also_be": "other conditions that look similar, or None",\n'
    '  "visible_signs_ta": "visible_signs in simple Tamil",\n'
    '  "most_likely_ta": "most_likely in simple Tamil"\n'
    "}"
)

CANNOT_TELL = re.compile(r"cannot|can't|unable|unclear|uncertain|unknown|not (sure|clear|enough)", re.I)

CONCISE = (
    "CRITICAL CONCISENESS & SHRINK RULES:\n"
    "- Keep outputs ultra-compact, precise, and shrunk down for rapid mobile reading.\n"
    "- Include appropriate helpful emojis (e.g. • 🍂, 1. ✂️, 2. 🛡️) to make it engaging and lively.\n"
    "- symptoms_analysis: Exactly 2 to 3 bullet points (•) describing key visual markers.\n"
    "- cure_and_medication: Exactly 2 to 3 numbered steps (1., 2.) with chemical names and dosages.\n"
    "- fun_fact: Exactly 1 punchy, memorable sentence.\n"
    "- Provide identical concise structure for BOTH English ('en') and Tamil ('ta')."
)

ANSWER_SHAPE = """Respond STRICTLY in valid JSON format with this exact structure:
{
  "is_target_matched": true or false,
  "en": {
    "condition_title": "Concise Headline in English",
    "possibility_score": "Short possibility score in English",
    "symptoms_analysis": "• 🍂 Short bullet 1\\n• 🔍 Short bullet 2",
    "cure_and_medication": "1. ✂️ Actionable step 1\\n2. 🛡️ Actionable step 2",
    "fun_fact": "1 punchy sentence in English.",
    "suggested_next_step": "Short button recommendation in English"
  },
  "ta": {
    "condition_title": "சுருக்கமான தலைப்பு தமிழில்",
    "possibility_score": "சாத்தியக்கூறு தமிழில்",
    "symptoms_analysis": "• 🍂 சுருக்கமான குறிப்பு 1\\n• 🔍 சுருக்கமான குறிப்பு 2",
    "cure_and_medication": "1. ✂️ சுருக்கமான சிகிச்சை 1\\n2. 🛡️ சுருக்கமான சிகிச்சை 2",
    "fun_fact": "1 சுவாரஸ்யமான வரி தமிழில்.",
    "suggested_next_step": "அடுத்த கட்ட வழிகாட்டல் தமிழில்"
  }
}"""

# The words on the buttons, which are in English in both languages.
BUTTONS = {"BUD": "BUD ROT", "LEAF": "LEAF ROT", "STEM": "STEM BLEED", "GRAY": "GRAY SPOT", "HEALTHY": "HEALTHY"}

TEXT = {
    "en": {
        "agree": "✅ BOTH CHECKS AGREE",
        "differ": "⚠️ NOT SURE",
        "not_seen": "⚠️ NOT SEEN IN PHOTO",
        "one": "🩺 ONE CHECK ONLY",
        "answers_heading": "👀 THE TWO ANSWERS",
        "steps_heading": "🧭 WHAT TO DO NOW",
        "guide_heading": "📖 WHAT THE GUIDE ADVISES",
        "guide_badge": "📖 FROM THE GUIDE",
        "check_it": "\n4. 👆 To check this answer, tap the {button} button.",
        "agree_note": "Both AI checks named the same condition. This is advice, not a confirmed diagnosis.",
        "differ_note": "Please ask an expert before you treat this palm.",
        "one_note": "The AI's best guess. There is no second answer to compare it with.",
        "differ_title": "{name}, or {seen}?",
        "differ_title_long": "{name}, or something else?",
        "unsure_title": "{name}? Not confirmed",
        "asked_yes": "• 👆 You chose {name}. Asked about it, the AI said yes.",
        "asked_no": "• 👆 You chose {name}. Asked about it, the AI said no: {title}",
        "alone": "• 👁️ Without knowing your choice, the AI saw: {seen}",
        "alone_unsure": "• 👁️ Without knowing your choice, the AI could not name a condition.",
        "signs": "• 🔍 Signs it reported: {signs}",
        "leaf_weak": (
            "⚠️ The AI is weak at leaf rot. Do not rely on this card alone, whether it says yes or no. "
            "Show the young leaves to your Agricultural Officer."
        ),
        "leaf_lookalike": (
            "⚠️ Leaf rot can be mistaken for this. Ask your Agricultural Officer before you cut or spray."
        ),
        "compare": "📖 Compare your palm with the guide signs of {name}:",
        "expert": (
            "1. 🛑 Do not cut or spray yet. A wrong treatment can harm the palm.\n"
            "2. 📸 Take clear, close photos of the crown, leaves and stem.\n"
            "3. 👨‍🌾 Show them to your Agricultural Extension Officer or KVK."
        ),
    },
    "ta": {
        "agree": "✅ பதில்கள் ஒத்துப்போகின்றன",
        "differ": "⚠️ உறுதியில்லை",
        "not_seen": "⚠️ படத்தில் காணவில்லை",
        "one": "🩺 ஒரே ஒரு ஆய்வு",
        "answers_heading": "👀 இரண்டு பதில்கள்",
        "steps_heading": "🧭 இப்போது என்ன செய்வது",
        "guide_heading": "📖 கையேடு கூறும் வழிமுறை",
        "guide_badge": "📖 கையேடு",
        "check_it": "\n4. 👆 இந்தப் பதிலைச் சரிபார்க்க {button} பொத்தானை அழுத்தவும்.",
        "agree_note": "இரண்டு AI ஆய்வுகளும் ஒரே நிலையைக் கூறின. இது ஆலோசனை மட்டுமே; உறுதியான நோயறிதல் அல்ல.",
        "differ_note": "சிகிச்சைக்கு முன் நிபுணரிடம் கேளுங்கள்.",
        "one_note": "இது AI-யின் ஊகம். ஒப்பிட இரண்டாவது பதில் இல்லை.",
        "differ_title": "{name} அல்லது {seen}?",
        "differ_title_long": "{name} அல்லது வேறு ஏதாவதா?",
        "unsure_title": "{name}? உறுதி செய்யப்படவில்லை",
        "asked_yes": "• 👆 நீங்கள் தேர்ந்தெடுத்தது {name}. அதைப் பற்றிக் கேட்டபோது AI ஆம் என்றது.",
        "asked_no": "• 👆 நீங்கள் தேர்ந்தெடுத்தது {name}. அதைப் பற்றிக் கேட்டபோது AI இல்லை என்றது: {title}",
        "alone": "• 👁️ உங்கள் தேர்வை அறியாமல் AI கண்டது: {seen}",
        "alone_unsure": "• 👁️ உங்கள் தேர்வை அறியாமல் AI-யால் எந்த நோயையும் கூற முடியவில்லை.",
        "signs": "• 🔍 AI கூறிய அறிகுறிகள்: {signs}",
        "leaf_weak": (
            "⚠️ இலை அழுகலை AI பல நேரங்களில் தவறவிடுகிறது. ஆம் என்றாலும் இல்லை என்றாலும் இந்தப் பதிலை மட்டும் நம்ப வேண்டாம். "
            "இளம் ஓலைகளை வேளாண்மை அலுவலரிடம் காட்டவும்."
        ),
        "leaf_lookalike": (
            "⚠️ இலை அழுகலை இந்த நோயாகத் தவறாக நினைக்க வாய்ப்புண்டு. வெட்டும் முன் அல்லது மருந்து தெளிக்கும் முன் "
            "வேளாண்மை அலுவலரிடம் கேளுங்கள்."
        ),
        "compare": "📖 {name} நோய்க்கான கையேடு அறிகுறிகளுடன் உங்கள் மரத்தை ஒப்பிடவும்:",
        "expert": (
            "1. 🛑 இப்போதே வெட்டவோ மருந்து தெளிக்கவோ வேண்டாம். தவறான சிகிச்சை மரத்தைப் பாதிக்கலாம்.\n"
            "2. 📸 மகுடம், இலைகள் மற்றும் தண்டைத் தெளிவாக அருகில் படம் எடுக்கவும்.\n"
            "3. 👨‍🌾 வேளாண்மை விரிவாக்க அலுவலர் அல்லது கேவிகே (KVK) மையத்தில் காட்டவும்."
        ),
    },
}


def check_prompt(disease_id: str) -> str:
    """The prompt measured in the 80-photo tests, unchanged."""
    if disease_id == "UNKNOWN":
        task = (
            "The user has not named a disease. Say what the photo shows, or that you cannot tell. "
            "Set is_target_matched to true."
        )
    else:
        name, _, pathogen, _ = CONDITIONS[disease_id]
        task = (
            f"The user wants to know whether the photo shows: {name} ({pathogen}).\n"
            f"This is only the user's guess. Judge from the photo.\n"
            f"IF YES: set is_target_matched to true and give the visible symptoms and treatment.\n"
            f"IF NO: set is_target_matched to false, start condition_title with 'Not {name}', "
            f"say what it looks like instead or that you cannot tell, and explain why."
        )
    return (
        "You are an authoritative Botanical Doctor and Agricultural Plant Pathologist "
        "specializing in coconut palms (Cocos nucifera).\n"
        f"{task}\n\n{CONCISE}\n\n{ANSWER_SHAPE}"
    )


def read_json(text: str) -> Dict[str, Any]:
    start, end = (text or "").find("{"), (text or "").rfind("}")
    if start == -1 or end <= start:
        raise ValueError("No JSON in AI answer")
    data = json.loads(text[start:end + 1])
    if not isinstance(data, dict):
        raise ValueError("AI answer is not an object")
    return data


def read_first_look(text: str) -> Dict[str, Any]:
    data = read_json(text)
    for field in ("most_likely", "visible_signs", "most_likely_ta", "visible_signs_ta"):
        if isinstance(data.get(field), list):
            data[field] = ", ".join(map(str, data[field]))
        if not (isinstance(data.get(field), str) and data[field].strip()):
            raise ValueError("Incomplete first look")
    return data


def read_check(text: str) -> Dict[str, Any]:
    data = read_json(text)
    if not isinstance(data.get("is_target_matched"), bool):
        raise ValueError("No clear yes or no in AI answer")
    for lang in ("en", "ta"):
        part = data.get(lang)
        if not isinstance(part, dict) or not all(
            isinstance(part.get(k), str) and part[k].strip()
            for k in ("condition_title", "symptoms_analysis", "cure_and_medication")
        ):
            raise ValueError("Incomplete AI answer")
    return data


def condition_named(text: str) -> str:
    """The one condition a phrase names, or '' if it names none or several."""
    for _, _, _, pattern in CONDITIONS.values():   # 'Not Bud Rot', 'no bud rot' name nothing
        text = re.sub(rf"\b(not|no|without)\s+(a\s+|an\s+)?({pattern})", " ", text, flags=re.I)
    found = [key for key, (_, _, _, pattern) in CONDITIONS.items() if re.search(pattern, text, re.I)]
    return found[0] if len(found) == 1 else ""


def leaf_rot_warning(chosen: str, treated: str, lang: str) -> str:
    """In test 3 the AI rarely named leaf rot, and every wrong-disease treatment was on a leaf rot photo."""
    if treated in ("BUD", "GRAY"):
        return TEXT[lang]["leaf_lookalike"] + "\n\n"
    return TEXT[lang]["leaf_weak"] + "\n\n" if "LEAF" in (chosen, treated) else ""


def combine(disease_id: str, first_look: Dict[str, Any], check: Dict[str, Any],
            guide: Dict[str, Any]) -> Dict[str, Any]:
    """Compares the two answers and builds the card. `guide` is the app's whole stored guide.

    The AI only identifies. Treatment always comes from the guide, never from the AI.
    """
    seen_text = first_look["most_likely"].strip()
    seen = condition_named(seen_text)
    unsure = not seen and bool(CANNOT_TELL.search(seen_text))
    said_yes = check["is_target_matched"]
    answer = disease_id if said_yes else condition_named(check["en"]["condition_title"])
    same = bool(seen) and seen == answer
    source = "agree" if same and said_yes else "differ" if said_yes else "not_seen"

    card: Dict[str, Any] = {"source": source, "is_target_matched": said_yes}
    for lang in ("en", "ta"):
        words, part = TEXT[lang], check[lang]
        tamil = lang == "ta"
        name = CONDITIONS[disease_id][1 if tamil else 0]
        # The AI's Tamil names can be loose, so the English name stays beside them for the officer.
        seen_here = f"{first_look['most_likely_ta'].strip()} ({seen_text})" if tamil else seen_text
        lines = [
            words["asked_yes" if said_yes else "asked_no"].format(name=name, title=part["condition_title"]),
            words["alone_unsure"] if unsure else words["alone"].format(seen=seen_here),
            words["signs"].format(signs=first_look["visible_signs_ta" if tamil else "visible_signs"]),
        ]
        if source == "differ":
            lines += ["", words["compare"].format(name=name), guide[disease_id][lang]["symptoms_analysis"]]
        title = part["condition_title"]
        if source == "differ":
            short = first_look["most_likely_ta"].strip() if tamil else seen_text
            key = "unsure_title" if unsure else "differ_title" if len(short) <= 40 else "differ_title_long"
            title = words[key].format(name=name, seen=short)
        card[lang] = {
            "heading": words[source],
            "condition_title": title,
            "possibility_score": words["agree_note" if same else "differ_note"],
            "symptoms_analysis": part["symptoms_analysis"] if source == "agree" else "\n".join(lines),
            "cure_and_medication": leaf_rot_warning(disease_id, seen if same else "", lang)
            + (guide[seen][lang]["cure_and_medication"] if same else words["expert"]),
            "steps_heading": words["guide_heading" if same else "steps_heading"],
            "fun_fact": guide[seen][lang]["fun_fact"] if same else "",
            "fact_badge": words["guide_badge"],
        }
        if source != "agree":
            card[lang]["answers_heading"] = words["answers_heading"]
    return card


def single(check: Dict[str, Any]) -> Dict[str, Any]:
    """The Unknown button: nothing was suggested, so there is only one answer, and no treatment.

    If the AI names a condition, its button runs the two checks that treatment needs.
    """
    named = condition_named(check["en"]["condition_title"])
    card: Dict[str, Any] = {"source": "one", "is_target_matched": True}
    for lang in ("en", "ta"):
        words, part = TEXT[lang], check[lang]
        card[lang] = {
            "heading": words["one"],
            "condition_title": part["condition_title"],
            "possibility_score": words["one_note"],
            "symptoms_analysis": part["symptoms_analysis"],
            "cure_and_medication": leaf_rot_warning(named, "", lang) + words["expert"]
            + (words["check_it"].format(button=BUTTONS[named]) if named else ""),
            "steps_heading": words["steps_heading"],
            "fun_fact": "",
        }
    return card


def examine(client: Any, photo_jpeg: bytes, disease_id: str,
            guide: Dict[str, Any]) -> Dict[str, Any]:
    """Asks both questions at the same time. Raises if either answer cannot be used."""
    from google.genai import types

    photo = types.Part.from_bytes(data=photo_jpeg, mime_type="image/jpeg")
    config = types.GenerateContentConfig(response_mime_type="application/json")

    def ask(prompt: str) -> str:
        return client.models.generate_content(model=MODEL, contents=[photo, prompt], config=config).text or ""

    if disease_id == "UNKNOWN":
        return single(read_check(ask(check_prompt(disease_id))))
    with ThreadPoolExecutor(max_workers=2) as pool:
        look, check = pool.submit(ask, FIRST_LOOK_PROMPT), pool.submit(ask, check_prompt(disease_id))
        return combine(disease_id, read_first_look(look.result()), read_check(check.result()), guide)
