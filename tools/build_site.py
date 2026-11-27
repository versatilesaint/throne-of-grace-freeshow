"""Assembles the GitHub Pages site (docs/) and the offline kit zip from dist/.

Run after tools/build-media.sh and tools/build_freeshow.py:
    python3 tools/build_site.py
"""
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
DOCS = ROOT / "docs"
KIT_NAME = "Throne-of-Grace-FreeShow-Kit"

if DOCS.exists():
    shutil.rmtree(DOCS)
(DOCS / "media").mkdir(parents=True)
(DOCS / "downloads").mkdir()
(DOCS / ".nojekyll").write_text("")

# media
for sub in ("overlays", "backgrounds"):
    shutil.copytree(DIST / sub, DOCS / "media" / sub)
# placeholder "camera feed" used to preview the livestream templates
subprocess.run(["convert", "-size", "1920x1080", "gradient:#3b3328-#121212", "(", "-size", "1920x1080", "xc:none", "-fill", "rgba(255,220,160,0.35)",
                "-draw", "ellipse 960,380 520,300 0,360", "-blur", "0x120", ")", "-composite", "-quality", "80",
                str(DOCS / "media" / "livestream-sample.jpg")], check=True)

# OBS kit: zip, the loose scene collections + countdown page, and the preview image
OBS = DIST / "obs" / "ThroneOfGrace"
shutil.copy2(DIST / "obs" / "Throne-of-Grace-OBS-Kit.zip", DOCS / "downloads" / "Throne-of-Grace-OBS-Kit.zip")
(DOCS / "downloads" / "obs").mkdir()
for f in [*OBS.glob("*.json"), OBS / "countdown.html"]:
    shutil.copy2(f, DOCS / "downloads" / "obs" / f.name)
shutil.copy2(ROOT / "obs" / "preview-starting-soon.jpg", DOCS / "media" / "obs-starting-soon.jpg")

# Camera frames: media, a stand-in camera picture for the previews, per-frame FreeShow overlays, one zip of everything
shutil.copytree(DIST / "frames", DOCS / "media" / "frames")
subprocess.run(["convert", "-size", "1920x1080", "gradient:#8a6a4c-#2b3542", "-fill", "rgba(255,255,255,0.10)", "-draw", "rectangle 0,520 1920,560",
                "-draw", "rectangle 940,0 980,1080", "-pointsize", "110", "-fill", "rgba(255,255,255,0.30)", "-gravity", "center", "-annotate", "+0+0", "CAMERA",
                "-quality", "80", str(DOCS / "media" / "camera-sample.jpg")], check=True)
(DOCS / "downloads" / "frames").mkdir()
for f in sorted((DIST / "freeshow").glob("TOG-Frame-*.fsoverlay")):
    shutil.copy2(f, DOCS / "downloads" / "frames" / f.name)
frames_zip = DOCS / "downloads" / "Throne-of-Grace-Camera-Frames.zip"
with zipfile.ZipFile(frames_zip, "w", zipfile.ZIP_STORED) as z:
    z.write(ROOT / "frames" / "README.txt", "Camera-Frames/READ ME.txt")
    z.write(ROOT / "frames" / "frames.json", "Camera-Frames/frames.json")
    for f in sorted((DIST / "frames").rglob("*")):
        if f.is_file():
            z.write(f, "Camera-Frames/" + str(f.relative_to(DIST / "frames")))
    for f in sorted((DIST / "freeshow").glob("TOG-Frame-*.fsoverlay")):
        z.write(f, "Camera-Frames/freeshow/" + f.name)

# Organisation-neutral build brief for Claude Code (rebuild the whole system for another organisation)
shutil.copy2(ROOT / "brief" / "BROADCAST-STUDIO-BUILD-BRIEF.md", DOCS / "downloads" / "BROADCAST-STUDIO-BUILD-BRIEF.md")

# FreeShow import files (the camera-frame overlays live in downloads/frames)
for f in sorted((DIST / "freeshow").glob("*.fs*")):
    if not f.name.startswith("TOG-Frame-"):
        shutil.copy2(f, DOCS / "downloads" / f.name)

def human(n):
    return f"{n / 1e6:.1f} MB" if n > 1e6 else f"{n / 1e3:.0f} KB"

sizes = {}
for f in sorted((DIST).rglob("*")):
    if f.is_file() and f.parts[len(DIST.parts)] in ("overlays", "backgrounds"):
        sizes[str(f.relative_to(DIST))] = human(f.stat().st_size)

manifest = json.loads((DIST / "freeshow" / "manifest.json").read_text())
html = (ROOT / "site" / "index.html").read_text()
html = html.replace("/*MANIFEST*/null", json.dumps(manifest, ensure_ascii=False))
html = html.replace("/*SIZES*/{}", json.dumps(sizes))
html = html.replace("/*FRAMES*/[]", (ROOT / "frames" / "frames.json").read_text())
(DOCS / "index.html").write_text(html)

# Offline kit: import files + raw media + the preview page itself (works by double-click, no internet)
kit = DOCS / "downloads" / f"{KIT_NAME}.zip"
with zipfile.ZipFile(kit, "w", zipfile.ZIP_STORED) as z:
    base = KIT_NAME + "/"
    z.write(ROOT / "KIT-README.txt", base + "READ ME FIRST.txt")
    for f in sorted((DIST / "freeshow").glob("*.fs*")):
        z.write(f, base + ("freeshow/frames/" if f.name.startswith("TOG-Frame-") else "freeshow/") + f.name)
    z.write(ROOT / "frames" / "README.txt", base + "camera-frames/READ ME.txt")
    z.write(ROOT / "frames" / "frames.json", base + "camera-frames/frames.json")
    for f in sorted((DIST / "frames").rglob("*")):
        if f.is_file():
            z.write(f, base + "camera-frames/" + str(f.relative_to(DIST / "frames")))
    for sub in ("overlays", "backgrounds"):
        for f in sorted((DIST / sub).rglob("*")):
            if f.is_file():
                z.write(f, base + str(f.relative_to(DIST)))
    # The OBS kit is its own download (Throne-of-Grace-OBS-Kit.zip): repeating its media here would push this zip
    # past GitHub's 100 MB file limit.
print("kit", kit.relative_to(ROOT), human(kit.stat().st_size))
for z in (DOCS / "downloads").glob("*.zip"):
    assert z.stat().st_size < 95e6, f"{z.name} is too big for GitHub ({human(z.stat().st_size)})"
total = sum(f.stat().st_size for f in DOCS.rglob("*") if f.is_file())
print("docs total", human(total))
