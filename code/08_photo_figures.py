"""Figs. S1-S2: sky and fog conditions seen from the ship.

Fig. S1 (figS_webcam): bow-facing strip of the CCGS Amundsen 360 camera at six
moments of the event. Camera times are UTC.
Fig. S2 (figS_fogbank): four hand-held photographs taken on 11-13 September 2024.
Their timestamps are ship time (EDT, UTC-4); the offset was checked against
sun elevation, visibility and the 360 camera images.

Each panel is labelled with the ship visibility, RH, wind (10-min medians) and
GEM (median within +-30 min) at the photo time.

Fig. S3 (figS_camera_classes): hourly visual classification of the 360 camera
images (data/own/camera360_visual_classes.csv) above GEM, visibility, wind and RH.
Run from code/.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Patch
from PIL import Image, ImageOps

DATA = Path("../data")
PHOT = Path("../figures/photos")
FIG = Path("../figures")
LOCAL_TO_UTC = pd.Timedelta(hours=4)          # hand-held photos: EDT -> UTC
STRIP = (877, 1753)                           # rows of the bow-facing strip in the 360 mosaics

S1 = [("Camera360_20240910120153_mosaic.jpg", "before the event"),
      ("Camera360_20240911173759_mosaic.jpg", "dense fog"),
      ("Camera360_20240912121754_mosaic.jpg", "fog cleared, calm"),
      ("Camera360_20240913140005_mosaic.jpg", "GEM minimum, ship in an ice floe"),
      ("Camera360_20240916000149_mosaic.jpg", "fog returns"),
      ("Camera360_20240918120149_mosaic.jpg", "wind returns, end of the event")]
S2 = [("IMG_20240911_154819.jpg", "fog around the ship"),
      ("IMG_20240911_182100.jpg", "shallow fog bank, clear sky above"),
      ("IMG_20240912_162556.jpg", "calm water among ice floes, low cloud"),
      ("IMG_20240913_161222.jpg", "ship in an ice floe, fog bank on the horizon")]

# ship meteorology and GEM
ats = pd.read_csv(DATA / "external/amundsen/ATS_2024_merged.csv", na_values="NaN")
ats["Time"] = pd.to_datetime(ats["Time"], utc=True).dt.tz_localize(None)
ats = ats.drop_duplicates("Time").set_index("Time").sort_index()
tk = pd.read_csv(DATA / "own/data_Tekran.csv", sep=";", encoding="utf-8-sig")
tk["t"] = pd.to_datetime(tk["Date"] + " " + tk["Time"], format="%y.%m.%d %H:%M:%S")
gem = tk[tk["flag_valid"] == 1].set_index("t").sort_index()["ng/m3"]


def photo_time(name):
    if name.startswith("Camera360"):
        return pd.to_datetime(name.split("_")[1], format="%Y%m%d%H%M%S")
    return pd.to_datetime(name[4:19], format="%Y%m%d_%H%M%S") + LOCAL_TO_UTC


def conditions(t):
    w = ats.loc[t - pd.Timedelta("5min"):t + pd.Timedelta("5min")]
    g = gem.loc[t - pd.Timedelta("30min"):t + pd.Timedelta("30min")]
    return dict(vis=w["visibility_distance"].median() / 1e3, rh=w["air_humidity"].median(),
                wind=w["wind_speed"].median(), gem=g.median())


def label(t, c):
    parts = [f"{t:%d Sep %H:%M} UTC", f"vis {c['vis']:.1f} km" if c["vis"] < 10 else f"vis {c['vis']:.0f} km"]
    if np.isfinite(c["rh"]):
        parts.append(f"RH {c['rh']:.0f}%")
    if np.isfinite(c["wind"]):
        parts.append(f"wind {c['wind']:.1f} m/s")
    parts.append(f"GEM {c['gem']:.2f} ng/m$^3$")
    return "  |  ".join(parts)


def panel(ax, img, letter, title, t):
    c = conditions(t)
    ax.imshow(img)
    ax.set_axis_off()
    ax.set_title(f"({letter}) {title}", loc="left", fontsize=12, fontweight="bold")
    ax.text(0.01, 0.03, label(t, c), transform=ax.transAxes, fontsize=10, color="white",
            bbox=dict(facecolor="black", alpha=0.55, pad=3, edgecolor="none"))
    print(f"({letter}) {title}: {label(t, c)}")


# Fig. S1
fig, axs = plt.subplots(3, 2, figsize=(16, 7.0))
for ax, letter, (name, title) in zip(axs.flat, "abcdef", S1):
    im = Image.open(PHOT / name)
    im = im.crop((0, STRIP[0], im.width, STRIP[1]))
    panel(ax, im, letter, title, photo_time(name))
plt.tight_layout()
plt.savefig(FIG / "figS_webcam.png", dpi=200, bbox_inches="tight")
plt.savefig(FIG / "figS_webcam.pdf", dpi=200, bbox_inches="tight")
plt.close()

# Fig. S2
fig, axs = plt.subplots(2, 2, figsize=(16, 12.4))
for ax, letter, (name, title) in zip(axs.flat, "abcd", S2):
    im = ImageOps.exif_transpose(Image.open(PHOT / name))
    im.thumbnail((2400, 2400))
    panel(ax, im, letter, title, photo_time(name))
plt.tight_layout()
plt.savefig(FIG / "figS_fogbank.png", dpi=200, bbox_inches="tight")
plt.savefig(FIG / "figS_fogbank.pdf", dpi=200, bbox_inches="tight")
plt.close()

# Fig. S3: hourly visual classes (colours and fog shading as in Fig. 3 of the paper)
cl = pd.read_csv(DATA / "own/camera360_visual_classes.csv", parse_dates=["time_utc"])
w0, w1 = pd.Timestamp("2024-09-09"), pd.Timestamp("2024-09-22")
a = ats.loc[w0:w1]
g = gem.loc[w0:w1]
g_med = g.rolling("1h", center=True).median()
fog = ((a["air_humidity"] >= 95) & (a["visibility_distance"] <= 1000)).astype(int)
d = fog.diff().fillna(0)
st, en = list(a.index[d == 1]), list(a.index[d == -1])
if fog.iloc[0] == 1: st.insert(0, a.index[0])
if fog.iloc[-1] == 1: en.append(a.index[-1])
fog_iv = list(zip(st, en))
col = {"F": "#3b5b92", "M": "#8fb3de", "B": "#e0a030", "S": "#9650a0", "N": "#e8e8e8"}
lab = {"F": "fog at the ship", "M": "mist or haze", "B": "fog bank at a distance", "S": "snowfall",
       "N": "no fog, sharp horizon"}
fig, ax = plt.subplots(4, 1, figsize=(15, 10), sharex=True, gridspec_kw={"height_ratios": [0.45, 1.4, 1, 1]})
for _, r in cl.iterrows():
    ax[0].axvspan(r.time_utc - pd.Timedelta("30min"), r.time_utc + pd.Timedelta("30min"), color=col[r["class"]], lw=0)
    if r.lens_wet:
        ax[0].plot(r.time_utc, 0.5, "kx", ms=4)
ax[0].set_yticks([]); ax[0].set_ylim(0, 1)
ax[0].set_title("(a) Visual class of the hourly 360$^\\circ$ camera images (white: no image; x: wet lens)", loc="left", fontweight="bold")
ax[0].legend([Patch(color=c) for c in col.values()], [lab[k] for k in col], ncol=5, loc="upper center",
             bbox_to_anchor=(0.5, -0.08), fontsize=10, frameon=False)
for x in ax[1:]:
    for s, e in fog_iv:
        x.axvspan(s, e, color="lightskyblue", alpha=0.35, lw=0, zorder=0)
ax[1].scatter(g.index, g.values, s=8, color="crimson", alpha=0.45, label="GEM raw (15 min)", zorder=2)
ax[1].plot(g_med.index, g_med.values, color="darkred", lw=2, label="GEM rolling median (1 h)", zorder=3)
ax[1].set_ylabel("GEM (ng m$^{-3}$)", color="darkred", fontweight="bold"); ax[1].tick_params(axis="y", colors="darkred")
ax[1].legend([Patch(color="lightskyblue", alpha=0.6)] + ax[1].get_legend_handles_labels()[0],
             ["fog (vis $\\leq$ 1 km, RH $\\geq$ 95%)"] + ax[1].get_legend_handles_labels()[1],
             loc="lower right", fontsize=10)
ax[1].set_title("(b) GEM", loc="left", fontweight="bold")
ax[2].semilogy(a.index, a["visibility_distance"].rolling("10min").median() / 1e3, color="purple", lw=1)
ax[2].axhline(1, ls=":", color="plum", lw=1.5)
ax[2].set_ylim(0.1, 100); ax[2].yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: f"{v:g}"))
ax[2].set_ylabel("visibility (km)", color="purple", fontweight="bold"); ax[2].tick_params(axis="y", colors="purple")
ax[2].set_title("(c) Visibility", loc="left", fontweight="bold")
ax[3].plot(a.index, a["wind_speed"].rolling("10min").mean(), color="darkgreen", lw=1)
ax[3].axhline(3, ls="--", color="darkgreen", alpha=0.5)
ax[3].set_ylabel("wind speed (m s$^{-1}$)", color="darkgreen", fontweight="bold"); ax[3].tick_params(axis="y", colors="darkgreen")
t2 = ax[3].twinx(); t2.plot(a.index, a["air_humidity"].rolling("10min").mean(), color="teal", lw=1.2)
t2.axhline(95, ls="--", color="teal", alpha=0.6)
t2.set_ylabel("RH (%)", color="teal", fontweight="bold"); t2.tick_params(axis="y", colors="teal")
ax[3].set_title("(d) Wind speed and relative humidity", loc="left", fontweight="bold")
for x in ax:
    x.grid(ls=":", alpha=0.4)
ax[3].xaxis.set_major_locator(mdates.DayLocator()); ax[3].xaxis.set_major_formatter(mdates.DateFormatter("%d-%b"))
ax[3].set_xlabel("September 2024 (UTC)", fontweight="bold"); ax[3].set_xlim(w0, w1)
plt.tight_layout()
plt.savefig(FIG / "figS_camera_classes.png", dpi=200, bbox_inches="tight")
plt.savefig(FIG / "figS_camera_classes.pdf", bbox_inches="tight")
plt.close()
print("written figS_webcam, figS_fogbank and figS_camera_classes")
