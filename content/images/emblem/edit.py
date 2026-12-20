"""Re-letter the emblem: top-left arc -> THE DOTX, top-right arc -> THE DOT COM,
and add www.thedotx.com under the bottom word. Usage: python edit.py src.png out.png"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
WEIGHT = int(sys.argv[3]) if len(sys.argv) > 3 else 800
XS = float(sys.argv[4]) if len(sys.argv) > 4 else 0.80     # horizontal scale: the emblem's letters are narrower than the font's
FONT = '/tmp/claude-0/s/349514181906/scratchpad/map/node_modules/@fontsource/montserrat/files/montserrat-latin-%d-normal.woff' % WEIGHT

# geometry measured from the artwork
CX, CY, RING = 406.1, 385.4, 282.7          # centre and radius of the solid ring
R_IN, R_OUT = 305.0, 342.2                  # the top lettering sits between these radii
CAP = R_OUT - R_IN                          # letter height
LEFT_SPAN, RIGHT_SPAN = (102.25, 166.75), (14.0, 77.5)  # angles the two top words occupied
ERASE = [(100.3, 169.4), (10.6, 79.8)]      # a little wider, up to the gaps beside the icons
SS = 4                                      # draw the new lettering at 4x and shrink, for smooth edges

src = Image.open(SRC).convert('RGB')
W, H = src.size
a = np.asarray(src).astype(np.float32)
ys, xs = np.mgrid[0:H, 0:W]
r = np.hypot(xs - CX, ys - CY)
ang = np.degrees(np.arctan2(CY - ys, xs - CX)) % 360
lum = a.mean(2)

# ---- background: estimated locally from the artwork's own dark pixels, with matching grain
dark = (lum < 70)
def gblur(arr, sigma):
    k = int(sigma * 3) + 1
    x = np.arange(-k, k + 1); g = np.exp(-x * x / (2.0 * sigma * sigma)); g /= g.sum()
    pad = np.pad(arr.astype(np.float32), ((k, k), (k, k)), mode='edge')
    tmp = np.apply_along_axis(lambda m: np.convolve(m, g, mode='valid'), 1, pad)
    return np.apply_along_axis(lambda m: np.convolve(m, g, mode='valid'), 0, tmp).astype(np.float32)
wsum = gblur(dark.astype(np.float32), 14) + 1e-4
local_bg = np.stack([gblur(a[..., c] * dark, 14) / wsum for c in range(3)], -1)
bg_std = a[dark & (r > RING + 100)].std(0)
bg_mean = a[dark & (r > RING + 100)].mean(0)
rng = np.random.default_rng(7)
def grain(shape):
    n = rng.normal(0, 1, shape).astype(np.float32)
    n = gblur(n, 3.0); n = n / (n.std() + 1e-6)          # the artwork's black is smooth, so only a faint, soft variation
    return n[..., None] * bg_std * 0.22
def background(shape):          # kept for the extension below the artwork
    return np.clip(bg_mean + grain(shape), 0, 255)

# ---- 1. erase the two top words (only the lettering band, only between the icons)
before_white = int((lum > 128).sum())
WHITE = a[lum > 245].mean(0)                     # the artwork's own white, before anything is changed
mask = np.zeros((H, W), bool)
for a0, a1 in ERASE:
    mask |= (r > R_IN - 7) & (r < R_OUT + 9) & (ang > a0) & (ang < a1)
protected_white = int(((lum > 128) & ~mask).sum())
soft = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255.0
soft = np.maximum(soft, mask[..., None].astype(np.float32))          # fully cover inside, feather just outside
# feathering must not fade the ring or the icons: limit it to the band plus a hair
limit = ((r > R_IN - 10) & (r < R_OUT + 12))[..., None]
soft = np.where(limit, soft, 0)
a = a * (1 - soft) + np.clip(local_bg + grain((H, W)), 0, 255) * soft

# ---- 2. clean the cropped strip under the bottom word and add room for the web address
BASE_Y = 829                                   # everything below the bottom word's baseline
EXTRA = 84
H2 = H + EXTRA
ref = local_bg[BASE_Y - 14:BASE_Y - 2].mean(0)                       # per-column colour just above the cut
ref = np.stack([np.convolve(np.pad(ref[:, c], 25, mode='edge'), np.ones(51) / 51, mode='valid') for c in range(3)], -1)
canvas = np.empty((H2, W, 3), np.float32)
canvas[:BASE_Y] = a[:BASE_Y]
canvas[BASE_Y:] = np.clip(ref[None, :, :] + grain((H2 - BASE_Y, W)), 0, 255)
# soften the join over a few rows
for i, y in enumerate(range(BASE_Y - 6, BASE_Y)):
    t = (i + 1) / 7.0
    row_dark = (a[y].mean(-1) < 70)[:, None]
    canvas[y] = np.where(row_dark, a[y] * (1 - t) + (ref + grain((1, W))[0]) * t, a[y])

# ---- 3. new lettering, drawn large then reduced
font = ImageFont.truetype(FONT, int(round(CAP / 0.703 * SS)))
layer = Image.new('L', (W * SS, H2 * SS), 0)
RMID = (R_IN + CAP / 2) * SS
GAP = 5.4 * SS            # measured ink-to-ink gap between letters
WORDGAP = 19.0 * SS       # measured gap between words

def ink(ch):
    b = font.getbbox(ch, anchor='ls')
    return b[0] * XS, b[2] * XS            # left and right ink edges relative to the pen, after narrowing

def arc(text, centre_deg):
    """Set text along the arc, letters upright with their tops outward, reading clockwise."""
    widths = [(ink(c)[1] - ink(c)[0]) if c != ' ' else None for c in text]
    total = 0.0
    for i, wd in enumerate(widths):
        if wd is None: continue
        total += wd
        if i + 1 < len(text): total += (WORDGAP if text[i + 1] == ' ' else GAP)
    start = math.radians(centre_deg) + (total / 2) / RMID
    pos = 0.0
    box = int(font.size * 2.4)
    for i, ch in enumerate(text):
        if ch == ' ': continue
        wd = widths[i]; l, rr = ink(ch)
        th = start - (pos + wd / 2) / RMID
        g = Image.new('L', (box, box), 0)
        ImageDraw.Draw(g).text((box / 2, box / 2), ch, font=font, fill=255, anchor='ls')
        g = g.resize((max(1, int(round(box * XS))), box), Image.LANCZOS)          # narrow the letter
        gx = Image.new('L', (box, box), 0)
        # put the centre of the ink on the middle of the square, baseline on the middle row
        gx.paste(g, (int(round(box / 2 - (box / 2 * XS) - (l + rr) / 2)), 0))
        gx = gx.rotate(math.degrees(th) - 90, resample=Image.BICUBIC)
        px = CX * SS + R_IN * SS * math.cos(th); py = CY * SS - R_IN * SS * math.sin(th)
        layer.paste(255, (int(round(px - box / 2)), int(round(py - box / 2))), gx)
        pos += wd + ((WORDGAP if (i + 1 < len(text) and text[i + 1] == ' ') else GAP))
    return math.degrees(total / RMID)

span1 = arc('THE DOTX', sum(LEFT_SPAN) / 2)        # centred where THE DOT COM was
span2 = arc('THE DOT COM', 45.5)                   # centred between the top and right icons
t_left = t_right = 0.0

# ---- 4. the web address under the bottom word, same typeface
URL_FONT = FONT.replace('-%d-' % WEIGHT, '-700-')
url_font = ImageFont.truetype(URL_FONT, int(round(38 * SS)))
UXS = 1.0
d = ImageDraw.Draw(layer)
URL = 'www.thedotx.com'
ut = url_font.size * 0.02
def uadv(c): return url_font.getlength(c) * XS + ut
uw = sum(uadv(c) for c in URL) - ut
ubox_h = int(url_font.size * 1.6)
strip = Image.new('L', (int(sum(url_font.getlength(c) for c in URL) + url_font.size * 1.8), ubox_h), 0)
sd = ImageDraw.Draw(strip); sx = url_font.size * 0.25
for c in URL:
    sd.text((sx, url_font.size * 1.1), c, font=url_font, fill=255, anchor='ls'); sx += url_font.getlength(c) + url_font.size * 0.035
bb = strip.getbbox(); strip = strip.crop((bb[0], 0, bb[2], ubox_h))
strip = strip.resize((int(round(strip.width * UXS)), ubox_h), Image.LANCZOS)
uw = strip.width
base_y = (BASE_Y + 22) * SS + (url_font.getbbox('h', anchor='ls')[1] * -1)                # top of the tall letters sits 21px under the word above
layer.paste(255, (int(round(404.5 * SS - uw / 2)), int(round(base_y - url_font.size * 1.1))), strip)

small = np.asarray(layer.resize((W, H2), Image.LANCZOS)).astype(np.float32)[..., None] / 255.0
small = np.asarray(Image.fromarray((small[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.45))).astype(np.float32)[..., None] / 255.0   # match the artwork's slight softness
white = WHITE
out = canvas * (1 - small) + white * small
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)

print(f'size {W}x{H2}; background {bg_mean.round(1)} ±{bg_std.round(1)}; white {white.round(0)}')
print(f'letter height {CAP:.1f}px, font {font.size / SS:.1f}px, weight {WEIGHT}, narrowed to {XS:.2f}')
print(f'THE DOTX covers {span1:.1f} degrees (centred at {sum(LEFT_SPAN) / 2:.1f}); THE DOT COM covers {span2:.1f} degrees, centred at 45.5 (free arc is about 10.6 to 79.8)')
print(f'white pixels kept outside the erased band: {protected_white} of {before_white} before')
print(f'web address: {uw / SS:.0f}px wide, font {url_font.size / SS:.1f}px')
