THRONE OF GRACE · CAMERA FRAMES
===============================

17 camera layouts, each in two looks:
  bold/   Bold 3D (gold bevel frames on an emerald-to-navy panel)
  flat/   Flat (clean single-line frames on a solid panel)

Every frame is a transparent 1920x1080 image with see-through windows. Your cameras go UNDER it.
"Live Camera Border" is a looping transparent video (.webm) instead of an image.
freeshow/  The same frames as FreeShow overlays (File > Import > More options > Overlay).
frames.json  The exact window positions (x, y, width, height in 1920x1080 pixels) for every frame.

Window positions are also shown on the Broadcast Kit website under each frame.
In OBS: put the frame above the cameras, then for each camera use Edit Transform:
  Position = X, Y · Bounding Box Type = Scale to outer bounds · Bounding Box Size = width x height
  · tick "Crop to Bounding Box" (OBS 31 and newer).
Easier: the OBS kit already has a "TOG Frame • …" scene for every frame with the cameras placed.

For services, use the live versions on the broadcast control page (Templates > 6. Camera overlays):
labels, sizes, margins and the look can be changed on the spot, and with Settings > Camera frames in OBS >
Automatic placement, the FreeShow link moves the OBS cameras under the windows for you.

Frames: #76 Full Camera · #80 Picture-in-Picture · #81 Dual · #82 Triple · #83 Split Screen · #84 Vertical (9:16)
        #86 Camera + Scripture · #87 Camera + Lyrics · #88 Camera + Presentation · #89 Interview / Testimony
        #90 Guest Video Call · #91 Live Camera Border · #92 Corners · #93 Multi-Camera ID (labels only)
        #239 Quad Multi-Camera · #240 Camera + Announcement · #241 Camera + Countdown
