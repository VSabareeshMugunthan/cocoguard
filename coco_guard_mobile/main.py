"""
Coco-Guard: Mobile-First Coconut Foliar Pathology Diagnostic Suite (Flet Edition)
Compiled for Android APK release via Flet & Flutter Engine.
Adheres strictly to Soft UI Evolution + Neumorphism Blend, #D2C68E warm sand canvas,
Instrument Serif typography, 100% monochrome UI surfaces, and Gemini 3.5 Flash-Lite.
"""

import asyncio
import io
import os
from typing import Dict, Any
from PIL import Image, ImageOps
import flet as ft
import flet_secure_storage as fss

from two_answers import PRIVACY_EN, PRIVACY_TA, examine

KEY_NAME = "gemini_api_key"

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
            "possibility_score": "Guide entry",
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
            "possibility_score": "கையேடு தகவல்",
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
            "possibility_score": "Guide entry",
            "symptoms_analysis": (
                "• 🍂 Blackened, water-soaked distal lesions on leaflets.\n"
                "• 💨 Leaf ends rot, turn brittle, and shred in high winds."
            ),
            "cure_and_medication": (
                "1. ✂️ Cut away rotten parts of the spear leaf and the two leaves next to it.\n"
                "2. 🛡️ Pour Hexaconazole 2 ml or Mancozeb 3 g in 300 ml water at the spindle leaf base (per palm).\n"
                "3. 💧 Clear plantation basin to prevent standing water."
            ),
            "fun_fact": "Leaf Rot fungi exploit rainy monsoon periods and water-stressed palms.",
            "suggested_next_step": "Remove rotten parts, then treat the spindle leaf base."
        },
        "ta": {
            "condition_title": "இலை அழுகல் (Colletotrichum gloeosporioides)",
            "possibility_score": "கையேடு தகவல்",
            "symptoms_analysis": (
                "• 🍂 இலை நுனிகளில் கருமை கலந்த நீர் கசிவு போன்ற புள்ளிகள்.\n"
                "• 💨 இலைகள் அழுகி காற்றில் கிழிந்து உடையும்."
            ),
            "cure_and_medication": (
                "1. ✂️ குருத்து இலை மற்றும் அருகிலுள்ள இரண்டு இலைகளின் அழுகிய பகுதிகளை வெட்டி அகற்றவும்.\n"
                "2. 🛡️ ஹெக்சகோனசோல் 2 மி.லி அல்லது மேன்கோசெப் 3 கிராம், 300 மி.லி தண்ணீரில் கலந்து குருத்து இலையின் அடியில் ஊற்றவும் (ஒரு மரத்திற்கு).\n"
                "3. 💧 வேர்ப்பகுதியில் நீர் தேங்காமல் வடிகால் வசதி செய்யவும்."
            ),
            "fun_fact": "இலை அழுகல் நோய் பெரும்பாலும் காற்று மற்றும் மழைத்துளிகள் மூலம் எளிதில் பரவுகிறது.",
            "suggested_next_step": "அழுகிய பகுதிகளை அகற்றி, குருத்து இலையின் அடியில் மருந்து ஊற்றவும்."
        }
    },
    "STEM": {
        "en": {
            "condition_title": "Stem Bleeding (Ceratocystis paradoxa)",
            "possibility_score": "Guide entry",
            "symptoms_analysis": (
                "• 🩸 Dark reddish-brown exudation oozing from trunk fissures.\n"
                "• 🪵 Fluid dries pitch-black with internal fibrous decay."
            ),
            "cure_and_medication": (
                "1. 🪓 Chisel out all infected bark tissue and burn the pieces.\n"
                "2. 🛡️ Paint the wound with Bordeaux paste. Apply coal tar over it 1-2 days later.\n"
                "3. 🌱 Soil application of Trichoderma + neem cake at base."
            ),
            "fun_fact": "The bleeding sap contains oxidized tannins that harden into a dark crust on the trunk.",
            "suggested_next_step": "Chisel diseased bark, apply Bordeaux paste, then coal tar after 1-2 days."
        },
        "ta": {
            "condition_title": "தண்டு இரத்தக்கசிவு (Ceratocystis paradoxa)",
            "possibility_score": "கையேடு தகவல்",
            "symptoms_analysis": (
                "• 🩸 தண்டுப் பிளவுகளிலிருந்து அடர் சிவப்பு-பழுப்பு நிற திரவம் கசியும்.\n"
                "• 🪵 திரவம் உலர்ந்து கறுப்பாக மாறும்; மரத்தின் உள்பகுதி நார்கள் சிதையும்."
            ),
            "cure_and_medication": (
                "1. 🪓 பாதிக்கப்பட்ட பட்டைப் பகுதியை முழுவதும் செதுக்கி எடுத்து எரிக்கவும்.\n"
                "2. 🛡️ செதுக்கிய இடத்தில் போர்டோ பசை பூசவும். 1-2 நாட்களுக்குப் பிறகு அதன் மேல் நிலக்கரி தார் (Coal Tar) பூசவும்.\n"
                "3. 🌱 வேர்ப்பகுதியில் வேப்பம்பிண்ணாக்கு + ட்ரைக்கோடெர்மா இடவும்."
            ),
            "fun_fact": "தண்டு இரத்தக்கசிவு நோய் மரத்தின் உள்பகுதி நார்களை பலவீனப்படுத்துகிறது.",
            "suggested_next_step": "பட்டையைச் செதுக்கி போர்டோ பசை பூசவும்; 1-2 நாட்களுக்குப் பிறகு நிலக்கரி தார் பூசவும்."
        }
    },
    "GRAY": {
        "en": {
            "condition_title": "Gray Leaf Spot (Pestalotiopsis palmarum)",
            "possibility_score": "Guide entry",
            "symptoms_analysis": (
                "• ⚪ Oval grayish-white spots with dark brown halos on older fronds.\n"
                "• 🔥 Lesions coalesce, causing premature leaf scorching."
            ),
            "cure_and_medication": (
                "1. 💧 Spray foliage with Copper Oxychloride (3 g per litre of water).\n"
                "2. 🌾 Supplement soil potassium with Muriate of Potash (MOP).\n"
                "3. 🚫 Avoid saline irrigation water."
            ),
            "fun_fact": "Gray Leaf Spot is heavily exacerbated when coconut palms lack potassium in sandy soil.",
            "suggested_next_step": "Spray Copper Oxychloride and apply Potash."
        },
        "ta": {
            "condition_title": "சாம்பல் இலைப் புள்ளி (Pestalotiopsis palmarum)",
            "possibility_score": "கையேடு தகவல்",
            "symptoms_analysis": (
                "• ⚪ முதிர்ந்த இலைகளில் பழுப்பு நிற விளிம்புடன் சாம்பல் புள்ளிகள் தோன்றும்.\n"
                "• 🔥 புள்ளிகள் ஒன்றுசேர்ந்து இலைகள் விரைவாக காய்ந்து உதிரும்."
            ),
            "cure_and_medication": (
                "1. 💧 காப்பர் ஆக்சிகுளோரைடு (ஒரு லிட்டர் தண்ணீருக்கு 3 கிராம்) கலந்து இலைகளில் தெளிக்கவும்.\n"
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
            "possibility_score": "Guide entry",
            "symptoms_analysis": (
                "• 🌴 Deep green, vibrant fronds with intact leaf margins.\n"
                "• ✨ Clean crown symmetry; zero pathogenic necrosis or boring."
            ),
            "cure_and_medication": (
                "1. ✅ No therapeutic intervention required.\n"
                "2. 💧 Maintain routine irrigation (about 45-50 litres per palm per week).\n"
                "3. 🌱 Apply biannual balanced NPK + micronutrients (Borax)."
            ),
            "fun_fact": "A healthy coconut palm produces 12–14 new fronds and up to 80 nuts annually.",
            "suggested_next_step": "Maintain routine nutrition and irrigation."
        },
        "ta": {
            "condition_title": "ஆரோக்கியமான தென்னை மரம் (Cocos nucifera)",
            "possibility_score": "கையேடு தகவல்",
            "symptoms_analysis": (
                "• 🌴 அடர்ந்த பசுமையான இலைகள்; சேதமில்லாத இலை விளிம்புகள்.\n"
                "• ✨ சீரான இலை மகுடம்; நோய் அல்லது பூச்சி தாக்குதல் இல்லை."
            ),
            "cure_and_medication": (
                "1. ✅ ரசாயன மருந்துகள் எதுவும் தேவையில்லை.\n"
                "2. 💧 வழக்கமான நீர்ப்பாசனம் (ஒரு மரத்திற்கு வாரம் சுமார் 45-50 லிட்டர்) தொடரவும்.\n"
                "3. 🌱 ஆண்டுக்கு இருமுறை சமச்சீர் NPK மற்றும் போராக்ஸ் உரமிடவும்."
            ),
            "fun_fact": "ஆரோக்கியமான தென்னை மரம் ஆண்டுக்கு 12-14 புதிய இலைகளை உருவாக்கி மகுடத்தை பசுமையாக வைக்கும்.",
            "suggested_next_step": "வழக்கமான நீர் மற்றும் உர மேலாண்மையை தொடரவும்."
        }
    },
    "UNKNOWN": {
        "en": {
            "condition_title": "Atypical Foliar Presentation",
            "possibility_score": "Guide entry",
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
            "possibility_score": "கையேடு தகவல்",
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

def saved_key_path() -> str:
    """Plain file used by earlier versions. New keys go to encrypted storage instead."""
    folder = os.environ.get("FLET_APP_STORAGE_DATA") or os.path.join(os.path.expanduser("~"), ".coco_guard")
    return os.path.join(folder, "gemini_key.txt")


def take_old_key() -> str:
    """Key that an earlier version left in a plain file, if any."""
    try:
        with open(saved_key_path(), "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def delete_old_key_file() -> None:
    try:
        os.remove(saved_key_path())
    except OSError:
        pass


def prepare_photo(data: bytes) -> bytes:
    """Turns a picked photo upright and shrinks it for the preview and the AI check."""
    with Image.open(io.BytesIO(data)) as img:
        upright = ImageOps.exif_transpose(img).convert("RGB")
    upright.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    upright.save(out, "JPEG", quality=90)
    return out.getvalue()


def reference_result(disease_id: str, note_en: str, note_ta: str) -> Dict[str, Any]:
    """Stored guide entry, labelled so nobody mistakes it for a diagnosis of their photo."""
    entry = FALLBACK_DISEASE_DB.get(disease_id, FALLBACK_DISEASE_DB["UNKNOWN"])
    return {
        "is_reference": True,
        "en": {**entry["en"], "possibility_score": note_en},
        "ta": {**entry["ta"], "possibility_score": note_ta},
    }


def get_gemini_api_key() -> str:
    """Developer key from the environment or a local .env file."""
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
    page.padding = ft.Padding.all(16)
    page.scroll = ft.ScrollMode.ADAPTIVE
    page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    if not page.web and page.platform in (ft.PagePlatform.WINDOWS, ft.PagePlatform.MACOS, ft.PagePlatform.LINUX):
        page.window.width = 440
        page.window.height = 880
        page.window.min_width = 380
        page.window.min_height = 700

    # Fonts
    page.fonts = {
        "Instrument Serif": "InstrumentSerif-Regular.ttf",
        "Instrument Serif Italic": "InstrumentSerif-Italic.ttf"
    }

    # State variables
    state = {
        "active_disease_id": None,
        "photo_bytes": None,
        "api_key": "",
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
        margin=ft.Margin.only(bottom=10)
    )

    # 2. Camera Well & Shutter
    preview_img = ft.Image(
        src="sample_leaf.png",
        width=200,
        height=115,
        fit=ft.BoxFit.CONTAIN,
        visible=True
    )

    preview_placeholder = ft.Text(
        "Sample leaf. Choose your own photo below.\nமாதிரி இலை. உங்கள் படத்தைத் தேர்வு செய்யவும்.",
        size=12,
        color=COLOR_TEXT_MUTED,
        text_align=ft.TextAlign.CENTER
    )

    camera_well = ft.Container(
        content=ft.Column(
            [preview_img, preview_placeholder],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        ),
        bgcolor=COLOR_WELL_INSET,
        border=ft.Border.all(1, COLOR_WELL_BORDER),
        border_radius=12,
        height=170,
        alignment=ft.Alignment.CENTER,
        margin=ft.Margin.only(bottom=10)
    )

    file_picker = ft.FilePicker()

    async def choose_photo(_):
        files = await file_picker.pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.IMAGE,
            with_data=True
        )
        if not files:
            return
        try:
            data = files[0].bytes
            if not data:
                with open(files[0].path, "rb") as f:
                    data = f.read()
            photo = prepare_photo(data)
        except Exception:
            page.show_dialog(ft.SnackBar(ft.Text(
                "This photo could not be opened. Please choose a JPG or PNG.\n"
                "இந்தப் படத்தைத் திறக்க முடியவில்லை. JPG அல்லது PNG படத்தைத் தேர்வு செய்யவும்."
            )))
            return
        state["photo_bytes"] = photo
        preview_img.src = photo
        preview_img.height = 150
        preview_placeholder.visible = False
        page.update()

    shutter_btn = ft.Container(
        content=ft.Text(
            "📸  SELECT PALM PHOTO",
            font_family="Instrument Serif",
            size=14,
            weight=ft.FontWeight.BOLD,
            color=COLOR_TEXT_WHITE,
            text_align=ft.TextAlign.CENTER
        ),
        bgcolor=COLOR_BTN_CONVEX,
        border=ft.Border.all(1, COLOR_RIM_SPECULAR),
        border_radius=25,
        height=46,
        alignment=ft.Alignment.CENTER,
        on_click=choose_photo
    )

    shutter_card = ft.Container(
        content=ft.Column([camera_well, shutter_btn], spacing=6),
        bgcolor=COLOR_NEU_CARD_BG,
        border=ft.Border.all(1, COLOR_NEU_CARD_BORDER),
        border_radius=18,
        padding=12,
        margin=ft.Margin.only(bottom=14)
    )

    # AI key: each person uses their own, encrypted by the phone and kept only on it
    key_store = fss.SecureStorage()
    key_field = ft.TextField(label="Gemini API key", password=True, can_reveal_password=True)

    def current_key() -> str:
        return state["api_key"] or get_gemini_api_key()

    def refresh_key_button():
        key_btn.content = "🔑 AI photo check: ON" if current_key() else "🔑 Turn on AI photo check"

    async def store_key(key: str) -> bool:
        """Saves or removes the key. True only if the phone confirms it."""
        try:
            if key:
                await asyncio.wait_for(key_store.set(KEY_NAME, key), 15)
            else:
                await asyncio.wait_for(key_store.remove(KEY_NAME), 15)
            return (await asyncio.wait_for(key_store.get(KEY_NAME), 15) or "") == key
        except Exception as err:
            print(f"Secure storage failed: {type(err).__name__}")
            return False

    async def load_key():
        old = take_old_key()
        if old:
            state["api_key"] = old
            if await store_key(old):
                delete_old_key_file()
        else:
            try:
                state["api_key"] = await asyncio.wait_for(key_store.get(KEY_NAME), 15) or ""
            except Exception as err:
                print(f"Secure storage failed: {type(err).__name__}")
        refresh_key_button()
        page.update()

    async def save_key(_):
        key = (key_field.value or "").strip()
        key_field.value = ""
        page.pop_dialog()
        state["api_key"] = key
        refresh_key_button()
        page.update()
        stored = await store_key(key)
        if stored or not key:
            delete_old_key_file()
        if not stored:
            page.show_dialog(ft.SnackBar(ft.Text(
                ("The key works now, but this device could not save it safely. Enter it again next time.\n"
                 "Key இப்போது வேலை செய்யும். ஆனால் பாதுகாப்பாகச் சேமிக்க முடியவில்லை; அடுத்த முறை மீண்டும் உள்ளிடவும்.")
                if key else
                ("The saved key could not be removed. Please try again.\n"
                 "சேமித்த Key-ஐ நீக்க முடியவில்லை. மீண்டும் முயற்சிக்கவும்.")
            )))

    key_dialog = ft.AlertDialog(
        title=ft.Text("AI photo check"),
        content=ft.Column(
            [
                ft.Text(
                    "Paste your own Gemini key from aistudio.google.com. It is encrypted and stays on this device. "
                    "Save an empty box to remove it.",
                    size=13
                ),
                ft.Text(PRIVACY_EN, size=13),
                ft.Text(PRIVACY_TA, size=13),
                key_field
            ],
            tight=True
        ),
        scrollable=True,
        actions=[
            ft.TextButton("Cancel", on_click=lambda _: page.pop_dialog()),
            ft.TextButton("Save", on_click=save_key)
        ]
    )
    key_btn = ft.TextButton(
        "",
        style=ft.ButtonStyle(color=COLOR_TEXT_MUTED),
        on_click=lambda _: page.show_dialog(key_dialog)
    )
    refresh_key_button()
    shutter_card.content.controls.append(ft.Row([key_btn], alignment=ft.MainAxisAlignment.CENTER))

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
                btn.border = ft.Border.all(2, COLOR_RIM_ACTIVE)
                btn.bgcolor = COLOR_BTN_DEBOSSED
            else:
                btn.border = ft.Border.all(1, COLOR_RIM_SPECULAR)
                btn.bgcolor = COLOR_BTN_CONVEX
        page.update()

        if current_key() and not state["photo_bytes"]:
            page.show_dialog(ft.SnackBar(ft.Text(
                "Choose a palm photo first.\nமுதலில் தென்னை மரத்தின் படத்தைத் தேர்வு செய்யவும்."
            )))
            return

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
            border=ft.Border.all(1, COLOR_RIM_SPECULAR),
            border_radius=10,
            height=40,
            expand=True,
            alignment=ft.Alignment.CENTER,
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
        border=ft.Border.all(1, COLOR_NEU_CARD_BORDER),
        border_radius=16,
        padding=12,
        margin=ft.Margin.only(bottom=14)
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
        border=ft.Border.all(1, COLOR_RIM_SPECULAR),
        border_radius=14,
        padding=ft.Padding.symmetric(horizontal=12, vertical=4)
    )

    def toggle_language(_):
        if not state["current_bilingual_result"]:
            return
        if state["current_lang"] == "en":
            state["current_lang"] = "ta"
            lang_toggle_btn.content = "🌐 Read in English"
            render_output_view("ta")
        else:
            state["current_lang"] = "en"
            lang_toggle_btn.content = "🌐 தமிழில் பார்க்க"
            render_output_view("en")
        page.update()

    lang_toggle_btn = ft.Button(
        content="🌐 தமிழில் பார்க்க",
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
        border=ft.Border.all(1, COLOR_WELL_BORDER),
        border_radius=12,
        padding=12,
        margin=ft.Margin.only(bottom=8)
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
        border=ft.Border.all(1, COLOR_WELL_BORDER),
        border_radius=12,
        padding=12,
        margin=ft.Margin.only(bottom=8)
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
        border=ft.Border.all(1, "#203828"),
        border_radius=10,
        padding=ft.Padding.symmetric(horizontal=8, vertical=2)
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
        border=ft.Border.all(1, COLOR_WELL_BORDER),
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
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH
        ),
        bgcolor=COLOR_NEU_CARD_BG,
        border=ft.Border.all(1, COLOR_NEU_CARD_BORDER),
        border_radius=18,
        padding=14,
        margin=ft.Margin.only(bottom=20),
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

        if content.get("heading"):
            status_badge_text.value = content["heading"]
        symptoms_header.value = content.get("answers_heading", symptoms_header.value)
        treatment_header.value = content.get("steps_heading", treatment_header.value)
        fun_fact_badge.content.value = content.get("fact_badge", fun_fact_badge.content.value)
        if data.get("is_reference"):
            status_badge_text.value = "📖 கையேடு தகவல்" if lang == "ta" else "📖 REFERENCE GUIDE"
            fun_fact_badge.content.value = "📖 ஆஃப்லைன்" if lang == "ta" else "📖 OFFLINE GUIDE"

        condition_heading.value = content.get("condition_title", "")
        possibility = content.get("possibility_score", "")
        prefix = "📊 நிலை:" if lang == "ta" else "📊 Status:"
        possibility_label.value = f"{prefix} {possibility}"

        symptoms_body.value = content.get("symptoms_analysis", "")
        treatment_body.value = content.get("cure_and_medication", "")
        fun_fact_body.value = content.get("fun_fact", "")
        fun_fact_well.visible = bool(fun_fact_body.value)

    def trigger_botanical_analysis(disease_id: str):
        target = DISEASE_TARGETS[disease_id]
        output_card.visible = True
        status_badge_text.value = "🩺 BOTANICAL DOCTOR EXAMINING..."
        condition_heading.value = f"Inspecting for {target['target_name']}..."
        possibility_label.value = "Evaluating foliar symptoms and cellular necrosis..."
        symptoms_body.value = "🔬 Botanical Doctor is inspecting image tissue..."
        treatment_body.value = "💊 Formulating concise medication protocol in English & Tamil..."
        fun_fact_well.visible = True
        fun_fact_body.value = "⚡ Querying Gemini 3.5 Flash-Lite..."
        state["is_analyzing"] = True
        page.update()

        page.run_thread(botanical_doctor_worker, disease_id)

    def botanical_doctor_worker(disease_id: str):
        api_key = current_key()
        if not api_key:
            state["current_bilingual_result"] = reference_result(
                disease_id,
                "Guide entry only. Your photo was not checked.",
                "கையேடு தகவல் மட்டும். உங்கள் படம் பரிசோதிக்கப்படவில்லை."
            )
            state["is_analyzing"] = False
            render_output_view(state["current_lang"])
            page.update()
            return

        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=60000))
            state["current_bilingual_result"] = examine(
                client, state["photo_bytes"], disease_id, FALLBACK_DISEASE_DB)
        except Exception as err:
            print(f"AI check failed: {type(err).__name__}")
            state["current_bilingual_result"] = reference_result(
                disease_id,
                "Guide entry only. The AI check failed: check the internet and your key.",
                "கையேடு தகவல் மட்டும். AI பரிசோதனை தோல்வி: இணையம் மற்றும் Key-ஐ சரிபார்க்கவும்."
            )

        state["is_analyzing"] = False
        render_output_view(state["current_lang"])
        page.update()

    # Assemble page controls
    page.add(
        ft.SafeArea(
            content=ft.Column(
                [header_block, shutter_card, presets_title, presets_grid_card, output_card],
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH
            )
        )
    )
    page.run_task(load_key)


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
