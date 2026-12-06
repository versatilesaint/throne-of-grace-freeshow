"""Builds the OBS kit: dist/obs/ThroneOfGrace/ (media, countdown page, scene collections) and its zip.

Scene collections are written in OBS Studio's own JSON format, for import via
Scene Collection → Import. OBS's importer (frontend/importers/studio.cpp) converts Windows-only
source types for Mac (text_gdiplus → text_ft2_source, dshow_input → av_capture_input), so both
files share one layout and differ only in the folder the media lives in.

    python3 tools/build_obs.py
"""
import json
import re
import shutil
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
KIT = DIST / "obs" / "ThroneOfGrace"
LOCATIONS = {"Windows": "C:/ThroneOfGrace", "Mac": "/Users/Shared/ThroneOfGrace"}

MEDIA = {
    "intro": "overlays/TOG-Intro-Sting.webm",
    "stinger": "overlays/TOG-Transition-Sting.webm",
    "intro_crown": "overlays/TOG-Intro-Sting-Crown.webm",
    "intro_glass": "overlays/TOG-Intro-Sting-Glass.webm",
    "intro_welcome": "overlays/TOG-Intro-Sting-Welcome.webm",
    "stinger_iris": "overlays/TOG-Transition-Sting-Iris.webm",
    "stinger_bars": "overlays/TOG-Transition-Sting-Bars.webm",
    "stinger_light": "overlays/TOG-Transition-Sting-Light.webm",
    "corner": "overlays/TOG-Corner-Logo-3D.webm",
    "lower": "overlays/TOG-Lower-Third-3D.webm",
    "logo_png": "overlays/TOG-Logo-Transparent.png",
    "motion": "backgrounds/TOG-Motion-Background.webm",
    "motion_dark": "backgrounds/TOG-Motion-Background-Dark.webm",
    "welcome": "backgrounds/1080p/TOG-Welcome.jpg",
    "announcement": "backgrounds/1080p/TOG-Announcement.jpg",
    "sermon": "backgrounds/1080p/TOG-Sermon.jpg",
    "scripture": "backgrounds/1080p/TOG-Scripture.jpg",
    "lyrics": "backgrounds/1080p/TOG-Lyrics.jpg",
}

# Extra intros get their own scene; every stinger is offered in OBS's transition list (cut point in ms,
# when the sting fully covers the screen). "TOG Stinger" stays the default.
INTROS = [("Crown Rise", "intro_crown"), ("Glass Panels", "intro_glass"), ("Welcome Reveal", "intro_welcome")]
STINGERS = [
    ("TOG Stinger", "stinger", 1200),
    ("TOG Stinger – Gold Iris", "stinger_iris", 1000),
    ("TOG Stinger – Brand Bars", "stinger_bars", 1100),
    ("TOG Stinger – Light Sweep", "stinger_light", 900),
]


def abgr(hex_rgb, alpha=255):
    r, g, b = (int(hex_rgb[i:i + 2], 16) for i in (1, 3, 5))
    return (alpha << 24) | (b << 16) | (g << 8) | r


WHITE, GOLD = abgr("#ffffff"), abgr("#f3c44a")
ALIGN_TOP_LEFT = 5  # OBS_ALIGN_LEFT | OBS_ALIGN_TOP


def uid(name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "throne-of-grace-obs/" + name))


FRAMES = json.loads((ROOT / "frames" / "frames.json").read_text())
CAM_NAMES = {"cam1": "Camera 1", "cam2": "Camera 2", "cam3": "Camera 3", "cam4": "Camera 4", "slides": "Slides", "guest": "Guest"}
PANEL_TEXT = {
    "scripture": ("John 3:16 · KJV\nFor God so loved the world, that he gave his only begotten Son, that whosoever believeth in him should not perish, but have everlasting life.", 46),
    "lyrics": ("First line of the song\nSecond line of the song", 50),
    "announcement": ("ANNOUNCEMENT\nType the heading and details here", 50),
    "countdown": ("SERVICE STARTS IN\n10:00", 64),
    "caption": ("Caption", 34),
    "guest": ("JOINING US FROM\nTown, Country", 42),
}


def frame_file(f):
    """Same file names as tools/render_frames.mjs."""
    name = re.sub(r"\(.*?\)", "", f["name"])
    return f"TOG-Frame-{f['nums'][0]:03d}-" + re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-")


