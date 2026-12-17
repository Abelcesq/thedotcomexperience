# THE DOTX emblem

`thedotx-emblem.png` (851 × 921) is the black-and-white emblem as re-lettered on 2026-12-17:

- top-left arc: **THE DOTX** (was "THE DOT COM")
- top-right arc: **THE DOT COM** (was "EXPERIENCE")
- bottom arcs and the word "THE": unchanged
- **www.thedotx.com** added under "THE"; the canvas was extended downward to make room

`emblem-original.png` is the picture the CEO supplied (a 851 × 837 web image). `edit.py` is the
script that made the change: it erases only the two top words, sets the new ones on the same
curve in a matching bold face (Montserrat ExtraBold, narrowed to the original letter widths),
and adds the address in Montserrat Bold.

    python edit.py emblem-original.png thedotx-emblem.png 800 0.80

The script expects Pillow, NumPy and the Montserrat font files from `@fontsource/montserrat`
(the font path is set near the top). The result is only as sharp as the supplied picture; with
the original artwork file it could be redone at full quality.
