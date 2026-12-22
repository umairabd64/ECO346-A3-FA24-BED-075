"""ECO346 Assignment 3 - Umair Abdullah, FA24-BED-075.
Run from the repository root:  python code/assignment3.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Circle
from matplotlib.colors import BoundaryNorm, TwoSlopeNorm

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = Path("figures"); FIG.mkdir(exist_ok=True)
REG_NO = 75

world = gpd.read_file(BASE + "geo/world_ne110.gpkg")
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")

focus = countries.iloc[(REG_NO - 1) % 217]
print("Focus country:", focus["country"], focus["iso3"])

def clean(year):
    d = solar[(solar.year == year) & solar.solar_share_elec.notna()]
    return d[d.iso_code.notna() & ~d.iso_code.fillna("").str.startswith("OWID_")]

# Q1.1 and Q1.2
d23 = clean(2023)
print("Q1.1 countries in 2023:", len(d23))
for key in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    m = world.merge(d23, left_on=key, right_on="iso_code", how="left")
    print(f"Q1.2 {key}: {m.solar_share_elec.notna().sum()} of {len(world)} units")

# Q1.3 anti-joins with the best key
KEY = "ISO_A3_EH"
no_value = world[~world[KEY].isin(d23.iso_code) & (world.ADMIN != "Antarctica")]
no_unit = d23[~d23.iso_code.isin(world[KEY])]
print("Q1.3 map units without value:", len(no_value), sorted(no_value.ADMIN))
print("Q1.3 data rows without map unit:", len(no_unit), sorted(no_unit.country))
print("ISO_A3 == -99:", sorted(world[world.ISO_A3 == "-99"].ADMIN))

# Q1.4
row = d23[d23.iso_code == focus.iso3]
print("Q1.4 value:", row.solar_share_elec.tolist() or "no value",
      "| map unit:", bool((world[KEY] == focus.iso3).any()),
      "| any year in data:", sorted(solar[solar.iso_code == focus.iso3].year)[-3:])

base = world[world.ADMIN != "Antarctica"].merge(
    d23[["iso_code", "solar_share_elec"]], left_on=KEY, right_on="iso_code", how="left")

GREY = "#bdbdbd"
BOUNDS = [0, 1, 3, 5, 10, 15, 25]
top = max(BOUNDS[-1], np.ceil(base.solar_share_elec.max()))
BOUNDS[-1] = top
NORM = BoundaryNorm(BOUNDS, 256)
SOURCE = "Source: Our World in Data (owid_energy_solar.csv); boundaries: Natural Earth 1:110m."

def solar_map(ax, crs, name):
    g = base.to_crs(crs)
    g.plot(column="solar_share_elec", cmap="YlOrRd", norm=NORM, ax=ax, edgecolor="#555",
           linewidth=0.3, missing_kwds={"color": GREY})
    ax.set_title(f"Solar share of electricity, 2023 (OWID)\nProjection: {name}", fontsize=12)
    ax.set_axis_off()

def add_legend(fig, axes):
    sm = plt.cm.ScalarMappable(norm=NORM, cmap="YlOrRd")
    cb = fig.colorbar(sm, ax=axes, orientation="horizontal", shrink=0.55, pad=0.02,
                      ticks=BOUNDS, spacing="uniform")
    cb.set_label("Solar share of electricity (%)")
    fig.legend(handles=[Patch(color=GREY, label="No data")], loc="lower right", frameon=False)
    fig.text(0.01, 0.01, SOURCE, fontsize=8)

fig, ax = plt.subplots(figsize=(12, 7), layout="constrained")
solar_map(ax, "EPSG:8857", "Equal Earth (EPSG:8857)")
add_legend(fig, ax)
fig.savefig(FIG / "q1_solar_equal_earth.svg"); fig.savefig("/tmp/a3_q1.png", dpi=90); plt.close(fig)

# Q2.1
areas = {}
w = world[world.ADMIN != "Antarctica"]
for label, crs in [("Web Mercator", "EPSG:3857"), ("Equal Earth", "EPSG:8857")]:
    g = w.to_crs(crs)
    a = g.geometry.area.groupby(g.CONTINENT).sum()
    areas[label] = 100 * a / a.sum()
tab = pd.DataFrame(areas).sort_values("Equal Earth", ascending=False).round(1)
print("Q2.1\n", tab.to_string())

# Q2.2
fig, axes = plt.subplots(1, 2, figsize=(16, 7.5), layout="constrained")
solar_map(axes[0], "EPSG:3857", "Web Mercator (EPSG:3857)")
solar_map(axes[1], "EPSG:8857", "Equal Earth (EPSG:8857)")
add_legend(fig, axes)
fig.savefig(FIG / "q2_mercator_vs_equal_earth.svg"); fig.savefig("/tmp/a3_q2.png", dpi=80); plt.close(fig)

# Q3.1
d13 = clean(2013)
ch = d23.merge(d13[["iso_code", "solar_share_elec"]], on="iso_code", suffixes=("_23", "_13"))
ch["change"] = ch.solar_share_elec_23 - ch.solar_share_elec_13
cm = w.merge(ch[["iso_code", "change"]], left_on=KEY, right_on="iso_code", how="left")
on = cm.dropna(subset=["change"])
best = on.loc[on.change.idxmax()]
print("Q3.1 countries in data with change:", len(ch), "| map units:", len(on))
print("falls on map:", (on.change < 0).sum(), "| zero:", (on.change == 0).sum(),
      "| rises:", (on.change > 0).sum(), "| falls in all data:", (ch.change < 0).sum())
print("largest on map:", best.ADMIN, round(best.change, 2))
b = ch.loc[ch.change.idxmax()]; print("largest in all data:", b.country, round(b.change, 2))
print("falls:", on[on.change < 0][["ADMIN", "change"]].values.tolist())
print("focus change:", ch[ch.iso_code == focus.iso3].change.tolist() or "no change can be computed")
print("quantiles", on.change.quantile([0, .25, .5, .75, .9, 1]).round(2).tolist())

# Q3.2 sequential: rises dominate; falls (if any) are flagged with an outline
CB = [0, 0.5, 2, 5, 10, np.ceil(on.change.max())]
cmap = plt.get_cmap("YlGnBu").copy(); cmap.set_under("#d7301f")
norm = BoundaryNorm(CB, cmap.N)
g = cm.to_crs("EPSG:8857")
fig, ax = plt.subplots(figsize=(12, 7), layout="constrained")
g.plot(column="change", cmap=cmap, norm=norm, ax=ax, edgecolor="#555", linewidth=0.3,
       missing_kwds={"color": GREY})
ax.set_axis_off()
ax.set_title("Change in solar share of electricity, 2013 to 2023 (OWID)\n"
             "Projection: Equal Earth (EPSG:8857)")
sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
cb = fig.colorbar(sm, ax=ax, orientation="horizontal", shrink=0.55, pad=0.02, ticks=CB,
                  spacing="uniform", extend="min" if (on.change < 0).any() else "neither")
cb.set_label("Change (percentage points)")
handles = [Patch(color=GREY, label="No data")]
if (on.change < 0).any():
    handles.append(Patch(color="#d7301f", label="Fall (below 0)"))
fig.legend(handles=handles, loc="lower right", frameon=False)
fig.text(0.01, 0.01, SOURCE, fontsize=8)
fig.savefig(FIG / "q3_change.svg"); fig.savefig("/tmp/a3_q3.png", dpi=90); plt.close(fig)

# Bonus: Dorling cartogram (own implementation of the circle-repulsion idea)
pop = pd.read_csv(BASE + "wdi_multi.csv")
pop = pop[pop.year == 2023][["iso3", "pop"]].dropna()
dg = base.to_crs("EPSG:8857").merge(pop, left_on=KEY, right_on="iso3", how="inner")
dg = dg.drop_duplicates(KEY).reset_index(drop=True)
pts = dg.geometry.representative_point()
home = np.c_[pts.x, pts.y]; xy = home.copy()
minx, miny, maxx, maxy = base.to_crs("EPSG:8857").total_bounds
r = np.sqrt(dg["pop"].to_numpy())
r *= np.sqrt(0.18 * (maxx - minx) * (maxy - miny) / (np.pi * np.sum(r ** 2)))
for it in range(1500):
    diff = xy[:, None, :] - xy[None, :, :]
    dist = np.hypot(diff[..., 0], diff[..., 1])
    np.fill_diagonal(dist, np.inf)
    over = np.maximum(r[:, None] + r[None, :] - dist, 0)
    push = (diff / dist[..., None] * over[..., None]).sum(axis=1) * 0.3
    pull = (home - xy) * (0.01 if it < 1000 else 0)
    xy += push + pull
print("Bonus circles:", len(dg), "| no population:", int(base.solar_share_elec.notna().sum()))
fig, ax = plt.subplots(figsize=(13, 8), layout="constrained")
cmap_y = plt.get_cmap("YlOrRd")
for (x, y), rad, v, code in zip(xy, r, dg.solar_share_elec, dg[KEY]):
    ax.add_patch(Circle((x, y), rad, facecolor=GREY if np.isnan(v) else cmap_y(NORM(v)),
                        edgecolor="#444", linewidth=0.5))
    if rad > 0.022 * (maxx - minx) / 2:
        ax.text(x, y, code, ha="center", va="center", fontsize=7)
ax.autoscale_view(); ax.set_aspect("equal"); ax.set_axis_off()
ax.set_title("Solar share of electricity, 2023 (OWID); circle area = 2023 population (WDI)\n"
             "Dorling cartogram, starting positions in Equal Earth (EPSG:8857)")
add_legend(fig, ax)
fig.savefig(FIG / "bonus_dorling.svg"); fig.savefig("/tmp/a3_bonus.png", dpi=90); plt.close(fig)
