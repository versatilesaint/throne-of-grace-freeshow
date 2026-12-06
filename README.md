# Throne of Grace · FreeShow & OBS Kit

3D animated overlays, motion backgrounds and ready-to-import FreeShow templates for Throne of Grace (RCCG).

**Live page:** published from the `docs/` folder with GitHub Pages. It has previews, one-click downloads and the setup guide.
**Projection PC:** download `docs/downloads/Throne-of-Grace-FreeShow-Kit.zip` once and import it. Nothing needs the internet after that.

## What's in the kit

| FreeShow item | Type | What it is |
|---|---|---|
| TOG Intro Sting | Overlay | 7 s 3D logo fly-in with light burst, ribbons and sparks. Clears itself. |
| TOG Transition Sting | Overlay | 2.5 s brand-colour wipe. The screen is fully covered at about 1.2 s. |
| TOG Intro Sting – Crown Rise | Overlay | 6 s: a gold light pillar on a glowing grid; the logo rises through it. Clears itself. |
| TOG Intro Sting – Glass Panels | Overlay | 6 s: red, gold and navy glass panels swing open to reveal the logo. Clears itself. |
| TOG Intro Sting – Welcome Reveal | Overlay | 5 s: calm spotlight, the logo, "Welcome" and "Hessle". Clears itself. |
| TOG Transition Sting – Gold Iris | Overlay | 2 s gold-and-green iris. Fully covered 0.65–1.25 s (cut at about 1.0 s). |
| TOG Transition Sting – Brand Bars | Overlay | 2.2 s: eight brand bars flip down and away. Fully covered 0.75–1.45 s (cut at about 1.1 s). |
| TOG Transition Sting – Light Sweep | Overlay | 1.8 s warm gold light flood. Fully covered 0.6–1.15 s (cut at about 0.9 s). |
| TOG Corner Logo 3D | Overlay | 12 s seamless 3D logo loop, top-right. |
| TOG Corner Logo (Static) | Overlay | The same logo as a still PNG. |
| TOG Lower Third | Overlay | Animated 3D bar with editable name and title. |
| TOG Lyrics | Song template | Motion background with large lyrics. |
| TOG Lyrics – Livestream | Song template | Transparent background with a lower lyrics bar. |
| TOG Scripture / – Motion / – Livestream | Scripture templates | Use FreeShow's `{scripture_text}` and `{scripture_reference}` values. |
| TOG Announcement, TOG Sermon, TOG Welcome | Presentation templates | Branded title cards. |

## Camera frames

17 camera layouts (#76–93, #239–241) in two looks, Bold 3D and Flat: `docs/media/frames/`, all of them in
`docs/downloads/Throne-of-Grace-Camera-Frames.zip`, FreeShow overlays in `docs/downloads/frames/`, and a ready
`TOG Frame • …` scene for each in the OBS collection. They are rendered from the broadcast studio's own renderer
(`adminTHRONEOFGRACE/tog-broadcast`, `packages/core/frames.ts`), so the windows match the live control page exactly:

```bash
bun tools/export_frame_geometry.ts ../tog-broadcast > frames/frames.json
node tools/render_frames.mjs http://127.0.0.1:8787     # with tog-broadcast running under `wrangler dev`
```

## OBS livestream kit

`docs/downloads/Throne-of-Grace-OBS-Kit.zip` contains a ready-made OBS scene collection (Windows and Mac versions) with 11 scenes (four intros), the brand stinger set as the scene transition plus three more stingers to choose from, nested corner-logo and lower-third overlays, and a browser-source countdown (`obs/countdown.html`; edit the service times at the top). Unzip it to `C:\ThroneOfGrace` or `/Users/Shared/ThroneOfGrace`, then use **Scene Collection → Import**. Full steps are in `obs/OBS-README.txt`.

Import into FreeShow with **File → Import → More options → Template / Overlay** (FreeShow 1.6.7+). The full guide is on the Pages site and in `KIT-README.txt`.

## Rebuilding (only if you change the designs)

Requires Node 18+, Playwright (Chromium), ffmpeg, Python 3 and ImageMagick.

```bash
./tools/build-media.sh           # renders src/scenes/*.html → dist/ (videos + stills)
python3 tools/build_freeshow.py  # packs dist/ → dist/freeshow/*.fstemplate|*.fsoverlay
python3 tools/verify_import.py   # replays FreeShow's import logic (Windows + Mac paths)
python3 tools/build_obs.py       # builds the OBS kit (scene collections + zip)
python3 tools/build_site.py      # assembles docs/ (Pages site + offline kit zip)
```

- `src/assets/logo.png` is the master logo. Replace it to update everything.
- Each scene in `src/scenes/` is a 3D HTML/CSS animation. Every scene exposes `renderAt(t)`, so the renderer captures frames deterministically.
- Preview frames without rendering a whole video: `node tools/render.mjs intro --frames 1,2.5,4`.
