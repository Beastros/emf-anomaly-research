"""EPA hourly ozone, NO2 and CO, Maricopa County, March 1997: rank the evening of March 13 (7-10 pm) against
every other March day at each monitor. Data: EPA AirData pre-generated hourly files (public)."""
import io, zipfile, subprocess, numpy as np, pandas as pd
P = {"44201": "ozone", "42602": "NO2", "42101": "CO"}; cols = ["State Name", "County Name", "Site Num", "Date Local", "Time Local", "Sample Measurement"]
frames = []
for code, name in P.items():
    raw = subprocess.run(["curl", "-s", f"https://aqs.epa.gov/aqsweb/airdata/hourly_{code}_1997.zip"], capture_output=True).stdout
    z = zipfile.ZipFile(io.BytesIO(raw))
    for c in pd.read_csv(z.open(z.namelist()[0]), usecols=cols, chunksize=500000, low_memory=False):
        c = c[(c["County Name"] == "Maricopa") & (c["State Name"] == "Arizona") & c["Date Local"].str.startswith("1997-03")]
        frames.append(c.assign(param=name))
D = pd.concat(frames); D["h"] = D["Time Local"].str[:2].astype(int); D["day"] = D["Date Local"].str[-2:].astype(int)
rows = []
for (p, s), g in D.groupby(["param", "Site Num"]):
    for h in (19, 20, 21, 22):
        x = g[g.h == h].set_index("day")["Sample Measurement"]
        if 13 in x.index and len(x) >= 15:
            o = x.drop(13); rows.append(dict(param=p, site=s, hour=h, value=x[13], median=o.median(), pct=(o < x[13]).mean() * 100))
R = pd.DataFrame(rows); R.to_csv("results/aq_rank.csv", index=False)
print(R.groupby(["param", "hour"]).pct.mean().round(0).unstack())
