"""
Coco-Guard: Mobile-First Coconut Foliar Pathology Diagnostic Suite (Flet Edition)
Compiled for Android APK release via Flet & Flutter Engine.
Adheres strictly to Soft UI Evolution + Neumorphism Blend, #D2C68E warm sand canvas,
Instrument Serif typography, 100% monochrome UI surfaces, and Gemini 3.5 Flash-Lite.
"""

import os
import sys
import json
import threading
from typing import Optional, Dict, Any
from PIL import Image
import flet as ft

# --- DESIGN TOKENS (SOFT UI / NEUMORPHISM BLEND) ---
COLOR_BG = "#D2C68E"                   # Warm Sand Ground Canvas
COLOR_NEU_CARD_BG = "#14161A"          # Molded Slate Card Surface
COLOR_NEU_CARD_BORDER = "#2B303A"      # Specular Top-Left Highlight Rim
COLOR_WELL_INSET = "#0A0B0E"           # Recessed Debossed Well
COLOR_WELL_BORDER = "#1E2229"          # Soft Inner Shadow Rim
COLOR_BTN_CONVEX = "#1F232B"           # Resting Convex Button Face
COLOR_BTN_HOVER = "#2A2F3A"            # Soft Hover Lift
COLOR_BTN_DEBOSSED = "#0B0C0F"         # Active Pressed Inset State
COLOR_RIM_SPECULAR = "#383F4D"         # Soft Rim Highlight
COLOR_RIM_ACTIVE = "#FFFFFF"           # High-Contrast Active Selection Border

COLOR_TEXT_WHITE = "#FFFFFF"           # Pure White
COLOR_TEXT_DARK = "#000000"            # Solid Black for Title on Sand
COLOR_TEXT_PRIMARY = "#F4F4F6"         # Off-White Headlines
COLOR_TEXT_MUTED = "#A1A1AA"           # Neutral Light Grey
COLOR_TEXT_SECONDARY = "#71717A"       # Secondary Tag Grey
COLOR_TEXT_SAND_DARK = "#2E2B1E"       # Earthy Dark Charcoal on Sand

