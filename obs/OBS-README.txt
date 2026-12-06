THRONE OF GRACE · OBS KIT
=========================

Everything for the livestream in OBS Studio (version 30 or newer recommended), on Windows or Mac.
Nothing needs the internet once it's set up.

1. PUT THE FOLDER IN PLACE
--------------------------
Unzip, then move the "ThroneOfGrace" folder so it is exactly here:

  Windows:  C:\ThroneOfGrace
  Mac:      /Users/Shared/ThroneOfGrace   (Finder > Go > Go to Folder… > /Users/Shared)

(If you put it somewhere else, OBS shows a "Missing Files" window when you open the scenes.
 Click "Search Directory…", pick the folder, then "Apply". Everything relinks.)

2. CHECK THE CANVAS SIZE
------------------------
OBS > Settings > Video: Base (Canvas) Resolution 1920x1080. The scenes are laid out for 1080p.

3. IMPORT THE SCENES
--------------------
OBS > Scene Collection > Import
  Click "…" and choose "Throne of Grace OBS Scenes (Windows).json"
  (or the Mac one), tick it, click Import.
Then choose it from Scene Collection > Throne of Grace.

4. CONNECT YOUR CAMERAS (once)
------------------------------
Double-click "Camera 1" (in "TOG • Live") and pick your main camera. Do the same for
"Camera 2", "Camera 3", "Camera 4", "Slides" and "Guest" if you have them (any scene that
uses them, e.g. "TOG Frame • Quad Multi-Camera"). Every scene shares the same cameras.
These names match the broadcast control page (Settings > Camera frames in OBS), so its
automatic camera placement works with this collection as it is.

5. SET YOUR SERVICE TIMES (once)
--------------------------------
Open countdown.html in Notepad (Windows) or TextEdit (Mac) and edit the lines near the top:
   { day: 0, time: "09:00", name: "Sunday Service" },
   day: 0 = Sunday, 1 = Monday … 6 = Saturday · time is the 24-hour clock.
Save, then in OBS right-click "Countdown" > Refresh.

WHAT'S IN THE SCENE COLLECTION
------------------------------
TOG • Starting Soon     Motion background, 3D logo and a live countdown to the next service.
TOG • Intro             The 3D intro sting, which lands on the Welcome slide.
TOG • Intro (Crown Rise) / (Glass Panels) / (Welcome Reveal)
                        Three more intro stings, each landing on the Welcome slide.
TOG • Live              Camera with the 3D corner logo. The lower third is hidden; click its
                        eye icon to show it.
TOG • Sermon            Camera, corner logo and lower third shown.
TOG • Sermon Title      Sermon title card (double-click the texts to edit).
TOG • Announcements     Announcement card (double-click the texts to edit).
TOG • Be Right Back     Dark motion background with the logo.
TOG • Ending            "Thank you for worshipping with us" over the Welcome slide.
TOG Frame • …           17 camera frames (Full, Picture-in-Picture, Dual, Split, Triple, Quad,
                        Camera + Scripture / Lyrics / Presentation / Announcement / Countdown,
                        Interview, Guest Video Call, Vertical, Live Border, Corners, Multi-Camera ID).
                        Cameras are already placed under the windows; labels and text are
                        editable. The Flat look of each frame is in media/frames/flat.
[Overlay] Lower Third   Edit the speaker name and title HERE. It updates in every scene.
[Overlay] Corner Logo   The 3D logo used in every scene.

The scene transition is already set to "TOG Stinger", the brand-colour wipe. OBS cuts to
the new scene at 1.2 s, while the screen is fully covered.
Three more stingers are in the transition list (the drop-down under Scene Transitions);
pick one there to use it instead:
   TOG Stinger – Gold Iris      gold-and-green iris, cuts at 1000 ms
   TOG Stinger – Brand Bars     brand bars flip down and away, cuts at 1100 ms
   TOG Stinger – Light Sweep    warm gold light flood, cuts at 900 ms
To set one up by hand: Scene Transitions > + > Stinger > choose the file in media/overlays
(TOG-Transition-Sting.webm, -Iris, -Bars or -Light), Transition Point Type: Time, and the
Transition Point above (1200 ms for the original).

ADDING FREESHOW LYRICS AND SCRIPTURE TO THE STREAM
--------------------------------------------------
Best: NDI (no extra cables).
  1. Install the free DistroAV plugin for OBS (and the NDI runtime it asks for).
  2. In FreeShow, add a second output, turn on NDI for it, and use the
     "TOG Lyrics – Livestream" / "TOG Scripture – Livestream" templates on that output
     (transparent background).
  3. In OBS, add an "NDI Source" to "TOG • Live" above Camera and pick the FreeShow output.
Simple alternative: add a "Window Capture" of the FreeShow output window, and use a
Chroma Key or Luma Key filter if you need to remove its background.
