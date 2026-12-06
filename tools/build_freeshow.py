"""Builds FreeShow import files (.fstemplate / .fsoverlay) from the rendered media in dist/.

Format (from FreeShow's own export code): a zip containing data.json plus the media files.
data.json = {"template"|"overlay": {...}, "files": [original paths]}. On import FreeShow copies
each file into its data folder and rewrites every occurrence of the original path in data.json.

Run:  python3 tools/build_freeshow.py
"""
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUT = DIST / "freeshow"
FAKE = "/ThroneOfGrace-FreeShow/media/"  # placeholder path; FreeShow swaps it for its own copy

GOLD = "#f3c44a"
SHADOW = "text-shadow: 3px 3px 10px rgb(0 0 0 / 85%);"
DISPLAY = "font-family: Arial Black;"
SERIF = "font-family: Georgia;"
SANS = "font-family: Arial;"


def box(top, left, width, height, extra=""):
    return f"top:{top}px;left:{left}px;width:{width}px;height:{height}px;{extra}"


def text_item(style, runs, align="text-align: center;", valign="center", fit=None):
    item = {
        "style": style,
        "align": f"align-items: {valign}; justify-content: center;" if valign else "",
        "lines": [{"align": align, "text": [{"value": v, "style": s} for v, s in line]} for line in runs],
    }
    if fit:
        item["textFit"] = fit
    return item


def media_item(path, style, loop=True, fit="contain"):
    return {"type": "media", "src": FAKE + path.name, "style": style, "fit": fit, "loop": loop, "muted": True}


MANIFEST = []


def write(kind, ident, data, files):
    OUT.mkdir(parents=True, exist_ok=True)
    data = dict(data, id=ident)
    payload = {kind: data, "files": [FAKE + f.name for f in files]}
    ext = ".fstemplate" if kind == "template" else ".fsoverlay"
    target = OUT / (re.sub(r"[^A-Za-z0-9]+", "-", data["name"]).strip("-") + ext)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("data.json", json.dumps(payload, ensure_ascii=False))
        for f in files:
            z.write(f, f.name, compress_type=zipfile.ZIP_STORED)
    MANIFEST.append({"kind": kind, "file": target.name, "data": data, "media": [str(f.relative_to(DIST)) for f in files]})
    print("wrote", target.relative_to(ROOT), f"{target.stat().st_size / 1e6:.1f}MB")


bg = DIST / "backgrounds"
ov = DIST / "overlays"
motion = bg / "TOG-Motion-Background.webm"
motion_dark = bg / "TOG-Motion-Background-Dark.webm"
still = lambda n: bg / "1080p" / f"TOG-{n}.jpg"

# ---------------- TEMPLATES ----------------
write("template", "tog_lyrics", {
    "name": "TOG Lyrics", "color": GOLD, "category": "song",
    "settings": {"backgroundPath": FAKE + motion.name},
    "items": [text_item(box(110, 80, 1760, 720), [[("Lyrics", f"{SANS}font-size: 92px;font-weight: bold;color: #ffffff;{SHADOW}")]], fit="shrinkToFit")],
}, [motion])

write("template", "tog_lyrics_livestream", {
    "name": "TOG Lyrics – Livestream", "color": GOLD, "category": "song",
    "items": [text_item(
        box(790, 160, 1600, 230, "background-color: rgb(6 61 28 / 0.88);border-radius: 18px;border-top: 6px solid #f3c44a;border-bottom: 6px solid #e3141b;padding: 10px 30px;"),
        [[("Lyrics", f"{SANS}font-size: 62px;font-weight: bold;color: #ffffff;{SHADOW}")]], fit="shrinkToFit")],
}, [])

scripture_items = [
    text_item(box(70, 560, 800, 100), [[("{scripture_reference}", f"{SERIF}font-size: 54px;font-weight: bold;color: #0a1250;")]], fit="shrinkToFit"),
    text_item(box(250, 150, 1620, 660), [[
        ("{scripture_number} ", f"{SERIF}font-size: 40px;font-weight: bold;color: {GOLD};"),
        ("{scripture_text}", f"{SERIF}font-size: 74px;color: #ffffff;{SHADOW}"),
    ]], fit="shrinkToFit"),
    text_item(box(950, 140, 1200, 60), [[("{scripture_name}", f"{SANS}font-size: 32px;color: rgb(243 196 74 / 0.9);")]], align="text-align: left;"),
]
write("template", "tog_bible", {
    "name": "TOG Scripture", "color": GOLD, "category": "scripture",
    "settings": {"mode": "scripture", "backgroundPath": FAKE + still("Scripture").name},
    "items": scripture_items,
}, [still("Scripture")])