def build_frames(source, scene, text, base):
    """One OBS scene per camera frame: cameras under the windows, the frame on top, then editable text."""
    names = []
    for f in FRAMES:
        title = re.sub(r"\s*\(.*?\)", "", f["name"])
        fb = frame_file(f)
        art = f"Frame · {title}"
        if f["preset"] == "border":
            source(art, "ffmpeg_source", {"is_local_file": True, "local_file": f"{base}/media/frames/bold/{fb}.webm", "looping": True,
                                          "restart_on_activate": True, "clear_on_media_end": False, "close_when_inactive": False, "hw_decode": True})
        else:
            source(art, "image_source", {"file": f"{base}/media/frames/bold/{fb}.png", "unload": False})
        items = []
        for h in f["holes"]:
            cam = CAM_NAMES.get(h["source"])
            if cam and not any(i[0] == cam for i in items):
                items.append((cam, h["x"], h["y"], 1.0, True, (h["w"], h["h"])))
        items.append((art, 0, 0))
        # labels (bottom-left of each window), interview names, panel text: all editable in OBS
        if f["preset"] == "interview":
            for i, h in enumerate(f["holes"], 1):
                items.append((text(f"{title} – Name {i}", f"Name {i}\nTitle", 36, w=h["w"], h=110), h["x"], h["y"] + h["h"] + 14))
        elif f["defaults"].get("showLabels") and not f["labelsOnly"]:
            for h in f["holes"]:
                if h.get("plain") or not h.get("label"):
                    continue
                items.append((text(f"{title} – Label {h['n']}", h["label"], 30, w=min(600, h["w"] - 40), h=54), h["x"] + 22, h["y"] + h["h"] - 74))
        for pnl in f["panels"]:
            val, size = PANEL_TEXT[pnl["kind"]]
            items.append((text(f"{title} – {pnl['kind'].title()} Text", val, size, face="Arial", style="Bold",
                               w=pnl["w"] - 80, h=pnl["h"] - 80, align="center"), pnl["x"] + 40, pnl["y"] + 40))
        names.append(scene(f"TOG Frame • {title}", items))
    return names


