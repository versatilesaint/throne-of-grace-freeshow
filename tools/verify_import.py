"""Replays FreeShow's import logic (src/electron/data/import.ts extractZipDataAndMedia +
src/frontend/converters/importHelpers.ts importTemplate/importOverlay, v1.6.7) against every
file in dist/freeshow, for both a Windows and a Mac data folder.

    python3 tools/verify_import.py
"""
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = {"windows": "C:\\Users\\Media Team\\Documents\\FreeShow\\Imports\\Templates", "mac": "/Users/media/Documents/FreeShow/Imports/Templates"}
fails = 0


def check(cond, msg):
    global fails
    if not cond:
        fails += 1
        print("  FAIL:", msg)


for f in sorted((ROOT / "dist" / "freeshow").glob("*.fs*")):
    kind = "template" if f.suffix == ".fstemplate" else "overlay"
    with zipfile.ZipFile(f) as z:
        names = z.namelist()
        content = z.read("data.json").decode()
    data = json.loads(content)
    files = data.get("files", [])
    print(f"{f.name}: {len(files)} media file(s)")
    for os_name, folder in FOLDERS.items():
        c = content
        sep = "\\" if os_name == "windows" else "/"
        for raw in files:
            base = raw.split("/")[-1]
            check(base in names, f"{base} missing from zip (FreeShow extracts by basename)")
            new_path = folder + sep + base.replace(".", "_x.", 1)
            # FreeShow: replace each path variant, escaping backslashes for JSON
            esc = lambda v: v.replace("\\", "\\\\")
            for variant in {raw, raw.replace("/", "\\"), raw.replace("\\", "/"), esc(raw.replace("/", "\\"))}:
                c = re.sub(re.escape(variant), esc(new_path).replace("\\", "\\\\"), c)
        parsed = json.loads(c)  # must still be valid JSON
        obj = parsed.get(kind) or parsed
        check(isinstance(obj.get("items"), list) and obj["items"], f"{kind}.items missing (FreeShow skips the file)")
        check("/ThroneOfGrace-FreeShow/" not in c, f"[{os_name}] placeholder path left un-replaced")
        for it in obj["items"]:
            if it.get("type") == "media":
                check(it["src"].startswith(folder), f"[{os_name}] media src not rewritten: {it['src']}")
        bp = obj.get("settings", {}).get("backgroundPath")
        if bp:
            check(bp.startswith(folder), f"[{os_name}] backgroundPath not rewritten: {bp}")
        if obj.get("settings", {}).get("mode") == "scripture":
            text = json.dumps(obj["items"])
            check("{scripture_text}" in text, "scripture template without {scripture_text}")

print("\nALL GOOD" if not fails else f"\n{fails} problem(s)")
sys.exit(1 if fails else 0)