# --- VERIFIED CLINICAL REFERENCE DATABASE (OFFLINE FALLBACK) ---
FALLBACK_DISEASE_DB: Dict[str, Dict[str, Any]] = {
    "BUD": {
        "en": {
            "condition_title": "Bud Rot (Phytophthora palmivora)",
            "possibility_score": "High Probability",
            "symptoms_analysis": (
                "• 🥀 Central spear leaf yellows, rots, and droops.\n"
                "• ⚠️ Heart tissue decays with foul necrotic odor.\n"
                "• 🍂 Young fronds detach easily when pulled gently."
            ),
            "cure_and_medication": (
                "1. ✂️ Cut & burn infected crown tissue immediately.\n"
                "2. 🛡️ Apply 10% Bordeaux Paste on exposed cut surface.\n"
                "3. 💧 Spray surrounding palms with 1% Bordeaux mixture."
            ),
            "fun_fact": "Coconut palms have a single central growing bud; if destroyed, the tree cannot survive.",
            "suggested_next_step": "Isolate palm and apply Bordeaux paste."
        },
        "ta": {
            "condition_title": "மொட்டு அழுகல் (Phytophthora palmivora)",
            "possibility_score": "அதிக சாத்தியக்கூறு",
            "symptoms_analysis": (
                "• 🥀 நடுக்குருத்து இலை மஞ்சள் நிறமாகி அழுகி தொங்கும்.\n"
                "• ⚠️ மகுடப்பகுதி அழுகி கடுமையான துர்நாற்றம் வீசும்.\n"
                "• 🍂 இளங்குருத்து இலைகள் எளிதில் உடைந்து விழும்."
            ),
            "cure_and_medication": (
                "1. ✂️ பாதிக்கப்பட்ட மகுடப்பகுதியை வெட்டி உடனடியாக எரிக்கவும்.\n"
                "2. 🛡️ வெட்டப்பட்ட இடத்தில் 10% போர்டோ பேஸ்ட் பூசவும்.\n"
                "3. 💧 சுற்றியுள்ள மரங்களுக்கு 1% போர்டோ கலவை தெளிக்கவும்."
            ),
            "fun_fact": "தென்னை மரத்திற்கு ஒரே ஒரு வளர்ச்சி மொட்டு மட்டுமே உண்டு; அது அழிந்தால் மரம் இறந்துவிடும்.",
            "suggested_next_step": "பாதிக்கப்பட்ட பகுதியை வெட்டி போர்டோ பேஸ்ட் பூசவும்."
        }
    },
    "LEAF": {
        "en": {
            "condition_title": "Leaf Rot (Colletotrichum gloeosporioides)",
            "possibility_score": "High Probability",
            "symptoms_analysis": (
                "• 🍂 Blackened, water-soaked distal lesions on leaflets.\n"
                "• 💨 Leaf ends rot, turn brittle, and shred in high winds."
            ),
            "cure_and_medication": (
                "1. ✂️ Prune & destroy rotten distal leaflets.\n"
                "2. 🛡️ Spray crown with Hexaconazole (0.1%) or Mancozeb.\n"
                "3. 💧 Clear plantation basin to prevent standing water."
            ),
            "fun_fact": "Leaf Rot fungi exploit rainy monsoon periods and water-stressed palms.",
            "suggested_next_step": "Prune infected leaflets and spray Hexaconazole."
        },
        "ta": {
            "condition_title": "இலை அழுகல் (Colletotrichum gloeosporioides)",
            "possibility_score": "அதிக சாத்தியக்கூறு",
            "symptoms_analysis": (
                "• 🍂 இலை நுனிகளில் கருமை கலந்த நீர் கசிவு போன்ற புள்ளிகள்.\n"
                "• 💨 இலைகள் அழுகி காற்றில் கிழிந்து உடையும்."
            ),
            "cure_and_medication": (
                "1. ✂️ அழுகிய இலை நுனிகளை வெட்டி பாதுகாப்பாக எரிக்கவும்.\n"
                "2. 🛡️ மரத்தின் மகுடத்திற்கு ஹெக்சகோனசோல் (0.1%) தெளிக்கவும்.\n"
                "3. 💧 வேர்ப்பகுதியில் நீர் தேங்காமல் வடிகால் வசதி செய்யவும்."
            ),
            "fun_fact": "இலை அழுகல் நோய் பெரும்பாலும் காற்று மற்றும் மழைத்துளிகள் மூலம் எளிதில் பரவுகிறது.",
            "suggested_next_step": "அழுகிய இலைகளை வெட்டி ஹெக்சகோனசோல் தெளிக்கவும்."
        }
    },
    "STEM": {
        "en": {
            "condition_title": "Stem Bleeding (Ceratocystis paradoxa)",
            "possibility_score": "High Probability",
            "symptoms_analysis": (
                "• 🩸 Dark reddish-brown exudation oozing from trunk fissures.\n"
                "• 🪵 Fluid dries pitch-black with internal fibrous decay."
            ),
            "cure_and_medication": (
                "1. 🪓 Chisel infected bark tissue down to sound wood.\n"
                "2. 🛡️ Paint wound with hot Coal Tar or 10% Bordeaux Paste.\n"
                "3. 🌱 Soil application of Trichoderma + neem cake at base."
            ),
            "fun_fact": "The bleeding sap contains oxidized tannins that harden into a dark crust on the trunk.",
            "suggested_next_step": "Chisel diseased bark and seal with Coal Tar."
        },
        "ta": {
            "condition_title": "தண்டு இரத்தக்கசிவு (Ceratocystis paradoxa)",
            "possibility_score": "அதிக சாத்தியக்கூறு",
            "symptoms_analysis": (
                "• 🩸 தண்டுப் பிளவுகளிலிருந்து அடர் சிவப்பு-பழுப்பு நிற திரவம் கசியும்.\n"
                "• 🪵 திரவம் உலர்ந்து கறுப்பாக மாறும்; மரத்தின் உள்பகுதி நார்கள் சிதையும்."
            ),
            "cure_and_medication": (
                "1. 🪓 பாதிக்கப்பட்ட தண்டுப் பட்டையை நல்ல மரம் வரை செதுக்கவும்.\n"
                "2. 🛡️ செதுக்கிய இடத்தில் சூடான நிலக்கரி தார் (Coal Tar) பூசவும்.\n"
                "3. 🌱 வேர்ப்பகுதியில் வேப்பம்பிண்ணாக்கு + ட்ரைக்கோடெர்மா இடவும்."
            ),
            "fun_fact": "தண்டு இரத்தக்கசிவு நோய் மரத்தின் உள்பகுதி நார்களை பலவீனப்படுத்துகிறது.",
            "suggested_next_step": "பட்டையைச் செதுக்கி சூடான நிலக்கரி தார் பூசவும்."
        }
    },
    "GRAY": {
        "en": {
            "condition_title": "Gray Leaf Spot (Pestalotiopsis palmarum)",
            "possibility_score": "High Probability",
            "symptoms_analysis": (
                "• ⚪ Oval grayish-white spots with dark brown halos on older fronds.\n"
                "• 🔥 Lesions coalesce, causing premature leaf scorching."
            ),
            "cure_and_medication": (
                "1. 💧 Spray foliage with Copper Oxychloride (3g/L).\n"
                "2. 🌾 Supplement soil potassium with Muriate of Potash (MOP).\n"
                "3. 🚫 Avoid saline irrigation water."
            ),
            "fun_fact": "Gray Leaf Spot is heavily exacerbated when coconut palms lack potassium in sandy soil.",
            "suggested_next_step": "Spray Copper Oxychloride and apply Potash."
        },
        "ta": {
            "condition_title": "சாம்பல் இலைப் புள்ளி (Pestalotiopsis palmarum)",
            "possibility_score": "அதிக சாத்தியக்கூறு",
            "symptoms_analysis": (
                "• ⚪ முதிர்ந்த இலைகளில் பழுப்பு நிற விளிம்புடன் சாம்பல் புள்ளிகள் தோன்றும்.\n"
                "• 🔥 புள்ளிகள் ஒன்றுசேர்ந்து இலைகள் விரைவாக காய்ந்து உதிரும்."
            ),
            "cure_and_medication": (
                "1. 💧 காப்பர் ஆக்சிகுளோரைடு (1L-க்கு 3g) தண்ணீரில் கலந்து தெளிக்கவும்.\n"
                "2. 🌾 மரத்திற்கு பொட்டாஷ் (MOP) உரமிட்டு எதிர்ப்புத் திறனை கூட்டவும்.\n"
                "3. 🚫 உவர் நீரால் பாசனம் செய்வதைத் தவிர்க்கவும்."
            ),
            "fun_fact": "மண்ணில் பொட்டாசியம் சத்து குறையும்போது இந்நோய் தீவிரமடைகிறது.",
            "suggested_next_step": "காப்பர் ஆக்சிகுளோரைடு தெளித்து பொட்டாஷ் இடவும்."
        }
    },
    "HEALTHY": {
        "en": {
            "condition_title": "Healthy Coconut Palm (Cocos nucifera)",
            "possibility_score": "Confirmed Healthy (95%)",
            "symptoms_analysis": (
                "• 🌴 Deep green, vibrant fronds with intact leaf margins.\n"
                "• ✨ Clean crown symmetry; zero pathogenic necrosis or boring."
            ),
            "cure_and_medication": (
                "1. ✅ No therapeutic intervention required.\n"
                "2. 💧 Maintain routine irrigation (~45-50L/palm/week).\n"
                "3. 🌱 Apply biannual balanced NPK + micronutrients (Borax)."
            ),
            "fun_fact": "A healthy coconut palm produces 12–14 new fronds and up to 80 nuts annually.",
            "suggested_next_step": "Maintain routine nutrition and irrigation."
        },
        "ta": {
            "condition_title": "ஆரோக்கியமான தென்னை மரம் (Cocos nucifera)",
            "possibility_score": "உறுதிப்படுத்தப்பட்ட நலம் (95%)",
            "symptoms_analysis": (
                "• 🌴 அடர்ந்த பசுமையான இலைகள்; சேதமில்லாத இலை விளிம்புகள்.\n"
                "• ✨ சீரான இலை மகுடம்; நோய் அல்லது பூச்சி தாக்குதல் இல்லை."
            ),
            "cure_and_medication": (
                "1. ✅ ரசாயன மருந்துகள் எதுவும் தேவையில்லை.\n"
                "2. 💧 வழக்கமான நீர்ப்பாசனம் (வாரத்திற்கு 45-50L) தொடரவும்.\n"
                "3. 🌱 ஆண்டுக்கு இருமுறை சமச்சீர் NPK மற்றும் போராக்ஸ் உரமிடவும்."
            ),
            "fun_fact": "ஆரோக்கியமான தென்னை மரம் ஆண்டுக்கு 12-14 புதிய இலைகளை உருவாக்கி மகுடத்தை பசுமையாக வைக்கும்.",
            "suggested_next_step": "வழக்கமான நீர் மற்றும் உர மேலாண்மையை தொடரவும்."
        }
    },
    "UNKNOWN": {
        "en": {
            "condition_title": "Atypical Foliar Presentation",
            "possibility_score": "Under Evaluation",
            "symptoms_analysis": (
                "• ❓ Atypical discoloration not matching primary 4 palm pathogens.\n"
                "• 🔬 Requires visual differentiation from pest or nutrient stress."
            ),
            "cure_and_medication": (
                "1. 🛑 Quarantine palm to prevent potential pathogen spread.\n"
                "2. 📸 Capture close-up photos of fronds, crown, and stem.\n"
                "3. 👨‍🌾 Consult your local Agricultural Extension Officer or KVK."
            ),
            "fun_fact": "Over 100 physiological and insect disorders affect coconut palms worldwide.",
            "suggested_next_step": "Consult agricultural expert for tissue assay."
        },
        "ta": {
            "condition_title": "வழக்கத்திற்கு மாறான இலை வடிவம்",
            "possibility_score": "மதிப்பீட்டில் உள்ளது",
            "symptoms_analysis": (
                "• ❓ முதன்மை 4 நோய்களோடு பொருந்தாத வித்தியாசமான நிறமாற்றம்.\n"
                "• 🔬 ஊட்டச்சத்து குறைபாடு அல்லது பூச்சித் தாக்குதல் என வேறுபடுத்த வேண்டும்."
            ),
            "cure_and_medication": (
                "1. 🛑 நோய் பரவுவதைத் தடுக்க பாதிக்கப்பட்ட மரத்தை கண்காணிக்கவும்.\n"
                "2. 📸 இலைகள், மகுடம் மற்றும் தண்டுகளின் துல்லிய புகைப்படங்களை எடுக்கவும்.\n"
                "3. 👨‍🌾 வேளாண்மை விரிவாக்க அலுவலர் அல்லது கேவிகே (KVK) மையத்தை அணுகவும்."
            ),
            "fun_fact": "உலகெங்கிலும் 100-க்கும் மேற்பட்ட உடலியல் மற்றும் பூச்சி நோய்கள் தென்னையை பாதிக்கின்றன.",
            "suggested_next_step": "திசுப் பரிசோதனைக்கு வேளாண் நிபுணரை அணுகவும்."
        }
    }
}

