# radar_shadow

Analysis code behind the Phoenix Lights radar signature report. All times are Arizona time (MST, UTC−7). In the radar archive, the evening of March 13 MST is stored under UTC date March 14.

## Pipeline

| Step | Script | Output |
|---|---|---|
| Download KIWA Level II, every March 1997 evening | `fetch_radar.py` | `data/radar/*.gz` |
| Read lowest tilt (0.5°) into cubes | `build_cubes.py` | `data/ref_cube.npy`, `data/dop_cube.npy` |
| Shadow behind the V, per scan and per 1° slice | `shadow.py` | `results/strip.json`, `bands.json`, `comb.json` |
| Echoes over the Goldwater Range | `range_patch.py` | `results/patch_series.json` |
| Doppler turbulence and wildlife coverage | `doppler_wake.py` | `results/wake_metrics.csv` |
| Light spacing in video | `video_spacing.py VIDEO` | `results/video_gaps.json` |

`data/` isn't committed. The scripts rebuild it from the public archives.

## Method

- **Ground fingerprint:** a cell counts as reliable ground clutter if it returns ≥5 dBZ on at least 30% of all scans. A cell's expected return at a given time is how often it was lit on the other evenings within ±6 minutes.
- **Shadow measure:** echoes returned ÷ echoes expected, over the 9° of view centred on the crowd-reported position, from 2 to 80 km behind it. This is divided by the whole scan's lit fraction relative to the other evenings, which corrects for scans that run dim overall. Every evening is scored leave-one-out against the rest.
- **Comb:** the same measure for each 1° slice. A slice below 10% of expected counts as blacked out. `core_dark` counts the 13 slices centred on the V, excluding slices with too little reliable ground to judge.
- **Positions:** crowd positions for each scan time (`common.CROWD`) come from the NUFORC reports dated 03/13/1997. They were set before the radar was examined, and are used unchanged for every evening.
- **Size and altitude:** beam-centre height uses 4/3-Earth refraction. An object filling one 1° slice at 41.3 km is about 0.67 km (≈2,200 ft) across.
- **Goldwater Range:** cells ≥15 dBZ that aren't reliable ground clutter, in azimuth 205–240° and 135–185 km range.
- **Doppler:** within 6 km of the crowd track, the script measures velocity-gate coverage (clear-air scatterers such as insects and birds), median and 90th-percentile spectrum width, and RMS deviation from a 5-term VAD fit per range ring.

## Other sensors (`sensors/`)

- `air_quality.py`: EPA hourly ozone, NO₂ and CO, Maricopa County, ranked against other March days.
- `seismic_tucson.py`: IU.TUC broadband, per-minute 2–8 Hz power and sharp-burst detection, March 4–24.
- `gps_tec.py`: detrended TEC from CORS stations BLYT and PIE1 at 350 km pierce points, March 12–16.
- `goes8_ir.py`: GOES-8 10.7 µm and 6.7 µm over the range patch (GridSat-GOES files, downloaded by hand from NCEI).

## Results files

| File | Contents |
|---|---|
| `strip.json` | Shadow value (% of normal) for every evening at each scan time |
| `bands.json` | March 13 value with the 25th, 50th and 75th percentiles of other evenings |
| `comb.json` | Per-slice values for March 13 and the dark-slice counts |
| `dark_blocks.csv` | Bearing and width of each dark block |
| `orb_fixes.json` | Beam-level data used to place objects on the map |
| `patch_series.json` | Goldwater Range echo counts per scan, every evening |
| `range_patch_cells.json` | Range patch cell locations at its 21:09 peak |
| `wake_metrics.csv` | Doppler metrics along the track, every evening |
| `video_gaps.json` | Gap shares per video frame |
| `aq_rank.csv` | Air-quality percentiles by site and hour |
| `metar_1997-03-14_utc.csv` | Airport and air-base weather reports that night |