write("template", "tog_bible_motion", {
    "name": "TOG Scripture – Motion", "color": GOLD, "category": "scripture",
    "settings": {"mode": "scripture", "backgroundPath": FAKE + motion_dark.name},
    "items": [
        text_item(box(90, 120, 1680, 660, "background-color: rgb(0 0 0 / 0.35);border-radius: 24px;border: 3px solid rgb(243 196 74 / 0.8);padding: 30px;"), [[
            ("{scripture_number} ", f"{SERIF}font-size: 40px;font-weight: bold;color: {GOLD};"),
            ("{scripture_text}", f"{SERIF}font-size: 72px;color: #ffffff;{SHADOW}"),
        ]], fit="shrinkToFit"),
        text_item(box(780, 120, 1680, 80), [[("{scripture_reference}", f"{SERIF}font-size: 56px;font-weight: bold;color: {GOLD};{SHADOW}")]]),
        text_item(box(855, 120, 1680, 50), [[("{scripture_name}", f"{SANS}font-size: 32px;color: rgb(255 255 255 / 0.75);")]]),
    ],
}, [motion_dark])

write("template", "tog_bible_livestream", {
    "name": "TOG Scripture – Livestream", "color": GOLD, "category": "scripture",
    "settings": {"mode": "scripture"},
    "items": [
        text_item(box(745, 160, 1600, 220, "background-color: rgb(10 18 80 / 0.9);border-radius: 18px;border-top: 6px solid #f3c44a;padding: 10px 30px;"), [[
            ("{scripture_text}", f"{SERIF}font-size: 52px;color: #ffffff;{SHADOW}"),
        ]], fit="shrinkToFit"),
        text_item(box(965, 160, 900, 70, "background-color: #0f8a3c;border-radius: 0 0 18px 18px;border-bottom: 5px solid #e3141b;"), [[
            ("{scripture_reference}", f"{SERIF}font-size: 40px;font-weight: bold;color: {GOLD};"),
        ]]),
    ],
}, [])

write("template", "tog_announcement", {
    "name": "TOG Announcement", "color": GOLD, "category": "presentation",
    "settings": {"backgroundPath": FAKE + still("Announcement").name},
    "items": [
        text_item(box(100, 820, 1000, 190), [[("ANNOUNCEMENT", f"{DISPLAY}font-size: 80px;color: {GOLD};{SHADOW}")]], align="text-align: left;", fit="shrinkToFit"),
        text_item(box(340, 820, 1000, 560), [[("Details go here", f"{SANS}font-size: 54px;color: #ffffff;{SHADOW}")]], align="text-align: left;", valign="flex-start", fit="shrinkToFit"),
    ],
}, [still("Announcement")])

write("template", "tog_sermon", {
    "name": "TOG Sermon", "color": GOLD, "category": "presentation",
    "settings": {"backgroundPath": FAKE + still("Sermon").name},
    "items": [
        text_item(box(425, 210, 1500, 200), [[("SERMON TITLE", f"{DISPLAY}font-size: 96px;color: #ffffff;{SHADOW}")]], fit="shrinkToFit"),
        text_item(box(625, 260, 1400, 260), [[("Sermon point or scripture", f"{SANS}font-size: 58px;color: {GOLD};{SHADOW}")]], fit="shrinkToFit"),
    ],
}, [still("Sermon")])

write("template", "tog_welcome", {
    "name": "TOG Welcome", "color": GOLD, "category": "presentation",
    "settings": {"backgroundPath": FAKE + still("Welcome").name},
    "items": [text_item(box(845, 260, 1400, 100), [[("WELCOME HOME", f"{DISPLAY}font-size: 64px;color: #ffffff;letter-spacing: 6px;{SHADOW}")]])],
}, [still("Welcome")])

