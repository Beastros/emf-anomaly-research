"""Finding 7: Doppler wake / wildlife-gap test along the V's path (8:00-8:40 pm).
Within 6 km of the crowd track at each scan, measures clear-air echo coverage, spectrum width (turbulence)
and deviation from a smooth VAD wind fit; compares March 13 with every other evening. -> results/wake_metrics.csv"""
import numpy as np, pandas as pd
from common import KIWA, KX, MST
R = np.load("data/dop_cube.npy", allow_pickle=True)
xy = lambda la, lo: ((lo - KIWA[1]) * KX, (la - KIWA[0]) * 111.32)
P = {"20:00": [(33.45, -112.07), (33.50, -112.15)], "20:10": [(33.45, -112.07)], "20:19": [(33.44, -111.95), (33.45, -112.07)],
     "20:30": [(33.30, -111.84), (33.44, -111.95)], "20:40": [(33.389, -111.874), (33.30, -111.84)]}
def run():
    rows = []
    for t, mom in R:
        V, f0, dg = mom["VEL"]; S = mom["SW"][0]; ng = V.shape[1]
        rng = f0 + dg * (np.arange(ng) + 0.5); az = np.arange(360) + 0.5
        A, Rr = np.meshgrid(az, rng, indexing="ij"); X = Rr * np.sin(np.radians(A)); Y = Rr * np.cos(np.radians(A))
        T = pd.Timestamp(t) - MST; mm = T.hour * 60 + T.minute + T.second / 60
        for k, pts in P.items():
            if abs(mm - (int(k[:2]) * 60 + int(k[3:]))) > 6: continue
            m = np.zeros_like(X, bool)
            for p in pts: x, y = xy(*p); m |= np.hypot(X - x, Y - y) < 6
            m &= Rr > 5; Vf = V.astype(float); valid = np.isfinite(Vf) & m
            th = np.radians(az); res = np.full_like(Vf, np.nan)
            for j in range(20, ng, 4):
                v = np.nanmean(Vf[:, j:j + 4], 1); ok = np.isfinite(v)
                if ok.sum() < 60: continue
                M = np.c_[np.ones(ok.sum()), np.sin(th[ok]), np.cos(th[ok]), np.sin(2 * th[ok]), np.cos(2 * th[ok])]
                c = np.linalg.lstsq(M, v[ok], rcond=None)[0]
                fit = np.c_[np.ones(360), np.sin(th), np.cos(th), np.sin(2 * th), np.cos(2 * th)] @ c
                res[:, j:j + 4] = Vf[:, j:j + 4] - fit[:, None]
            rows.append(dict(day=T.day, slot=k, cover=valid.sum() / m.sum(), sw_med=np.nanmedian(S[valid]),
                             sw90=np.nanpercentile(S[valid], 90), resid=np.sqrt(np.nanmean(res[m] ** 2))))
    D = pd.DataFrame(rows).groupby(["day", "slot"]).first().reset_index(); D.to_csv("results/wake_metrics.csv", index=False)
    for k in P:
        g = D[D.slot == k].set_index("day")
        if 13 in g.index:   # evening of March 13 (MST)
            e = g.loc[13]; o = g.drop(13)
            print(k, {c: f"{e[c]:.2f} (higher than {(o[c] < e[c]).mean()*100:.0f}% of evenings)" for c in ["cover", "sw_med", "resid"]})
if __name__ == "__main__": run()
