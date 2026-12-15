"""Finding 1-2: ground-echo shadow behind the V, per scan and per 1-degree slice.

For each scan time, the 9 deg of view centred on the crowd position, from 2 to 80 km behind it, is scored as
  returned ground echoes / expected ground echoes   (expected = how often each cell was lit on the other
  evenings within +/-6 min), divided by the whole scan's lit fraction relative to those evenings.
Every evening is scored leave-one-out against the rest. Writes results/strip.json, bands.json, comb.json."""
import json, numpy as np, pandas as pd
from common import CROWD, MST, bearing_range, minutes
V = np.load("data/ref_cube.npy", allow_pickle=True)
T = [pd.Timestamp(t) - MST for t, _ in V]; G = np.stack([g for _, g in V])
lit = np.nan_to_num(G, nan=-99) >= 5
persist = lit.mean(0) > 0.3                       # reliable ground clutter
strip, comb = {}, {}
for slot, (la, lo) in CROWD.items():
    az, r = bearing_range(la, lo); sm = int(slot[:2]) * 60 + int(slot[3:])
    idx = {}
    for i, t in enumerate(T):
        if abs(minutes(t) - sm) <= 6 and (t.day not in idx or abs(minutes(t) - sm) < abs(minutes(T[idx[t.day]]) - sm)):
            idx[t.day] = i
    rr = slice(int(r) + 2, min(459, int(r) + 80))
    azs = [int(np.floor(az + d)) % 360 for d in range(-4, 5)]
    vals = {}
    for d, i in idx.items():
        oth = [j for dd, j in idx.items() if dd != d]; typ = lit[oth].mean(0)
        scene = (lit[i] & persist).sum() / persist.sum(); scene_typ = np.mean([(lit[j] & persist).sum() / persist.sum() for j in oth])
        exp = sum(typ[a, rr][persist[a, rr]].sum() for a in azs); obs = sum((lit[i, a, rr] & persist[a, rr]).sum() for a in azs)
        vals[d] = round(100 * obs / exp / (scene / scene_typ), 1)
    strip[slot] = vals
    if 13 in idx:  # evening of March 13 (MST)
        i = idx[13]; oth = [j for dd, j in idx.items() if dd != 13]; typ = lit[oth].mean(0)
        scene = (lit[i] & persist).sum() / persist.sum()
        beams = []
        for dd in range(-10, 11):
            a = int(np.floor(az + dd)) % 360; m = persist[a, rr]; e = typ[a, rr][m].sum()
            beams.append([a + 0.5, None if e < 1.5 else round(float((lit[i, a, rr] & m).sum() / e / scene), 2)])
        comb[slot] = dict(r=round(r, 2), az=round(az, 2), beams=beams, dark=[b for b, v in beams if v is not None and v < 0.1])
        core = [v for (b, v) in beams[4:17] if v is not None]          # 13 slices centred on the V (+/-6 deg)
        comb[slot]["core_dark"] = f"{sum(v < 0.1 for v in core)} of {len(core)}"
bands = {}
for k, v in strip.items():
    o = np.array([x for d, x in v.items() if d != 13])
    bands[k] = dict(m13=v.get(13), p25=float(np.percentile(o, 25)), p50=float(np.median(o)), p75=float(np.percentile(o, 75)),
                    darker_than=int((o > v.get(13, np.inf)).sum()), n=len(o))
json.dump({k: {str(d): x for d, x in v.items()} for k, v in strip.items()}, open("results/strip.json", "w"), indent=1)
json.dump(bands, open("results/bands.json", "w"), indent=1); json.dump(comb, open("results/comb.json", "w"), indent=1)
for k, b in bands.items(): print(k, b)
