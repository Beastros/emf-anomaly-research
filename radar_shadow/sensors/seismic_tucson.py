"""IU.TUC broadband seismometer (Tucson): per-minute power in three bands, 7-11 pm MST, March 4-24, 1997,
and detection of sharp vertical air-coupled bursts. Data: EarthScope FDSN (public)."""
import os, subprocess, glob, numpy as np, obspy
os.makedirs("data/seis", exist_ok=True)
for d in range(5, 26):   # UTC day = evening of (d-1) MST
    f = f"data/seis/TUC_{d:02d}.mseed"
    if not os.path.exists(f):
        subprocess.run(["curl", "-s", "-o", f, f"https://service.earthscope.org/fdsnws/dataselect/1/query?net=IU&sta=TUC&cha=BHZ&start=1997-03-{d:02d}T02:00:00&end=1997-03-{d:02d}T06:00:00"])
for f in sorted(glob.glob("data/seis/TUC_*.mseed")):
    tr = obspy.read(f).merge(fill_value=0)[0]; tr.detrend("demean"); tr.filter("bandpass", freqmin=2, freqmax=8, zerophase=True)
    x = tr.data.astype(float); s = np.sqrt(np.convolve(x ** 2, np.ones(20) / 20, "same")); bg = np.median(s)
    idx = np.where(s > 15 * bg)[0]; idx = idx[(idx > 600) & (idx < len(s) - 600)]   # skip filter edges
    ev = []
    for i in idx:
        if not ev or i - ev[-1][0] > 600: ev.append([i, s[i] / bg])
        else: ev[-1][1] = max(ev[-1][1], s[i] / bg)
    print(f"evening of March {int(f[-8:-6]) - 1}: " + ", ".join(f"{str(tr.stats.starttime + i / 20 - 7 * 3600)[11:19]} ({v:.0f}x)" for i, v in ev))
