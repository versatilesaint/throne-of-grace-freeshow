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

# FreeShow import files
for f in sorted((DIST / "freeshow").glob("*.fs*")):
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
(DOCS / "index.html").write_text(html)

# Offline kit: import files + raw media + the preview page itself (works by double-click, no internet)
kit = DOCS / "downloads" / f"{KIT_NAME}.zip"
with zipfile.ZipFile(kit, "w", zipfile.ZIP_STORED) as z:
    base = KIT_NAME + "/"
    z.write(ROOT / "KIT-README.txt", base + "READ ME FIRST.txt")
    for f in sorted((DIST / "freeshow").glob("*.fs*")):
        z.write(f, base + "freeshow/" + f.name)
    for sub in ("overlays", "backgrounds"):
        for f in sorted((DIST / sub).rglob("*")):
            if f.is_file():
                z.write(f, base + str(f.relative_to(DIST)))
    for f in sorted(OBS.rglob("*")):
        if f.is_file():
            z.write(f, base + "OBS/ThroneOfGrace/" + str(f.relative_to(OBS)))
print("kit", kit.relative_to(ROOT), human(kit.stat().st_size))
total = sum(f.stat().st_size for f in DOCS.rglob("*") if f.is_file())
print("docs total", human(total))
