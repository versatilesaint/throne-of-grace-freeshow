THRONE OF GRACE · FREESHOW & OBS KIT
====================================

What's inside
-------------
freeshow/      Import files for FreeShow (templates + overlays, backgrounds included)
overlays/      Transparent 3D videos (.webm) and PNGs
backgrounds/   Motion backgrounds (.webm) and still backgrounds (1080p and 4K)
camera-frames/ 17 camera layouts (split screen, picture-in-picture, quad...), Bold 3D and Flat.
               FreeShow versions are in freeshow/frames. See camera-frames/READ ME.txt
OBS            The OBS livestream kit is a separate download on the Broadcast Kit website
               (Throne-of-Grace-OBS-Kit.zip): scenes, stinger, countdown and camera-frame scenes.

Works on Windows and Mac. Nothing needs the internet once it's set up.

One-time setup (projection PC)
------------------------------
1. Unzip this folder somewhere permanent, e.g. Documents.
2. FreeShow > File > Import > More options > Template
   Select all the .fstemplate files in the "freeshow" folder.
3. FreeShow > File > Import > More options > Overlay
   Select all the .fsoverlay files in the "freeshow" folder.
4. Templates tab: right-click "TOG Lyrics" and set it as the default template for songs.
   Scripture drawer: choose "TOG Scripture" as the Scripture template.

Imported an earlier version and Scripture still looks like FreeShow's default?
Templates tab: delete the old "TOG Scripture", "TOG Scripture - Motion" and
"TOG Scripture - Livestream", import the three Scripture .fstemplate files again,
then pick "TOG Scripture" in the Scripture drawer once more.

Using it in service
-------------------
- TOG Intro Sting       Click to open the service. Plays once (7 s) and clears itself.
- TOG Transition Sting  Click, then change your slide about 1 second later, while
                        the screen is fully covered. Clears itself after 2.5 s.
- More intro stings     Crown Rise (6 s), Glass Panels (6 s), Welcome Reveal (5 s).
                        Each plays once and clears itself.
- More transitions      Gold Iris (2 s, cut at ~1.0 s), Brand Bars (2.2 s, cut at ~1.1 s),
                        Light Sweep (1.8 s, cut at ~0.9 s).
- TOG Corner Logo 3D    Leave on as a watermark (12 s seamless loop).
- TOG Lower Third       Edit the two text lines (name, title), then click to show it.
- Livestream templates  "TOG Lyrics - Livestream" and "TOG Scripture - Livestream" have
                        no background, for an output that is keyed over the camera.

If your FreeShow has no "Overlay" option under Import
-----------------------------------------------------
Update FreeShow, or build the overlay by hand: Overlays tab > New > add a Media item
and choose the .webm file from the "overlays" folder.

4K output
---------
Every still background is in backgrounds/4K. Edit a template and set its background
to the 4K file.
