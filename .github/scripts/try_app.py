"""Installs the APK on a running virtual phone, uses it and saves screenshots."""
import glob
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

apk_dir, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)


def adb(*args, check=True):
    done = subprocess.run(["adb", *args], capture_output=True, timeout=240)
    if check and done.returncode:
        raise SystemExit(f"adb {args} failed: {done.stdout!r} {done.stderr!r}")
    return done.stdout


def shot(name):
    with open(os.path.join(out, name + ".png"), "wb") as f:
        f.write(adb("exec-out", "screencap", "-p"))


def screen():
    """Returns [(text, x, y)] for everything readable on the screen."""
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml", check=False)
    raw = adb("exec-out", "cat", "/sdcard/ui.xml", check=False).decode("utf8", "replace")
    try:
        nodes = ET.fromstring(raw).iter("node")
    except ET.ParseError:
        return []
    found = []
    for node in nodes:
        label = " ".join(node.get(k) or "" for k in ("text", "content-desc", "hint"))
        if "EditText" in node.get("class", ""):
            label += " [text box]"
        x1, y1, x2, y2 = map(int, re.findall(r"-?\d+", node.get("bounds")))
        if label.strip():
            found.append((label.strip(), (x1 + x2) // 2, (y1 + y2) // 2))
    return found


def wait_for(text, seconds):
    end = time.time() + seconds
    while time.time() < end:
        for label, x, y in screen():
            for part in text.split("|"):
                if part == label or (part not in EXACT and part.lower() in label.lower()):
                    return x, y
        time.sleep(2)
    return None


EXACT = {"Save"}  # this word also appears inside a longer sentence
problems = []


def expect(text, seconds=60):
    spot = wait_for(text, seconds)
    print("PASS" if spot else "FAIL", "-", text)
    if not spot:
        problems.append(text)
    return spot


def tap(text, seconds=30):
    spot = expect(text, seconds)
    if spot:
        adb("shell", "input", "tap", str(spot[0]), str(spot[1]))
        time.sleep(2)
    return spot


def swipe(up=True):
    a, b = ("1700", "700") if up else ("700", "1900")
    adb("shell", "input", "swipe", "540", a, "540", b, "400")
    time.sleep(1.5)


def launch():
    adb("shell", "am", "start", "-n", package + "/.MainActivity")


kind = sys.argv[3]
apk = glob.glob(os.path.join(apk_dir, "**", f"*{kind}*.apk"), recursive=True)[0]
photo = os.path.join("coco_guard_mobile", "assets", "sample_leaf.png")
print("phone", adb("shell", "getprop", "ro.product.cpu.abilist").decode().strip())
print("installing", apk, os.path.getsize(apk) // 1048576, "MB")
before = set(adb("shell", "pm", "list", "packages", "-3").decode().split())
adb("install", "-r", apk)
package = (set(adb("shell", "pm", "list", "packages", "-3").decode().split()) - before).pop()
package = package.replace("package:", "")
print("package", package)
adb("push", photo, "/sdcard/Download/palm_test.png")
adb("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
    "-d", "file:///sdcard/Download/palm_test.png", check=False)
# Warnings about other apps must not cover this one. Its own faults are read from the log.
adb("shell", "settings", "put", "global", "hide_error_dialogs", "1")
adb("logcat", "-c")

try:
    launch()
    started = expect("SELECT PALM PHOTO", 150)
    shot("01-start")
    if not started:
        raise SystemExit("the app did not start")

    # Built-in guide, without a key, in both languages
    tap("BUD ROT")
    expect("Guide entry only")
    shot("02-guide-english")
    tap("தமிழில்")
    expect("கையேடு தகவல்")
    shot("03-guide-tamil")
    tap("Read in English")

    # Choosing a photo
    swipe(up=False)
    swipe(up=False)
    tap("SELECT PALM PHOTO")
    time.sleep(6)
    shot("04-picker")
    for item in screen():
        print("  picker:", item)
    if tap("Photo taken on|palm_test"):
        time.sleep(5)
        shot("05-photo-chosen")
        if wait_for("Sample leaf", 4):
            print("FAIL - the sample picture is still showing")
            problems.append("photo")
        else:
            print("PASS - the chosen photo replaced the sample")
    else:
        adb("shell", "input", "keyevent", "BACK")

    # A made-up key: the AI parts must load, Google must refuse it, the app must say so
    tap("Turn on AI photo check")
    tap("[text box]")
    adb("shell", "input", "text", "made-up-key-for-testing")
    time.sleep(1)
    shot("06-key")
    tap("Save")
    expect("AI photo check: ON")
    tap("BUD ROT")
    expect("AI check failed", 90)
    shot("07-key-refused")

    # The key must survive a restart, and an empty box must remove it
    adb("shell", "am", "force-stop", package)
    launch()
    tap("AI photo check: ON", 90)
    tap("Save")
    expect("Turn on AI photo check")
    shot("08-key-removed")
finally:
    log = adb("logcat", "-d", check=False)
    with open(os.path.join(out, "log.txt"), "wb") as f:
        f.write(log)
    for line in log.decode("utf8", "replace").splitlines():
        if "flet.python" in line or "FATAL" in line:
            print("  log:", line)
        if f"ANR in {package}" in line or f"Process: {package}" in line:
            problems.append("the app froze or crashed: " + line)

if problems:
    raise SystemExit(f"{len(problems)} steps failed: {problems}")
print("all steps passed")