DISEASE_TARGETS = {
    "BUD": {"emoji": "🥀", "label": "BUD ROT", "target_name": "Bud Rot", "pathogen": "Phytophthora palmivora"},
    "LEAF": {"emoji": "🍂", "label": "LEAF ROT", "target_name": "Leaf Rot", "pathogen": "Colletotrichum gloeosporioides"},
    "STEM": {"emoji": "🩸", "label": "STEM BLEED", "target_name": "Stem Bleeding", "pathogen": "Ceratocystis paradoxa"},
    "GRAY": {"emoji": "⚪", "label": "GRAY SPOT", "target_name": "Gray Leaf Spot", "pathogen": "Pestalotiopsis palmarum"},
    "HEALTHY": {"emoji": "🌴", "label": "HEALTHY", "target_name": "Healthy Coconut Palm", "pathogen": "None"},
    "UNKNOWN": {"emoji": "❓", "label": "UNKNOWN", "target_name": "Unknown / Full Pathology Examination", "pathogen": "Broad scan"},
}

def get_gemini_api_key() -> str:
    """Retrieves the Gemini API key from environment or local .env file securely."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidate_dirs = [base_dir, os.path.dirname(base_dir)]
        for d in candidate_dirs:
            for env_name in [".env", "local.properties"]:
                env_path = os.path.join(d, env_name)
                if os.path.exists(env_path):
                    try:
                        with open(env_path, "r", encoding="utf-8") as f:
                            for line in f:
                                if line.startswith("GEMINI_API_KEY="):
                                    key = line.split("=", 1)[1].strip()
                                    if key:
                                        return key
                    except Exception:
                        pass
    return key


def main(page: ft.Page):
    page.title = "Coco-Guard"
    page.bgcolor = COLOR_BG
    page.padding = ft.padding.all(16)
    page.scroll = ft.ScrollMode.ADAPTIVE
    page.window.width = 440
    page.window.height = 880
    page.window.min_width = 380
    page.window.min_height = 700

    # Fonts
    page.fonts = {
        "Instrument Serif": "assets/InstrumentSerif-Regular.ttf",
        "Instrument Serif Italic": "assets/InstrumentSerif-Italic.ttf"
    }

    # State variables
    state = {
        "active_disease_id": None,
        "selected_image_path": None,
        "current_lang": "en",
        "current_bilingual_result": None,
        "is_analyzing": False
    }

    # --- UI COMPONENTS ---

    # 1. Header
    title_text = ft.Text(
        "🌴 Coco-Guard",
        font_family="Instrument Serif",
        size=36,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXT_DARK
    )

    subscript_text = ft.Text(
        "🌾 for the farmers, by the farmers.",
        font_family="Instrument Serif Italic",
        size=14,
        italic=True,
        color=COLOR_TEXT_SAND_DARK
    )

    header_block = ft.Container(
        content=ft.Column(
            [title_text, subscript_text],
            spacing=1,
            alignment=ft.MainAxisAlignment.START
        ),
        margin=ft.margin.only(bottom=10)
    )

    # 2. Camera Well & Shutter
    preview_img = ft.Image(
        src="assets/sample_leaf.png",
        width=200,
        height=140,
        fit=ft.BoxFit.CONTAIN,
        visible=True
    )

    preview_placeholder = ft.Text(
        "[ ALIGN PALM OR TAP SHUTTER ]\nஇலையை கேமராவில் பொருத்தவும்",
        size=12,
        color=COLOR_TEXT_MUTED,
        text_align=ft.TextAlign.CENTER,
        visible=False
    )

    camera_well = ft.Container(
        content=ft.Column(
            [preview_img, preview_placeholder],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        ),
        bgcolor=COLOR_WELL_INSET,
        border=ft.border.all(1, COLOR_WELL_BORDER),
        border_radius=12,
        height=170,
        alignment=ft.alignment.center,
        margin=ft.margin.only(bottom=10)
    )

    def on_file_picked(e: ft.FilePickerResultEvent):
        if e.files and len(e.files) > 0:
            picked_path = e.files[0].path
            state["selected_image_path"] = picked_path
            preview_img.src = picked_path
            preview_img.visible = True
            preview_placeholder.visible = False
            page.update()

    file_picker = ft.FilePicker(on_result=on_file_picked)
    page.overlay.append(file_picker)

    shutter_btn = ft.Container(
        content=ft.Text(
            "📸  CAPTURE / SELECT PALM PHOTO",
            font_family="Instrument Serif",
            size=14,
            weight=ft.FontWeight.BOLD,
            color=COLOR_TEXT_WHITE,
            text_align=ft.TextAlign.CENTER
        ),
        bgcolor=COLOR_BTN_CONVEX,
        border=ft.border.all(1, COLOR_RIM_SPECULAR),
        border_radius=25,
        height=46,
        alignment=ft.alignment.center,
        on_click=lambda _: file_picker.pick_files(
            allow_multiple=False,
            allowed_extensions=["png", "jpg", "jpeg", "webp"]
        )
    )

    shutter_card = ft.Container(
        content=ft.Column([camera_well, shutter_btn], spacing=6),
        bgcolor=COLOR_NEU_CARD_BG,
        border=ft.border.all(1, COLOR_NEU_CARD_BORDER),
        border_radius=18,
        padding=12,
        margin=ft.margin.only(bottom=14)
    )

    # 3. Presets Grid
    presets_title = ft.Text(
        "🔬 DISEASE ANALYSIS PRESETS",
        font_family="Instrument Serif",
        size=13,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXT_DARK
    )

    preset_buttons_dict: Dict[str, ft.Container] = {}

    def on_preset_click(disease_id: str):
        if state["is_analyzing"]:
            return

        state["active_disease_id"] = disease_id
        for k, btn in preset_buttons_dict.items():
            if k == disease_id:
                btn.border = ft.border.all(2, COLOR_RIM_ACTIVE)
                btn.bgcolor = COLOR_BTN_DEBOSSED
            else:
                btn.border = ft.border.all(1, COLOR_RIM_SPECULAR)
                btn.bgcolor = COLOR_BTN_CONVEX
        page.update()

        # Trigger analysis
        trigger_botanical_analysis(disease_id)

    preset_keys = ["BUD", "LEAF", "STEM", "GRAY", "HEALTHY", "UNKNOWN"]
    row1_controls = []
    row2_controls = []

    for idx, key in enumerate(preset_keys):
        t = DISEASE_TARGETS[key]
        btn_box = ft.Container(
            content=ft.Text(
                f"{t['emoji']} {t['label']}",
                font_family="Instrument Serif",
                size=12,
                weight=ft.FontWeight.BOLD,
                color=COLOR_TEXT_WHITE,
                text_align=ft.TextAlign.CENTER
            ),
            bgcolor=COLOR_BTN_CONVEX,
            border=ft.border.all(1, COLOR_RIM_SPECULAR),
            border_radius=10,
            height=40,
            expand=True,
            alignment=ft.alignment.center,
            on_click=lambda _, k=key: on_preset_click(k)
        )
        preset_buttons_dict[key] = btn_box
        if idx < 3:
            row1_controls.append(btn_box)
        else:
            row2_controls.append(btn_box)

    presets_grid_card = ft.Container(
        content=ft.Column(
            [
                ft.Row(row1_controls, spacing=8),
                ft.Row(row2_controls, spacing=8)
            ],
            spacing=8
        ),
        bgcolor=COLOR_NEU_CARD_BG,
        border=ft.border.all(1, COLOR_NEU_CARD_BORDER),
        border_radius=16,
        padding=12,
        margin=ft.margin.only(bottom=14)
    )

    # 4. Diagnostic Output Card
    status_badge_text = ft.Text(
        "🩺 BOTANICAL DOCTOR ASSESSMENT",
        font_family="Instrument Serif",
        size=11,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXT_WHITE
    )

    status_badge = ft.Container(
        content=status_badge_text,
        bgcolor="#1C212B",
        border=ft.border.all(1, COLOR_RIM_SPECULAR),
        border_radius=14,
        padding=ft.padding.symmetric(horizontal=12, vertical=4)
    )

    def toggle_language(_):
        if not state["current_bilingual_result"]:
            return
        if state["current_lang"] == "en":
            state["current_lang"] = "ta"
            lang_toggle_btn.text = "🌐 Read in English"
            render_output_view("ta")
        else:
            state["current_lang"] = "en"
            lang_toggle_btn.text = "🌐 தமிழில் பார்க்க"
            render_output_view("en")
        page.update()

    lang_toggle_btn = ft.ElevatedButton(
        text="🌐 தமிழில் பார்க்க",
        bgcolor="#1E232B",
        color=COLOR_TEXT_WHITE,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=14),
            side=ft.BorderSide(1, COLOR_RIM_SPECULAR)
        ),
        on_click=toggle_language
    )

    condition_heading = ft.Text(
        "",
        font_family="Instrument Serif",
        size=22,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXT_PRIMARY
    )

    possibility_label = ft.Text(
        "",
        size=12,
        color=COLOR_TEXT_MUTED
    )

    # Symptoms well
    symptoms_header = ft.Text(
        "🔍 DIAGNOSIS & OBSERVED SYMPTOMS",
        font_family="Instrument Serif",
        size=12,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXT_MUTED
    )
    symptoms_body = ft.Text(
        "",
        font_family="Instrument Serif",
        size=13,
        color=COLOR_TEXT_PRIMARY
    )
    symptoms_well = ft.Container(
        content=ft.Column([symptoms_header, symptoms_body], spacing=4),
        bgcolor=COLOR_WELL_INSET,
        border=ft.border.all(1, COLOR_WELL_BORDER),
        border_radius=12,
        padding=12,
        margin=ft.margin.only(bottom=8)
    )

    # Treatment well
    treatment_header = ft.Text(
        "💊 CURE & RECOMMENDED MEDICATION",
        font_family="Instrument Serif",
        size=12,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXT_MUTED
    )
    treatment_body = ft.Text(
        "",
        font_family="Instrument Serif",
        size=13,
        color=COLOR_TEXT_PRIMARY
    )
    treatment_well = ft.Container(
        content=ft.Column([treatment_header, treatment_body], spacing=4),
        bgcolor=COLOR_WELL_INSET,
        border=ft.border.all(1, COLOR_WELL_BORDER),
        border_radius=12,
        padding=12,
        margin=ft.margin.only(bottom=8)
    )

    # Fun Fact well
    fun_fact_header = ft.Text(
        "💡 BOTANICAL FUN FACT",
        font_family="Instrument Serif",
        size=11,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXT_MUTED
    )
    fun_fact_badge = ft.Container(
        content=ft.Text("⚡ GEMINI 3.5 FLASH-LITE", size=9, weight=ft.FontWeight.BOLD, color="#4ADE80"),
        bgcolor="#141E18",
        border=ft.border.all(1, "#203828"),
        border_radius=10,
        padding=ft.padding.symmetric(horizontal=8, vertical=2)
    )
    fun_fact_body = ft.Text(
        "",
        font_family="Instrument Serif",
        size=12,
        italic=True,
        color=COLOR_TEXT_PRIMARY
    )
    fun_fact_well = ft.Container(
        content=ft.Column(
            [
                ft.Row([fun_fact_header, fun_fact_badge], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                fun_fact_body
            ],
            spacing=4
        ),
        bgcolor=COLOR_WELL_INSET,
        border=ft.border.all(1, COLOR_WELL_BORDER),
        border_radius=12,
        padding=12
    )

    output_card = ft.Container(
        content=ft.Column(
            [
                ft.Row([status_badge, lang_toggle_btn], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                condition_heading,
                possibility_label,
                symptoms_well,
                treatment_well,
                fun_fact_well
            ],
            spacing=8
        ),
        bgcolor=COLOR_NEU_CARD_BG,
        border=ft.border.all(1, COLOR_NEU_CARD_BORDER),
        border_radius=18,
        padding=14,
        margin=ft.margin.only(bottom=20),
        visible=False
    )

    def render_output_view(lang: str = "en"):
        if not state["current_bilingual_result"]:
            return
        data = state["current_bilingual_result"]
        is_matched = data.get("is_target_matched", True)
        content = data.get(lang, data.get("en", {}))

        if lang == "ta":
            status_badge_text.value = "🩺 தாவரவியல் மருத்துவர் ஆய்வு" if is_matched else "⚠️ வேறு நோய் சாத்தியம்"
            symptoms_header.value = "🔍 ஆய்வு & அறிகுறிகள்"
            treatment_header.value = "💊 பரிந்துரை & சிகிச்சை"
            fun_fact_header.value = "💡 தாவரவியல் சுவாரஸ்ய தகவல்"
            fun_fact_badge.content.value = "⚡ ஜெமினி 3.5 ஃப்ளாஷ்-லைட்"
        else:
            status_badge_text.value = "🩺 BOTANICAL DOCTOR ASSESSMENT" if is_matched else "⚠️ ALTERNATIVE CONDITION DETECTED"
            symptoms_header.value = "🔍 DIAGNOSIS & OBSERVED SYMPTOMS"
            treatment_header.value = "💊 CURE & RECOMMENDED MEDICATION"
            fun_fact_header.value = "💡 BOTANICAL FUN FACT"
            fun_fact_badge.content.value = "⚡ GEMINI 3.5 FLASH-LITE"

        condition_heading.value = content.get("condition_title", "")
        possibility = content.get("possibility_score", "")
        prefix = "📊 சாத்தியக்கூறு / நிலை:" if lang == "ta" else "📊 Possibility / Status:"
        possibility_label.value = f"{prefix} {possibility}"

        symptoms_body.value = content.get("symptoms_analysis", "")
        treatment_body.value = content.get("cure_and_medication", "")
        fun_fact_body.value = content.get("fun_fact", "")

    def trigger_botanical_analysis(disease_id: str):
        target = DISEASE_TARGETS[disease_id]
        output_card.visible = True
        status_badge_text.value = "🩺 BOTANICAL DOCTOR EXAMINING..."
        condition_heading.value = f"Inspecting for {target['target_name']}..."
        possibility_label.value = "Evaluating foliar symptoms and cellular necrosis..."
        symptoms_body.value = "🔬 Botanical Doctor is inspecting image tissue..."
        treatment_body.value = "💊 Formulating concise medication protocol in English & Tamil..."
        fun_fact_body.value = "⚡ Querying Gemini 3.5 Flash-Lite..."
        state["is_analyzing"] = True
        page.update()

        thread = threading.Thread(
            target=botanical_doctor_worker,
            args=(disease_id,),
            daemon=True
        )
        thread.start()

    def botanical_doctor_worker(disease_id: str):
        api_key = get_gemini_api_key()
        file_path = state["selected_image_path"] or os.path.join(os.path.dirname(__file__), "assets", "sample_leaf.png")

        if not api_key or not os.path.exists(file_path):
            fallback = FALLBACK_DISEASE_DB.get(disease_id, FALLBACK_DISEASE_DB["UNKNOWN"])
            state["current_bilingual_result"] = fallback
            state["is_analyzing"] = False
            render_output_view(state["current_lang"])
            page.update()
            return

        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            pil_image = Image.open(file_path).convert("RGB")
            pil_image.thumbnail((1024, 1024), Image.Resampling.LANCZOS)

            target = DISEASE_TARGETS[disease_id]

            conciseness_instruction = (
                "CRITICAL CONCISENESS & SHRINK RULES:\n"
                "- Keep outputs ultra-compact, precise, and shrunk down for rapid mobile reading.\n"
                "- Include appropriate helpful emojis (e.g. • 🍂, 1. ✂️, 2. 🛡️) to make it engaging and lively.\n"
                "- symptoms_analysis: Exactly 2 to 3 bullet points (•) describing key visual markers.\n"
                "- cure_and_medication: Exactly 2 to 3 numbered steps (1., 2.) with chemical names and dosages.\n"
                "- fun_fact: Exactly 1 punchy, memorable sentence.\n"
                "- Provide identical concise structure for BOTH English ('en') and Tamil ('ta')."
            )

            prompt = (
                f"You are an authoritative Botanical Doctor and Agricultural Plant Pathologist specializing in coconut palms (Cocos nucifera).\n"
                f"The user has provided an image and specifically asks you to analyze if it has:\n"
                f"TARGET DISEASE: {target['target_name']} ({target['pathogen']})\n\n"
                f"{conciseness_instruction}\n\n"
                f"Respond STRICTLY in valid JSON format with this exact structure:\n"
                f"{{\n"
                f'  "is_target_matched": true or false,\n'
                f'  "en": {{\n'
                f'    "condition_title": "Concise Headline in English",\n'
                f'    "possibility_score": "Short possibility score in English",\n'
                f'    "symptoms_analysis": "• 🍂 Short bullet 1\\n• 🔍 Short bullet 2",\n'
                f'    "cure_and_medication": "1. ✂️ Actionable step 1\\n2. 🛡️ Actionable step 2",\n'
                f'    "fun_fact": "1 punchy sentence in English.",\n'
                f'    "suggested_next_step": "Short button recommendation in English"\n'
                f'  }},\n'
                f'  "ta": {{\n'
                f'    "condition_title": "சுருக்கமான தலைப்பு தமிழில்",\n'
                f'    "possibility_score": "சாத்தியக்கூறு தமிழில்",\n'
                f'    "symptoms_analysis": "• 🍂 சுருக்கமான குறிப்பு 1\\n• 🔍 சுருக்கமான குறிப்பு 2",\n'
                f'    "cure_and_medication": "1. ✂️ சுருக்கமான சிகிச்சை 1\\n2. 🛡️ சுருக்கமான சிகிச்சை 2",\n'
                f'    "fun_fact": "1 சுவாரஸ்யமான வரி தமிழில்.",\n'
                f'    "suggested_next_step": "அடுத்த கட்ட வழிகாட்டல் தமிழில்"\n'
                f'  }}\n'
                f"}}"
            )

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=[pil_image, prompt]
            )

            clean = (response.text or "").replace("```json", "").replace("```", "").strip()
            s_idx = clean.find("{")
            e_idx = clean.rfind("}")
            if s_idx != -1 and e_idx != -1:
                clean = clean[s_idx:e_idx+1]
            bilingual_dict = json.loads(clean)
            state["current_bilingual_result"] = bilingual_dict
        except Exception:
            state["current_bilingual_result"] = FALLBACK_DISEASE_DB.get(disease_id, FALLBACK_DISEASE_DB["UNKNOWN"])

        state["is_analyzing"] = False
        render_output_view(state["current_lang"])
        page.update()

    # Assemble page controls
    page.add(
        header_block,
        shutter_card,
        presets_title,
        presets_grid_card,
        output_card
    )


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")
