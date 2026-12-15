"""Finding 6: new echoes over the Barry M. Goldwater Range, per scan, for every March evening.
Counts cells >=15 dBZ that are not regular ground clutter in a 35 deg x 50 km box ~154 km SW of KIWA.
Writes results/patch_series.json ({utc_day: [[hour_mst, cells], ...]})."""
import json, numpy as np, pandas as pd
from common import MST
V = np.load("data/ref_cube.npy", allow_pickle=True)
G = np.nan_to_num(np.stack([g for _, g in V]), nan=-99); persist = (G >= 5).mean(0) > 0.3
box = (slice(205, 240), slice(135, 185))
ser = {}
for (t, _), g in zip(V, G):
    t = pd.Timestamp(t) - MST; n = int(((g[box] >= 15) & ~persist[box]).sum())
    ser.setdefault(t.day, []).append([round(t.hour + t.minute / 60, 3), n])
json.dump({str(d): sorted(v) for d, v in ser.items()}, open("results/patch_series.json", "w"))
print({d: max(n for _, n in v) for d, v in ser.items()})
