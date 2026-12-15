"""GOES-8 infrared and water-vapour check over the Goldwater Range patch and Phoenix.
Input: GridSat-GOES files GridSat-GOES.goes08.1997.03.14.{0200,0300,0400}.v01.nc from
https://www.ncei.noaa.gov/data/gridsat-goes/access/goes/1997/03/  (download manually; free)."""
import sys, json, h5netcdf, numpy as np
from scipy import ndimage as nd
P = np.array(json.load(open("results/range_patch_cells.json")))
for f in sys.argv[1:]:
    d = h5netcdf.File(f, "r"); lat = d["lat"][:]; lon = d["lon"][:]
    yi = np.where((lat > 31) & (lat < 35))[0]; xi = np.where((lon > -115) & (lon < -109.5))[0]
    def get(v):
        a = d[v]; at = dict(a.attrs); raw = a[0, yi[0]:yi[-1] + 1, xi[0]:xi[-1] + 1]
        return np.where(raw == at.get("_FillValue"), np.nan, raw * at.get("scale_factor", 1) + at.get("add_offset", 0))
    ir, wv = get("ch4"), get("ch3"); la, lo = lat[yi], lon[xi]; LA, LO = np.meshgrid(la, lo, indexing="ij")
    m = np.zeros_like(ir, bool)
    for pla, plo, _ in P:
        i, j = np.argmin(abs(la - pla)), np.argmin(abs(lo - plo)); m[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = True
    ring = (np.hypot(LA - 32.4, (LO + 112.9) * 0.84) < 1.0) & ~m
    print(f"{f[-14:-7]}: IR patch {np.nanmean(ir[m]):.1f} K vs around {np.nanmean(ir[ring]):.1f} K; WV patch {np.nanmean(wv[m]):.1f} vs {np.nanmean(wv[ring]):.1f} K")