def build(base):
    sources = []
    by_name = {}

    def source(name, sid, settings, versioned=None, **extra):
        s = {
            "name": name, "uuid": uid(name), "id": sid, "versioned_id": versioned or sid, "settings": settings,
            "mixers": 255 if sid in ("ffmpeg_source", "browser_source") else 0, "sync": 0, "flags": 0,
            "volume": 1.0, "balance": 0.5, "enabled": True, "muted": True if sid == "ffmpeg_source" else False,
            "push-to-mute": False, "push-to-mute-delay": 0, "push-to-talk": False, "push-to-talk-delay": 0,
            "hotkeys": {}, "deinterlace_mode": 0, "deinterlace_field_order": 0, "monitoring_type": 0,
            "private_settings": {},
        }
        s.update(extra)
        sources.append(s)
        by_name[name] = s
        return name

    path = lambda key: f"{base}/media/{MEDIA[key]}"

    def media(name, key, loop=True, restart=True, clear_end=False):
        return source(name, "ffmpeg_source", {
            "is_local_file": True, "local_file": path(key), "looping": loop, "restart_on_activate": restart,
            "clear_on_media_end": clear_end, "close_when_inactive": False, "hw_decode": True,
        })

    def image(name, key):
        return source(name, "image_source", {"file": path(key), "unload": False})

    def text(name, value, size, color=WHITE, face="Arial Black", style="Regular", w=1200, h=100, align="left"):
        return source(name, "text_gdiplus", {
            "text": value, "font": {"face": face, "size": size, "style": style, "flags": 1 if style == "Bold" else 0},
            "color": color, "color1": color, "color2": color,  # gdiplus uses color, freetype (Mac) color1/2
            "align": align, "valign": "center", "extents": True, "extents_cx": w, "extents_cy": h, "extents_wrap": True,
            "outline": False, "drop_shadow": True, "word_wrap": True, "custom_width": w,
        }, versioned="text_gdiplus_v3")

    def scene(name, items):
        out = []
        for i, it in enumerate(items, 1):
            src, x, y = it[0], it[1], it[2]
            sx = it[3] if len(it) > 3 else 1.0
            vis = it[4] if len(it) > 4 else True
            bw, bh = it[5] if len(it) > 5 else (0, 0)
            out.append({
                "name": src, "source_uuid": uid(src), "visible": vis, "locked": False, "rot": 0.0,
                "pos": {"x": float(x), "y": float(y)}, "scale": {"x": sx, "y": sx}, "align": ALIGN_TOP_LEFT,
                # bounds type 3 = scale to outer bounds; bounds_crop keeps the camera inside its window (OBS 31+)
                "bounds_type": 3 if bw else 0, "bounds_align": 0, "bounds_crop": bool(bw), "bounds": {"x": float(bw), "y": float(bh)},
                "crop_left": 0, "crop_top": 0, "crop_right": 0, "crop_bottom": 0, "id": i,
                "group_item_backup": False, "scale_filter": "disable", "blend_method": "default", "blend_type": "normal",
                "show_transition": {"duration": 300}, "hide_transition": {"duration": 300}, "private_settings": {},
            })
        source(name, "scene", {"id_counter": len(items), "custom_size": False, "items": out})
        return name

    # ---- sources ----
    media("Motion Background", "motion")
    media("Motion Background (Dark)", "motion_dark")
    media("Intro Sting", "intro", loop=False, restart=True, clear_end=False)
    for label, key in INTROS:
        media(f"Intro Sting – {label}", key, loop=False, restart=True, clear_end=False)
    media("3D Logo Loop", "corner")
    media("Lower Third Bar", "lower")
    image("Welcome Background", "welcome")
    image("Announcement Background", "announcement")
    image("Sermon Background", "sermon")
    # Cameras: double-click each in OBS and pick the device. The names match Settings › Camera frames on the
    # control page, so automatic placement works without typing anything.
    for cam in ("Camera 1", "Camera 2", "Camera 3", "Camera 4", "Slides", "Guest"):
        source(cam, "dshow_input", {})
    source("Countdown", "browser_source", {
        "is_local_file": True, "local_file": f"{base}/countdown.html", "width": 1920, "height": 1080,
        "fps_custom": False, "reroute_audio": False, "shutdown": False, "restart_when_active": False, "css": "",
    })
    text("Lower Third – Name", "Pastor's Name", 54, w=880, h=84)
    text("Lower Third – Title", "Title · Throne of Grace", 34, color=GOLD, face="Arial", style="Bold", w=780, h=60)
    text("Announcement – Title", "ANNOUNCEMENT", 76, color=GOLD, w=1000, h=190)
    text("Announcement – Details", "Type the details here", 50, face="Arial", w=1000, h=560)
    text("Sermon – Title", "SERMON TITLE", 90, w=1500, h=200, align="center")
    text("Sermon – Point", "Sermon point or scripture", 54, color=GOLD, face="Arial", style="Bold", w=1400, h=260, align="center")
    text("Be Right Back – Text", "WE'LL BE RIGHT BACK", 72, w=1920, h=120, align="center")
    text("Ending – Text", "THANK YOU FOR WORSHIPPING WITH US", 58, w=1920, h=110, align="center")

    # ---- overlay scenes (nested into the main scenes; edit them once, they update everywhere) ----
    scene("[Overlay] Corner Logo", [("3D Logo Loop", 1500, 18, 0.5)])
    scene("[Overlay] Lower Third", [
        ("Lower Third Bar", 0, 0), ("Lower Third – Name", 420, 828), ("Lower Third – Title", 420, 922),
    ])

    # ---- main scenes ----
    main = [
        scene("TOG • Starting Soon", [("Motion Background", 0, 0), ("3D Logo Loop", 480, 0, 1.2), ("Countdown", 0, 0)]),
        scene("TOG • Intro", [("Welcome Background", 0, 0), ("Intro Sting", 0, 0)]),
        *[scene(f"TOG • Intro ({label})", [("Welcome Background", 0, 0), (f"Intro Sting – {label}", 0, 0)]) for label, _ in INTROS],
        scene("TOG • Live", [("Camera 1", 0, 0), ("[Overlay] Corner Logo", 0, 0), ("[Overlay] Lower Third", 0, 0, 1.0, False)]),
        scene("TOG • Sermon", [("Camera 1", 0, 0), ("[Overlay] Corner Logo", 0, 0), ("[Overlay] Lower Third", 0, 0)]),
        scene("TOG • Sermon Title", [("Sermon Background", 0, 0), ("Sermon – Title", 210, 415), ("Sermon – Point", 260, 625)]),
        scene("TOG • Announcements", [("Announcement Background", 0, 0), ("Announcement – Title", 820, 100), ("Announcement – Details", 820, 340)]),
        scene("TOG • Be Right Back", [("Motion Background (Dark)", 0, 0), ("3D Logo Loop", 480, 60, 1.2), ("Be Right Back – Text", 0, 700)]),
        scene("TOG • Ending", [("Welcome Background", 0, 0), ("Ending – Text", 0, 880)]),
    ]
    frame_scenes = build_frames(source, scene, text, base)
    order = main + frame_scenes + ["[Overlay] Corner Logo", "[Overlay] Lower Third"]

    def stinger(name, key, point):
        return {
            "name": name, "uuid": uid(name), "id": "obs_stinger_transition",
            "versioned_id": "obs_stinger_transition", "settings": {
                "path": path(key), "tp_type": 0, "transition_point": point, "hw_decode": True, "preload": True,
                "audio_monitoring": 0, "audio_fade_style": 1, "track_matte_enabled": False,
            }, "mixers": 0, "sync": 0, "flags": 0, "volume": 1.0, "balance": 0.5, "enabled": True, "muted": False,
            "hotkeys": {}, "private_settings": {},
        }

    transitions = [stinger(name, key, point) for name, key, point in STINGERS]
    return {
        "name": "Throne of Grace",
        "current_scene": "TOG • Starting Soon", "current_program_scene": "TOG • Starting Soon",
        "scene_order": [{"name": n} for n in order],
        "sources": sources, "groups": [], "quick_transitions": [], "saved_projectors": [],
        "transitions": transitions, "current_transition": "TOG Stinger", "transition_duration": 300,
        "preview_locked": False, "scaling_enabled": False, "scaling_level": 0, "scaling_off_x": 0.0, "scaling_off_y": 0.0,
        "modules": {},
    }


