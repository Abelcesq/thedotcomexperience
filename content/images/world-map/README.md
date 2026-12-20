# THE DOTX world-map image

`thedotx-world-map.png` (and the smaller `.jpg`) is the dotted, glowing world map with three
straight lines of text: "THE DOTX", "THE DOT COM EXPERIENCE — EXPERIENCE THE EXPERIENCE", and
"www.thedotx.com" under the light line. 2400 × 1738 pixels.

It was built on 2026-12-17 to replace an earlier version whose name arched over the map. The
map is drawn from public-domain Natural Earth data; the lights follow major cities.

To change the wording or size and rebuild:

    npm i d3-geo@3 d3-array@3 topojson-client@3 world-atlas@2 @fontsource/montserrat playwright
    node build.js thedotx-world-map.png 2400

The text lines are near the top of the page script inside `build.js` (LINE1, LINE2, URL). All
three lines share one font (Montserrat Bold) and one size, set so the longest line fits.
