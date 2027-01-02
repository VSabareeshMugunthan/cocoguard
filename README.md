# 🌴 CocoGuard

*for the farmers, by the farmers.*

CocoGuard helps coconut farmers recognise common palm diseases from a photo and read what to do next, in **English or Tamil**. It runs on Windows and Android.

It began as a university Community Connect project, shaped by farm visits in the Palar River basin (Vellore and Tirupathur, Tamil Nadu) in June 2026. A recurring problem there was damage from salty or polluted groundwater being mistaken for a fungus and treated with the wrong spray.

| English | தமிழ் |
| --- | --- |
| ![CocoGuard on Windows showing Bud Rot in English](docs/screenshots/windows-bud-rot-english.png) | ![CocoGuard on Windows showing Gray Leaf Spot in Tamil](docs/screenshots/windows-gray-leaf-spot-tamil.png) |

## Get the Android app

1. Open [Releases](https://github.com/VSabareeshMugunthan/cocoguard/releases) on your phone and download `CocoGuard.apk`. You need Android 7 or newer. If an older phone refuses to install it, try `CocoGuard-older-phones.apk`, which has not been tested on a phone yet.
2. Open it. Android asks once for permission to install apps from your browser.
3. The offline guide works straight away. For AI photo checks, tap **Turn on AI photo check** and paste your own [Gemini API key](https://aistudio.google.com/apikey).

## What it covers

| Button | Looks for |
| --- | --- |
| 🥀 Bud Rot | *Phytophthora palmivora* |
| 🍂 Leaf Rot | *Colletotrichum gloeosporioides* |
| 🩸 Stem Bleeding | *Ceratocystis paradoxa* |
| ⚪ Gray Leaf Spot | *Pestalotiopsis palmarum* |
| 🌴 Healthy | A palm with no visible disease |
| ❓ Unknown | Anything that does not fit the others |

## Two ways it answers

- **With a Gemini key:** the photo is sent to Google's Gemini model, which names the likely condition and its signs in both languages at once. Treatment comes from the app's own guide, never from the AI.
- **Without a key or internet:** the app shows its built-in guide entry for the button you pressed. It does **not** examine the photo, and it says so on screen.

> CocoGuard gives guidance, not a laboratory diagnosis. Check with your local agricultural officer or Krishi Vigyan Kendra (KVK) before you apply chemicals.

## Run it from the code

You need Python 3.10 or newer.

```bash
git clone https://github.com/VSabareeshMugunthan/cocoguard.git
cd cocoguard
pip install -r requirements.txt
```

**Windows app:** `python run.py`

**Phone app, in a window on your computer:** `cd coco_guard_mobile`, then `python main.py`

For AI checks, copy `.env.example` to `.env` and put your key in it. Git ignores `.env`, so your key stays on your computer.

**Build the Android app:** `cd coco_guard_mobile`, then `flet build apk --split-per-abi`. The first build downloads the Android tools. GitHub also builds the app and tries it on virtual phones after each change to the phone app (`.github/workflows/android.yml`).

## What is where

| Path | Contents |
| --- | --- |
| `coco_guard/` | Windows app (CustomTkinter) |
| `coco_guard_mobile/` | Phone app (Flet) |
| `run.py` | Starts the Windows app |

## Licence

The code is under the [Apache License 2.0](LICENSE). The Instrument Serif fonts are under the [SIL Open Font License 1.1](coco_guard/OFL.txt).

## Two answers, not one

When AI photo check is on, the app asks the AI about each photo twice. The first time it does not say which disease you chose. The code then compares the two answers. Treatment is shown only when both name the same condition. Otherwise the app shows both answers and suggests asking an expert. The treatment text is always the built-in guide entry, so there is one set of doses to check. This uses two AI calls per check. The Unknown button uses one, so it names what the AI sees but shows no treatment.

The first question carries a short field guide, based on Tamil Nadu Agricultural University's pages, so the AI checks which part of the palm it sees and considers lookalikes. On 80 new dataset photos, the guide raised correct treatments shown with the correct button from 35 to 53. Across both buttons (160 checks), cards about anything but the labelled condition went from 6 to 7. These are dataset photos, not a field trial. Leaf rot is still rarely recognised (2 of 20). The app therefore adds a warning when you choose Leaf Rot, and when it shows treatment for bud rot or gray leaf spot.

Test the rule without an AI key: `python -m pytest -q`

## Privacy

- The app has no account, server or database, and it does not save your photos.
- With AI photo check on, the photo goes to Google's Gemini API. On a free key, Google may use the photo and the answer to improve its products. See the [Gemini API terms](https://ai.google.dev/gemini-api/terms).
- Location and camera details are removed from the photo before it is sent.
- On Android the Gemini key is encrypted by the phone. On Windows it sits in your own `.env` file, which is not encrypted.