# ---------------- OVERLAYS ----------------
corner = ov / "TOG-Corner-Logo-3D.webm"
write("overlay", "tog_corner_logo", {
    "name": "TOG Corner Logo 3D", "color": GOLD, "category": None,
    "items": [media_item(corner, box(18, 1500, 400, 250))],
}, [corner])

corner_png = ov / "TOG-Corner-Logo.png"
write("overlay", "tog_corner_logo_static", {
    "name": "TOG Corner Logo (Static)", "color": GOLD, "category": None,
    "items": [media_item(corner_png, box(18, 1500, 400, 250))],
}, [corner_png])

lt = ov / "TOG-Lower-Third-3D.webm"
write("overlay", "tog_lower_third", {
    "name": "TOG Lower Third", "color": GOLD, "category": None,
    "items": [
        media_item(lt, box(0, 0, 1920, 1080)),
        text_item(box(828, 420, 880, 84), [[("Speaker Name", f"{DISPLAY}font-size: 54px;color: #ffffff;{SHADOW}")]], align="text-align: left;", fit="shrinkToFit"),
        text_item(box(922, 420, 760, 62), [[("Title • Ministry", f"{SANS}font-size: 36px;font-weight: bold;color: {GOLD};")]], align="text-align: left;", fit="shrinkToFit"),
    ],
}, [lt])

intro = ov / "TOG-Intro-Sting.webm"
write("overlay", "tog_intro_sting", {
    "name": "TOG Intro Sting", "color": GOLD, "category": None, "displayDuration": 7,
    "items": [media_item(intro, box(0, 0, 1920, 1080), loop=False)],
}, [intro])

trans = ov / "TOG-Transition-Sting.webm"
write("overlay", "tog_transition_sting", {
    "name": "TOG Transition Sting", "color": GOLD, "category": None, "displayDuration": 2.5,
    "items": [media_item(trans, box(0, 0, 1920, 1080), loop=False)],
}, [trans])

# More stings (6 Dec 2026): three intros and three transitions, each as its own overlay.
for ident, file, name, secs in (
    ("tog_intro_sting_crown", "TOG-Intro-Sting-Crown.webm", "TOG Intro Sting – Crown Rise", 6),
    ("tog_intro_sting_glass", "TOG-Intro-Sting-Glass.webm", "TOG Intro Sting – Glass Panels", 6),
    ("tog_intro_sting_welcome", "TOG-Intro-Sting-Welcome.webm", "TOG Intro Sting – Welcome Reveal", 5),
    ("tog_transition_sting_iris", "TOG-Transition-Sting-Iris.webm", "TOG Transition Sting – Gold Iris", 2),
    ("tog_transition_sting_bars", "TOG-Transition-Sting-Bars.webm", "TOG Transition Sting – Brand Bars", 2.2),
    ("tog_transition_sting_light", "TOG-Transition-Sting-Light.webm", "TOG Transition Sting – Light Sweep", 1.8),
):
    vid = ov / file
    write("overlay", ident, {
        "name": name, "color": GOLD, "category": None, "displayDuration": secs,
        "items": [media_item(vid, box(0, 0, 1920, 1080), loop=False)],
    }, [vid])

# ---------------- CAMERA FRAMES (same windows as the broadcast studio; see frames/frames.json) ----------------
FRAMES = json.loads((ROOT / "frames" / "frames.json").read_text())
for f in FRAMES:
    title = re.sub(r"\s*\(.*?\)", "", f["name"])
    fb = f"TOG-Frame-{f['nums'][0]:03d}-" + re.sub(r"[^A-Za-z0-9]+", "-", re.sub(r"\(.*?\)", "", f["name"])).strip("-")
    for style, look in (("bold", "Bold 3D"), ("flat", "Flat")):
        ext = ".webm" if f["preset"] == "border" else ".png"
        art = DIST / "frames" / style / (fb + ext)
        write("overlay", f"tog_frame_{f['preset']}_{style}", {
            "name": f"TOG Frame – {title} ({look})", "color": GOLD, "category": None,
            "items": [media_item(art, box(0, 0, 1920, 1080), loop=True, fit="fill")],
        }, [art])

(OUT / "manifest.json").write_text(json.dumps({"fake": FAKE, "items": MANIFEST}, ensure_ascii=False, indent=1))