def validate(coll, base):
    names = {s["name"] for s in coll["sources"]}
    uuids = {s["uuid"] for s in coll["sources"]}
    for s in coll["sources"]:
        for it in s["settings"].get("items", []):
            assert it["name"] in names and it["source_uuid"] in uuids, f"dangling item {it['name']}"
        for key in ("local_file", "file", "path"):
            p = s["settings"].get(key)
            if p:
                rel = p.replace(base + "/", "")
                assert (KIT / rel).exists(), f"missing {rel}"
    assert all(o["name"] in names for o in coll["scene_order"])
    assert coll["current_scene"] in names
    assert len({t["name"] for t in coll["transitions"]}) == len(coll["transitions"])
    for t in coll["transitions"]:
        rel = t["settings"]["path"].replace(base + "/", "")
        assert (KIT / rel).exists(), f"missing {rel}"


if KIT.exists():
    shutil.rmtree(KIT)
(KIT / "media").mkdir(parents=True)
for rel in sorted(set(MEDIA.values())):
    (KIT / "media" / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DIST / rel, KIT / "media" / rel)
shutil.copytree(DIST / "frames", KIT / "media" / "frames")
shutil.copy2(ROOT / "obs" / "countdown.html", KIT / "countdown.html")
shutil.copy2(ROOT / "obs" / "OBS-README.txt", KIT / "READ ME FIRST (OBS).txt")
for os_name, base in LOCATIONS.items():
    coll = build(base)
    validate(coll, base)
    (KIT / f"Throne of Grace OBS Scenes ({os_name}).json").write_text(json.dumps(coll, indent=2, ensure_ascii=False))

zpath = DIST / "obs" / "Throne-of-Grace-OBS-Kit.zip"
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as z:
    for f in sorted(KIT.rglob("*")):
        if f.is_file():
            z.write(f, "ThroneOfGrace/" + str(f.relative_to(KIT)))
print("wrote", zpath.relative_to(ROOT), f"{zpath.stat().st_size / 1e6:.1f}MB")
