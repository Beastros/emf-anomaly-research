"""Read every downloaded volume into compact numpy cubes.

  data/ref_cube.npy  : [(utc_time, REF grid 360 x 460 @1 km)]       used by shadow.py and range_patch.py
  data/dop_cube.npy  : [(utc_time, {REF, VEL, SW grids})]            used by doppler_wake.py (19:45-20:45 MST)"""
import glob, numpy as np, concurrent.futures as cf, pandas as pd
from common import load_lowest_tilt
def ref(f):
    r = load_lowest_tilt(f, ("REF",))
    if not r: return None
    t, m = r; G = np.full((360, 460), np.nan, np.float32); g = m["REF"][0][:, :460]; G[:, :g.shape[1]] = g
    return t, G
def dop(f):
    return load_lowest_tilt(f, ("REF", "VEL", "SW"))
if __name__ == "__main__":
    fs = sorted(glob.glob("data/radar/KIWA1997*.gz"))
    with cf.ProcessPoolExecutor() as ex:
        R = [r for r in ex.map(ref, fs, chunksize=6) if r]
    np.save("data/ref_cube.npy", np.array(R, dtype=object), allow_pickle=True); print("ref cube", len(R))
    fd = [f for f in fs if "0245" <= f.split("_")[1][:4] <= "0345"]
    with cf.ProcessPoolExecutor() as ex:
        Dp = [r for r in ex.map(dop, fd, chunksize=4) if r]
    np.save("data/dop_cube.npy", np.array(Dp, dtype=object), allow_pickle=True); print("doppler cube", len(Dp))
