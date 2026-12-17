# Home page emblem video — how it was re-lettered

The home page video (`web/assets/dotx-cosmic-720.mp4` and `-1080.mp4`) is the original 7-second
colour animation with its lettering changed to match the current emblem
(`content/images/emblem/thedotx-emblem.png`):

| Place | Before | Now |
|---|---|---|
| Top-left arc | THE DOT COM | **THE DOTX** |
| Top-right arc | EXPERIENCE | **THE DOT COM** |
| Under the bottom icon | (nothing) | **THE** |
| Below that | tiny "EXPERIENCE THE EXPERIENCE" | **www.thedotx.com** in bold |

Unchanged: both bottom "EXPERIENCE" arcs, the small "WWW.THEDOTX.COM" inside the rings, the artwork and
the motion. The finished emblem is then held for 10 seconds before the video loops (17 seconds in all).

## How

The emblem fades in and grows during the first four seconds, so the work is done frame by frame:

1. `track.py` measured the emblem's size and visibility in each of the 210 frames → `track.json`.
2. `relabel.py` removes the old words from every frame (filling in the background behind them), then
   draws the new words at that frame's size and visibility. Lettering is Montserrat ExtraBold, narrowed
   and weighted to match the video's own letters (measured: same height, same ink coverage within 3%,
   same near-white core with a soft green edge).
3. It writes both video sizes and the poster image (`web/assets/hero-poster.jpg`, which is also the
   social-share image and the welcome-email logo).

## To run it again

The untouched 7-second source is no longer in `web/assets/`; recover it from git history:

```
git show 35538a9^:web/assets/dotx-cosmic-logo.mp4 > orig.mp4
npm install @fontsource/montserrat          # the font files
pip install numpy opencv-python-headless pillow
python relabel.py orig.mp4 out              # add --preview for sample frames only
```

Needs `ffmpeg` on the path. Outputs `out-1080.mp4`, `out-720.mp4`, `out-poster.jpg`, `out-final.png`.
When the video files change, raise the `?v=` number on the three references in `web/index.html` so
browsers fetch the new files instead of a cached copy.
