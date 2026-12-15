"""Shared constants and helpers for the Phoenix Lights radar-shadow analysis."""
import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")

KIWA = (33.2892, -111.67)            # Phoenix NEXRAD (lat, lon)
KX = 111.32 * np.cos(np.radians(KIWA[0]))  # km per degree of longitude at the radar
MST = pd.Timedelta(hours=7)          # Arizona is UTC-7, no DST

# Crowd-reported formation position at each 1997-03-13 radar scan (MST), from NUFORC reports.
CROWD = {
    "20:00": (33.45, -112.07),   # west / central Phoenix
    "20:10": (33.45, -112.07),
    "20:19": (33.44, -111.95),   # NW Tempe
    "20:30": (33.30, -111.84),   # Chandler
    "20:40": (33.389, -111.874), # Mesa
}

def bearing_range(lat, lon):
    """Bearing (deg) and range (km) of a point from KIWA."""
    x = (lon - KIWA[1]) * KX; y = (lat - KIWA[0]) * 111.32
    return np.degrees(np.arctan2(x, y)) % 360, float(np.hypot(x, y))

def point(az, r):
    """Lat/lon of a bearing/range from KIWA."""
    return (KIWA[0] + r * np.cos(np.radians(az)) / 111.32, KIWA[1] + r * np.sin(np.radians(az)) / KX)

def minutes(t):
    return t.hour * 60 + t.minute + t.second / 60

def load_lowest_tilt(path, moments=("REF",)):
    """Read a 1997 Level II volume; return (UTC time, {moment: (360 x gates) grid, first_gate_km, gate_km}).
    1997 split-cut VCPs store REF and VEL/SW in separate 0.5 deg sweeps, so each moment comes from the
    first sweep that carries it. Grids are indexed by whole-degree azimuth."""
    from metpy.io import Level2File
    try:
        L = Level2File(path)
    except Exception:
        return None
    out = {}
    for mom in moments:
        sweeps = [w for w in L.sweeps[:3] if mom in w[0][1]]
        if not sweeps:
            return None
        rows = [r for r in sweeps[0] if mom in r[1]]
        if np.mean([r[0].el_angle for r in rows]) > 0.8:
            return None
        hdr = rows[0][1][mom][0]
        n = min(len(r[1][mom][1]) for r in rows)
        d = np.array([r[1][mom][1][:n] for r in rows], float)
        az = np.floor([r[0].az_angle for r in rows]).astype(int) % 360
        G = np.full((360, n), np.nan)
        for k in range(len(az)):
            G[az[k]] = np.fmax(G[az[k]], d[k])
        out[mom] = (G.astype(np.float32), float(hdr.first_gate), float(hdr.gate_width))
    return pd.Timestamp(L.dt), out
