"""Download every input of the paper from its public source, so that the code runs on any computer.

Run once before the analysis:

    python code/00_download_data.py                  # all inputs, into data/ and figures/photos/
    python code/00_download_data.py --only ats era5  # some inputs only
    python code/00_download_data.py --force          # download again files that already exist
    python code/00_download_data.py --root DIR       # write into another copy of the package
    python code/00_download_data.py --check-era5     # download ERA5 from the CDS and compare it with
                                                     # the copy in the data record (needs a CDS key)

Sources
-------
* Data of the authors (Tekran GEM, camera classification, Villum GEM, sea ice along the track,
  photographs) and a copy of the ERA5 subset below, Zenodo record ZENODO_DATA_DOI. Before that record is public, the same
  files can be taken from a local copy with --own-from DIR.
* Amundsen Science (CC BY 4.0), ERDDAP server https://erddap.amundsenscience.com/erddap
    - ATS ship meteorology, dataset amundsen13391 (doi:10.5884/13391), cruise files AS_ATS_2024_03/04/05
    - TSG thermosalinograph, dataset amundsen12715 (doi:10.5884/12715)
    - NAV navigation, dataset amundsen12447 (doi:10.5884/12447), 1-Hz records averaged to 1 min
* Alert hourly TGM 2024, Environment and Climate Change Canada (Open Government Licence - Canada),
  ECCC Data Catalogue, doi:10.18164/e1df5764-1eec-4a9f-9c03-f515b396b717
* ERA5 hourly single levels, boundary-layer height (Copernicus Climate Change Service,
  doi:10.24381/cds.adbb2d47). The subset used in the paper (5 MB) is redistributed in the data
  record under the Copernicus licence, so no CDS account is needed to run the code. It is downloaded
  from the CDS only if it is missing, or with --check-era5 to verify the copy.
  The CDS API key is NOT stored in this code. Each user creates a free CDS account, accepts the
  ERA5 licence on the dataset page, and puts their key in ~/.cdsapirc:
        url: https://cds.climate.copernicus.eu/api
        key: <your-personal-key>
  (see https://cds.climate.copernicus.eu/how-to-api). cdsapi reads that file automatically.
"""
import argparse
import io
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
# Zenodo record "A Week Without Wind - data" (Tekran GEM and other data of the authors).
# Reserved 2026-12-03; the record must be published before the download works.
ZENODO_DATA_DOI = "10.5281/zenodo.24785046"
ERDDAP = "https://erddap.amundsenscience.com/erddap"
ATS_FILES = ["AS_ATS_2024_03.csv.nc", "AS_ATS_2024_04.csv.nc", "AS_ATS_2024_05.csv.nc"]
ATS_COLS = ["latitude", "longitude", "wind_speed", "wind_direction", "air_temperature", "air_humidity",
            "air_pressure", "surface_temperature", "visibility_distance", "precipitation_counter",
            "precipitation_intensity", "synop_code", "photosynthetically_active_radiation",
            "shortwave_radiation", "total_Ultraviolet_radiation", "longwave_radiation", "cloud_cover"]
T0, T1 = "2024-08-09T00:00:00Z", "2024-10-30T00:00:00Z"     # Refuge Arctic legs used in the paper


def get(url, **kw):
    r = requests.get(url, timeout=600, **kw)
    r.raise_for_status()
    return r


def own(root, src=None):
    """Data of the authors: unpack the Zenodo data record (or copy a local copy of it) into root.
    The record mirrors the package layout (data/own, data/derived, data/external/villum, figures/photos)."""
    if src is not None:
        print(f"  data of the authors, local copy {src}")
        for f in Path(src).rglob("*"):
            rel = f.relative_to(src)
            if f.is_file() and rel.parts[0] in ("data", "figures"):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, root / rel)
        return
    if "XXXX" in ZENODO_DATA_DOI:
        raise RuntimeError("the Zenodo data record is not published yet; use --own-from DIR")
    rec = ZENODO_DATA_DOI.split("zenodo.")[-1]
    print(f"  data of the authors, Zenodo record {rec}")
    meta = get(f"https://zenodo.org/api/records/{rec}").json()
    for f in meta["files"]:           # the data sit in one zip; the record's README is not needed here
        if f["key"].endswith(".zip"):
            zipfile.ZipFile(io.BytesIO(get(f["links"]["self"]).content)).extractall(root)


def ats(out):
    frames = []
    for f in ATS_FILES:
        print("  ATS", f)
        with tempfile.NamedTemporaryFile(suffix=".nc") as tmp:
            tmp.write(get(f"{ERDDAP}/files/amundsen13391/{f}").content)
            tmp.flush()
            d = xr.open_dataset(tmp.name, decode_times=False).to_dataframe().reset_index(drop=True)
        d["Time"] = pd.to_datetime(d["Time"], format="%Y%m%dT%H%M%SZ", utc=True)
        frames.append(d[["Time"] + ATS_COLS])
    d = pd.concat(frames).drop_duplicates("Time").sort_values("Time")
    d.to_csv(out, index=False)


def tsg(out):
    print("  TSG amundsen12715")
    q = (f"{ERDDAP}/tabledap/amundsen12715.csv?time,latitude,longitude,SST_TSG,P_sal_TSG,Fluo,SVel,Speed"
         f"&time>={T0}&time<{T1}")
    d = pd.read_csv(io.StringIO(get(q).text), skiprows=[1])
    d["time"] = pd.to_datetime(d["time"]).dt.strftime("%Y%m%dT%H%M%SZ")
    d.columns = ["time", "latitude", "longitude", "water_temperature", "water_salinity",
                 "water_fluorescence", "water_sound_velocity", "vessel_speed"]
    d.to_csv(out, index=False)


