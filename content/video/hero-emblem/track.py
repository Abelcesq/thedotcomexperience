"""Measure, for every frame, how large and how visible the emblem is compared with the final frame."""
import numpy as np, cv2, json
CX, CY = 539.5, 539.5
cap = cv2.VideoCapture('orig.mp4'); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32))
N = len(frames); H, W = frames[0].shape
ys, xs = np.mgrid[0:H, 0:W]
r = np.hypot(xs - CX, ys - CY); ang = np.degrees(np.arctan2(CY - ys, xs - CX)) % 360
# use diagonal directions only, away from the four icons; lettering sits on the diagonals but is thin
clean = np.zeros_like(r, bool)
for c in (22, 68, 112, 158, 202, 248, 292, 338): clean |= (np.abs(((ang - c + 180) % 360) - 180) < 6)
rb = np.clip(r.astype(int), 0, 599)
cnt = np.bincount(rb[clean], minlength=600).astype(np.float32) + 1e-6
def profile(img):
    p = np.bincount(rb[clean], weights=img[clean], minlength=600) / cnt
    k = np.ones(41) / 41; bg = np.convolve(np.pad(p, 20, mode='edge'), k, mode='valid')
    return (p - bg)[100:460]                       # high-pass radial profile, r = 100..459
P_final = profile(frames[-1]); rr = np.arange(100, 460, dtype=np.float32)
out = []
for i, f in enumerate(frames):
    P = profile(f); best = (-1, 1.0, 0.0)
    for s in np.arange(0.40, 1.061, 0.004):
        T = np.interp(rr / s, rr, P_final, left=0, right=0)       # final profile shrunk by s
        d = float((T * T).sum())
        if d < 1e-3: continue
        corr = float((P * T).sum() / (np.sqrt((P * P).sum() * d) + 1e-6))
        if corr > best[0]: best = (corr, float(s), float((P * T).sum() / d))
    out.append({'i': i, 't': round(i / 30, 3), 'corr': round(best[0], 3), 'scale': round(best[1], 3), 'alpha': round(best[2], 3)})
json.dump(out, open('track.json', 'w'))
for o in out:
    if o['i'] % 6 == 0: print(o)
