#!/usr/bin/env bash
# Renders every video + still into dist/. Run from the repo root.
set -euo pipefail
R="node tools/render.mjs"
# Stills: 1080p and 4K
for v in welcome lyrics scripture announcement sermon; do
  name="TOG-$(echo ${v^})"
  $R stills --query v=$v --still dist/backgrounds/1080p/$name.jpg --jpg
  $R stills --query v=$v --still dist/backgrounds/4K/$name.jpg --jpg --scale 2
done
$R corner-logo --still dist/overlays/TOG-Corner-Logo.png --t 0
$R lower-third --still dist/overlays/TOG-Lower-Third.png --t 0
cp src/assets/logo.png dist/overlays/TOG-Logo-Transparent.png
# Videos
$R intro       --alpha --out dist/overlays/TOG-Intro-Sting.webm
$R transition  --alpha --out dist/overlays/TOG-Transition-Sting.webm
$R intro-crown      --alpha --out dist/overlays/TOG-Intro-Sting-Crown.webm
$R intro-glass      --alpha --out dist/overlays/TOG-Intro-Sting-Glass.webm
$R intro-welcome    --alpha --out dist/overlays/TOG-Intro-Sting-Welcome.webm
$R transition-iris  --alpha --out dist/overlays/TOG-Transition-Sting-Iris.webm
$R transition-bars  --alpha --out dist/overlays/TOG-Transition-Sting-Bars.webm
$R transition-light --alpha --out dist/overlays/TOG-Transition-Sting-Light.webm
$R corner-logo --alpha --out dist/overlays/TOG-Corner-Logo-3D.webm
$R lower-third --alpha --out dist/overlays/TOG-Lower-Third-3D.webm
$R motion-bg --crf 30 --out dist/backgrounds/TOG-Motion-Background.webm
$R motion-bg --query v=dark --crf 30 --out dist/backgrounds/TOG-Motion-Background-Dark.webm
# Packaging (run after rendering)
python3 tools/build_freeshow.py
python3 tools/verify_import.py
python3 tools/build_obs.py
python3 tools/build_site.py
