"""Finding 5: track the five lights in the 10 pm footage and measure each gap's share of the row.

Usage: python video_spacing.py path/to/video.mp4
Frames are sampled at 10 fps; bright compact points above the city-light band are kept; frames with exactly
five lights give the four gap shares. -> results/video_gaps.json ([t, g1, g2, g3, g4, row_px, cx, cy])"""
import sys, os, glob, json, subprocess, numpy as np
from PIL import Image
from scipy import ndimage as nd
src = sys.argv[1]; os.makedirs("data/frames", exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "fps=10,format=gray", "data/frames/%05d.png", "-y"], check=True)
out = []
for i, f in enumerate(sorted(glob.glob("data/frames/*.png"))):
    a = np.asarray(Image.open(f)).astype(float)
    m = (a > np.percentile(a, 99.0)) & (a > 70); lab, n = nd.label(m)
    if not n: continue
    cs = nd.center_of_mass(m, lab, range(1, n + 1)); sz = nd.sum(m, lab, range(1, n + 1))
    ys = np.array([c[0] for c in cs]); hist = np.bincount(ys.astype(int), minlength=a.shape[0])
    dens = np.convolve(hist, np.ones(25), "same"); band = np.where(dens >= max(6, dens.max() * 0.35))[0]
    top = band.min() if len(band) else a.shape[0]
    sky = sorted((c[1], c[0]) for c, s in zip(cs, sz) if c[0] < top - 12 and s <= 60)
    if len(sky) != 5: continue
    x = np.array([p[0] for p in sky]); y = np.array([p[1] for p in sky]); d = np.hypot(np.diff(x), np.diff(y))
    out.append([i / 10] + list(np.round(d / d.sum(), 3)) + [round(float(d.sum()), 1), round(float(x.mean()), 1), round(float(y.mean()), 1)])
V = np.array(out); med = np.median(V[:, 1:5], 0); V = V[np.abs(V[:, 1:5] - med).max(1) < 0.06]
json.dump(V.tolist(), open("results/video_gaps.json", "w"))
print(f"{len(V)} five-light frames; gap shares {np.round(med,3)}; max deviation {np.abs(V[:,1:5]-med).max():.3f}; row width {V[:,5].min():.0f}-{V[:,5].max():.0f}px")