def nav(out):
    print("  NAV amundsen12447 (12-13 Sep 2024, 1 Hz -> 1 min)")
    q = (f"{ERDDAP}/tabledap/amundsen12447.csv?time,latitude,longitude,Heading,Speed"
         f"&time>=2024-09-12T00:00:00Z&time<2024-09-14T00:00:00Z")
    d = pd.read_csv(io.StringIO(get(q).text), skiprows=[1], parse_dates=["time"]).set_index("time")
    h = np.deg2rad(d.Heading)
    g = pd.DataFrame({"latitude": d.latitude, "longitude": d.longitude,
                      "s": np.sin(h), "c": np.cos(h), "vessel_speed": d.Speed}).resample("1min").mean()
    g["vessel_heading"] = np.rad2deg(np.arctan2(g.s, g.c)) % 360
    g.index = g.index.tz_localize(None)
    g.index.name = "time_utc"
    g[["latitude", "longitude", "vessel_heading", "vessel_speed"]].to_csv(out)


def alert(out):
    """Hourly TGM at Alert, 2024 (ECCC, Open Government Licence - Canada, doi:10.18164/e1df5764-1eec-4a9f-9c03-f515b396b717).
    The ECCC file starts with ~80 metadata lines and ends with an end-of-table marker; only the table is kept."""
    print("  Alert TGM 2024 (ECCC Data Catalogue)")
    path = ("/air/monitor/monitoring-of-atmospheric-gases/total-gaseous-mercury-tgm/"
            "AtmosphericGases-TGM-ECCC_AQRD-NU_Alert-2024.csv")
    lines = get("https://data-donnees.az.ec.gc.ca/api/file", params={"path": path}).content.split(b"\n")
    i = next(k for k, l in enumerate(lines) if b"DateStartUTC" in l)
    table = [b"," + lines[i].split(b",", 1)[1]] + [l for l in lines[i + 1:] if l.startswith(b",")]
    out.write_bytes(b"\n".join(table) + b"\n")


def era5_retrieve():
    """Download the ERA5 subset from the CDS and return it as an xarray Dataset."""
    if not (Path.home() / ".cdsapirc").exists():
        raise RuntimeError("no CDS API key in ~/.cdsapirc (see https://cds.climate.copernicus.eu/how-to-api); "
                           "the ERA5 file is also in the Zenodo data record")
    import cdsapi
    print("  ERA5 boundary-layer height (CDS API; may wait in the CDS queue)")
    days = pd.date_range("2024-08-31", "2024-10-01")
    req = {"product_type": ["reanalysis"], "variable": ["boundary_layer_height"],
           "year": ["2024"], "month": sorted({f"{t.month:02d}" for t in days}),
           "day": sorted({f"{t.day:02d}" for t in days}), "time": [f"{h:02d}:00" for h in range(24)],
           "area": [83, -80, 71, -62], "data_format": "netcdf", "download_format": "unarchived"}
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "era5.nc"
        cdsapi.Client().retrieve("reanalysis-era5-single-levels", req, str(raw))
        d = xr.open_dataset(raw).load()
    tname = "valid_time" if "valid_time" in d.dims else "time"
    d = d.sel({tname: slice(str(days[0].date()), str(days[-1].date()) + "T23:00")})   # drop extra days of the month grid
    d.attrs["note"] = ("Subset of ERA5 hourly single levels (blh) for the Nares Strait paper; "
                       "Hersbach et al. (2023), Copernicus Climate Change Service.")
    return d


def era5(out):
    era5_retrieve().to_netcdf(out)


def check_era5(path):
    """Compare the ERA5 copy of the data record with a fresh CDS download."""
    new = era5_retrieve()
    with xr.open_dataset(path) as old:
        diff = float(np.abs(new["blh"] - old["blh"]).max())
    print(f"ERA5 check: max |difference| in blh = {diff:.2g} m "
          + ("(identical within netCDF packing)" if diff < 0.01 else "(DIFFERENT, see above)"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", type=Path, default=ROOT, help="package folder (default: this package)")
    p.add_argument("--force", action="store_true")
    p.add_argument("--only", nargs="*", choices=["own", "ats", "tsg", "nav", "alert", "era5"])
    p.add_argument("--own-from", type=Path, help="local copy of the Zenodo data record, used instead of Zenodo")
    p.add_argument("--check-era5", action="store_true",
                   help="download ERA5 from the CDS and compare it with the existing file (needs a CDS key)")
    a = p.parse_args()
    if a.check_era5:
        check_era5(a.root / "data/external/era5/era5_blh_nares_sep2024.nc")
        return
    ext = "data/external/"
    # name: (function, file whose presence means the input is already there)
    jobs = {"own": (lambda out: own(a.root, a.own_from), "data/own/data_Tekran.csv"),
            "ats": (ats, ext + "amundsen/ATS_2024_merged.csv"),
            "tsg": (tsg, ext + "amundsen/Temp_salinity.csv"),
            "nav": (nav, ext + "amundsen/nav/nav_1min_20240912-20240913.csv"),
            "alert": (alert, ext + "alert/TGM_Alert_2024.csv"),
            "era5": (era5, ext + "era5/era5_blh_nares_sep2024.nc")}
    failed = []
    for name, (fn, rel) in jobs.items():
        if a.only and name not in a.only:
            continue
        out = a.root / rel
        if out.exists() and not a.force:
            print(f"{rel}: exists, skipped (use --force to download again)")
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            fn(out)
            print(f"{rel}: written")
        except Exception as e:      # keep going so one unavailable source does not block the others
            failed.append(name)
            print(f"{rel}: FAILED ({e})", file=sys.stderr)
    if failed:
        sys.exit(f"failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
