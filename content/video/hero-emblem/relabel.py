"""Re-letter the home page emblem video to match the new emblem.

  top-left arc  : THE DOT COM  ->  THE DOTX
  top-right arc : EXPERIENCE   ->  THE DOT COM
  under the bottom icon: adds THE, then www.thedotx.com (replacing the tiny old caption)

The emblem fades in and grows during the first four seconds, so the old words are removed and the
new ones drawn frame by frame, following the emblem's measured size and visibility (track.json).

Usage: python relabel.py orig.mp4 out_prefix [--preview]
"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
PREVIEW = '--preview' in sys.argv
FDIR = os.environ.get('MONTSERRAT_DIR', 'node_modules/@fontsource/montserrat/files/') + '/'
F800, F700 = FDIR + 'montserrat-latin-800-normal.woff', FDIR + 'montserrat-latin-700-normal.woff'

W = H = 1080
CX = CY = 539.5
R_IN, CAP = 342.8, 17.8            # the ring lettering: inner radius and letter height
MINT = np.array([222, 245, 206], np.float32)
XS, GAP, WORDGAP = 0.82, 3.45, 14.6     # letter narrowing and spacing measured from the video's own lettering
SS = 6
HOLD = 300                         # frames added at the end (10 seconds)

# ---------------------------------------------------------------- the emblem's size and visibility
trk = json.load(open('track.json'))
N = len(trk)
scale = np.array([t['scale'] for t in trk], np.float32)
scale[:31] = 0.80
k = np.ones(9, np.float32) / 9
scale = np.convolve(np.pad(scale, 4, mode='edge'), k, mode='valid')
scale = np.maximum.accumulate(scale); scale[124:] = 1.0; scale = np.minimum(scale, 1.0)
tt = np.arange(N) / 30.0
alpha = np.clip((tt - 1.10) / 2.60, 0, 1) ** 1.0
alpha[:31] = 0

# ---------------------------------------------------------------- new lettering (drawn once, at final size)
def font(path, px): return ImageFont.truetype(path, int(round(px * SS)))
ring_font = font(F800, CAP / 0.703)

def ink(f, ch, xs):
    b = f.getbbox(ch, anchor='ls'); return b[0] * xs, b[2] * xs

def glyph(f, ch, xs):
    """The letter on a square tile: ink centred left-to-right, baseline on the middle row."""
    box = int(f.size * 2.6)
    g = Image.new('L', (box, box), 0)
    ImageDraw.Draw(g).text((box / 2, box / 2), ch, font=f, fill=255, anchor='ls')
    g = g.resize((max(1, int(round(box * xs))), box), Image.LANCZOS)
    l, r = ink(f, ch, xs)
    t = Image.new('L', (box, box), 0)
    t.paste(g, (int(round(box / 2 - (box / 2 * xs) - (l + r) / 2)), 0))
    return t, box

def layout(f, text, xs):
    widths = [(ink(f, c, xs)[1] - ink(f, c, xs)[0]) if c != ' ' else None for c in text]
    pos, out = 0.0, []
    for i, c in enumerate(text):
        if c == ' ': continue
        out.append((c, pos + widths[i] / 2)); pos += widths[i]
        if i + 1 < len(text): pos += (WORDGAP if text[i + 1] == ' ' else GAP) * SS
    total = pos - ((WORDGAP if False else GAP) * SS if text[-1] != ' ' and False else 0)
    # remove the trailing gap that was added after the last letter
    last_i = max(i for i, c in enumerate(text) if c != ' ')
    total = out[-1][1] + widths[last_i] / 2
    return out, total

layer = Image.new('L', (W * SS, H * SS), 0)

def arc(text, centre_deg):
    """Letters upright with their tops outward, reading clockwise (as on the top half of the ring)."""
    items, total = layout(ring_font, text, XS)
    rmid = (R_IN + CAP / 2) * SS
    start = math.radians(centre_deg) + (total / 2) / rmid
    for ch, mid in items:
        th = start - mid / rmid
        t, box = glyph(ring_font, ch, XS)
        t = t.rotate(math.degrees(th) - 90, resample=Image.BICUBIC)
        px = CX * SS + R_IN * SS * math.cos(th); py = CY * SS - R_IN * SS * math.sin(th)
        layer.paste(255, (int(round(px - box / 2)), int(round(py - box / 2))), t)
    return math.degrees(total / rmid)

def straight(text, cx, baseline_y):
    items, total = layout(ring_font, text, XS)
    for ch, mid in items:
        t, box = glyph(ring_font, ch, XS)
        layer.paste(255, (int(round(cx * SS - total / 2 + mid - box / 2)), int(round(baseline_y * SS - box / 2))), t)
    return total / SS

span_left = arc('THE DOTX', 135.0)
span_right = arc('THE DOT COM', 45.0)
THE_BASE = 959.0
the_w = straight('THE', CX, THE_BASE)

BOLD = int(os.environ.get('BOLD', '2'))          # extra stroke weight, in 1/6 px on each side
big = np.asarray(layer)
if BOLD: big = cv2.dilate(big, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * BOLD + 1, 2 * BOLD + 1)))
text_a = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
text_a = cv2.GaussianBlur(text_a, (0, 0), 0.35)
# the video's letters have a near-white core and a soft green edge: build the same two tones
core = cv2.erode(big, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * 4 + 1, 2 * 4 + 1)))
core_a = cv2.GaussianBlur(cv2.resize(core, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0, (0, 0), 0.6)
core_f = np.clip(core_a / np.maximum(text_a, 1e-3), 0, 1)
CORE = np.array([231, 248, 236], np.float32); EDGE = np.array([206, 244, 168], np.float32)
text_rgb = EDGE + (CORE - EDGE) * core_f[..., None]

# the web address: white, bold, with a soft dark halo so it reads over the nebula
url_layer = Image.new('L', (W * 4, H * 4), 0)
uf = ImageFont.truetype(F700, 39 * 4); URL = 'www.thedotx.com'; ut = 1.4 * 4
uw = sum(uf.getlength(c) for c in URL) + ut * (len(URL) - 1)
x = (W * 4 - uw) / 2; URL_BASE = 1002
d = ImageDraw.Draw(url_layer)
for c in URL:
    d.text((x, URL_BASE * 4), c, font=uf, fill=255, anchor='ls'); x += uf.getlength(c) + ut
url_a = cv2.resize(np.asarray(url_layer), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
url_shadow = np.clip(cv2.GaussianBlur(url_a, (0, 0), 7) * 1.6, 0, 1) * 0.75
URL_WHITE = np.array([240, 247, 243], np.float32); URL_DARK = np.array([3, 8, 18], np.float32)

# ---------------------------------------------------------------- what to erase (from the final frame)
cap = cv2.VideoCapture(SRC); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
assert len(frames) == N, (len(frames), N)
last = cv2.cvtColor(frames[-1], cv2.COLOR_BGR2RGB).astype(np.float32)
ys, xs_ = np.mgrid[0:H, 0:W]
rr = np.hypot(xs_ - CX, ys - CY); ang = np.degrees(np.arctan2(CY - ys, xs_ - CX)) % 360
Rc, Gc, Bc = last[..., 0], last[..., 1], last[..., 2]
lettering = (Gc > 120) & (Gc > Bc + 4) & (Rc > 95)                       # mint, including soft edges
sector = (rr > R_IN - 5) & (rr < R_IN + CAP + 6) & (((ang > 116.5) & (ang < 153.5)) | ((ang > 29.5) & (ang < 60.5)))
word_mask = (lettering & sector).astype(np.uint8) * 255
word_mask = cv2.dilate(word_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
word_mask &= ((rr > R_IN - 7) & (rr < R_IN + CAP + 8)).astype(np.uint8) * 255     # never reach the rings
old_caption = np.zeros((H, W), np.uint8); old_caption[981:1006, 436:646] = 255

def scaled(img, s, interp):
    if abs(s - 1.0) < 1e-4: return img
    M = np.float32([[s, 0, CX * (1 - s)], [0, s, CY * (1 - s)]])
    return cv2.warpAffine(img, M, (W, H), flags=interp)

def process(i, bgr):
    s, a = float(scale[min(i, N - 1)]), float(alpha[min(i, N - 1)])
    out = bgr
    if a > 0.004:
        m = scaled(word_mask, s, cv2.INTER_LINEAR)
        m = (m > 40).astype(np.uint8) * 255
        if s < 0.999: m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        out = cv2.inpaint(out, m, 4, cv2.INPAINT_TELEA)
    t = i / 30.0
    if t >= 5.2:
        out = cv2.inpaint(out, old_caption, 4, cv2.INPAINT_TELEA)
    rgb = cv2.cvtColor(out, cv2.COLOR_BGR2RGB).astype(np.float32)
    if a > 0.004:
        ta = scaled(text_a, s, cv2.INTER_LINEAR)[..., None] * a
        rgb = rgb * (1 - ta) + scaled(text_rgb, s, cv2.INTER_LINEAR) * ta
    ua = float(np.clip((t - 5.4) / 0.9, 0, 1))
    if ua > 0:
        sh = url_shadow[..., None] * ua; rgb = rgb * (1 - sh) + URL_DARK * sh
        fa = url_a[..., None] * ua; rgb = rgb * (1 - fa) + URL_WHITE * fa
    return np.clip(rgb, 0, 255).astype(np.uint8)

_bg = np.array([24, 39, 59], np.float32)
_old = np.clip((last[..., 1] - 39) / (246 - 39), 0, 1) * (lettering & sector & (ang > 100))
_new = text_a * ((ang > 20) & (ang < 70) & (rr > 300) & (rr < 400))
print('ink of the old THE DOT COM: %.0f px | ink of the new THE DOT COM: %.0f px' % (_old.sum(), _new.sum()))
print(f'THE DOTX spans {span_left:.1f} deg centred at 135; THE DOT COM spans {span_right:.1f} deg centred at 45 (the old THE DOT COM spanned 31.4); THE is {the_w:.0f}px wide')
print('scale at frames 31,60,90,120,126:', [round(float(scale[i]), 3) for i in (31, 60, 90, 120, 126)], '| visibility:', [round(float(alpha[i]), 2) for i in (31, 60, 90, 120, 126)])

if PREVIEW:
    for i in (45, 66, 90, 110, 130, 170, 209):
        Image.fromarray(process(i, frames[i])).save(f'{OUT}-f{i:03d}.png')
    sys.exit(0)

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
    '-filter_complex', '[0:v]split=2[o1][o2];[o2]scale=720:720:flags=lanczos,unsharp=3:3:0.35:3:3:0[s2]',
    '-map', '[o1]', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT + '-1080.mp4',
    '-map', '[s2]', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT + '-720.mp4'],
    stdin=subprocess.PIPE)
final = None
for i in range(N):
    final = process(i, frames[i]); enc.stdin.write(final.tobytes())
for _ in range(HOLD):
    enc.stdin.write(final.tobytes())
enc.stdin.close(); enc.wait()
Image.fromarray(final).save(OUT + '-final.png')
Image.fromarray(final).save(OUT + '-poster.jpg', quality=90, optimize=True, progressive=True)
print('encoded', N + HOLD, 'frames')
