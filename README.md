# EMF Anomaly Research: Phoenix Lights radar signature

On March 13, 1997, thousands of people watched a V of lights cross Phoenix. The city's NEXRAD weather radar was recording the whole time. This project compares its scans from that night against every other March 1997 evening, alongside every other public sensor running nearby.

**Read the results:**
- **Plain-language summary:** [beastros.github.io/emf-anomaly-research](https://beastros.github.io/emf-anomaly-research/)
- **Technical report with charts and methods:** [radar-report.html](https://beastros.github.io/emf-anomaly-research/radar-report.html)

## Findings

| | |
|---|---|
| **Radar shadow** | At 8:00 pm, the ground behind the V's reported position returned **14%** of its usual radar echoes, adjusted for overall scan brightness. That's darker than 22 of 25 other March evenings. The shadow followed the V across the metro and cleared by 8:40. |
| **Comb pattern** | Slice by slice, **7 of 11** one-degree slices behind the V blacked out at 8:00 and **8 of 11** at 8:10, in four separate blocks 1.5–3 miles apart. A typical evening has 1. |
| **Size and altitude** | At the V's reported distance, each blacked-out slice implies an object roughly **2,000 ft across** at about **1,800 ft** altitude. |
| **Held against the wind** | The two middle blocks kept the same bearings for 10 minutes in a steady 16 mph west-northwest wind. |
| **Locked lights** | In archived video of the later lights, the five lights' spacing held within about **2%** of the row's length while the camera zoomed about 3×. |
| **Goldwater Range** | New radar echoes appeared ~95 miles southwest at 7:21 pm, peaked at 9:10–9:20 pm and faded by 10:40. Nearby weather stations logged no low cloud or rain. |
| **Other sensors** | Doppler turbulence, wildlife echoes, EPA air quality, the Phoenix strong-motion seismometer, magnetometers, GPS ionosphere and GOES-8 infrared all stayed within their normal March range. |

## Repository layout

- `radar_shadow/`: the radar signature analysis (current work)
  - `fetch_radar.py`, `build_cubes.py`: download and read the 1997 NEXRAD Level II archive
  - `shadow.py`: shadow strip and comb (findings 1–2)
  - `range_patch.py`: Goldwater Range echoes
  - `doppler_wake.py`: Doppler turbulence and wildlife-gap test
  - `video_spacing.py`: light tracking in video
  - `sensors/`: air quality, Tucson seismometer, GPS ionosphere, GOES-8 infrared
  - `results/`: the small output files behind every chart
- `docs/`: GitHub Pages site (`index.html` summary, `radar-report.html` technical report, `legacy/` earlier report)
- `sniffer.py`, `core/`, `lenses/`, `events/`: the original multi-event sensor framework (magnetometer, space weather, ASOS and more)
- `archive/`, `outputs/`, `results/`, `reports/`: earlier runs and outputs

## Reproduce

```bash
pip install metpy numpy pandas scipy obspy h5netcdf georinex hatanaka pillow
cd radar_shadow
python fetch_radar.py --start 0215 --end 0545   # every March 1997 evening, 7:15-10:45 pm MST (~520 volumes)
python build_cubes.py
python shadow.py          # results/strip.json, bands.json, comb.json
python range_patch.py     # results/patch_series.json
python doppler_wake.py    # results/wake_metrics.csv
```

See `radar_shadow/README.md` for method details and the other sensor checks.

## Data sources

All free and public: NEXRAD Level II (Unidata archive on AWS) · NUFORC sighting reports · NOAA IGRA weather balloons, CORS GPS, GridSat-GOES and airport METARs (via Iowa Environmental Mesonet) · EPA AirData · EarthScope seismic · INTERMAGNET magnetometers · AWS terrain tiles · OpenStreetMap.

Contact: emfproj@proton.me
