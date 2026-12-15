"""Download KIWA (Phoenix) NEXRAD Level II volumes for every March 1997 evening.

Usage: python fetch_radar.py --start 0215 --end 0545   (UTC HHMM; 19:15-22:45 MST)
Files land in data/radar/. Source: Unidata NEXRAD Level II archive on AWS (public, no key)."""
import argparse, os, re, subprocess, concurrent.futures as cf
BUCKET = "https://unidata-nexrad-level2.s3.amazonaws.com"
ap = argparse.ArgumentParser(); ap.add_argument("--start", default="0215"); ap.add_argument("--end", default="0545")
ap.add_argument("--site", default="KIWA"); ap.add_argument("--out", default="data/radar"); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
keys = []
for day in range(2, 32):   # UTC day; the evening of March N (MST) is UTC day N+1
    xml = subprocess.run(["curl", "-s", f"{BUCKET}/?list-type=2&prefix=1997/03/{day:02d}/{a.site}/"], capture_output=True, text=True).stdout
    keys += [k for k in re.findall(r"<Key>([^<]+)</Key>", xml) if a.start <= k.split("_")[-1][:4] <= a.end]
def get(k):
    f = os.path.join(a.out, os.path.basename(k))
    if not os.path.exists(f):
        subprocess.run(["curl", "-s", "-o", f, f"{BUCKET}/{k}"])
    return f
with cf.ThreadPoolExecutor(8) as ex:
    files = list(ex.map(get, keys))
print(f"{len(files)} volumes in {a.out}")
