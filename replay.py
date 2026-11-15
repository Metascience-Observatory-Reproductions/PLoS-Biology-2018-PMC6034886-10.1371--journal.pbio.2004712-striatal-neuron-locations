"""Regenerate the neuron locations (ML, DV) in S1 Data, sheets Fig3F and Fig4C, of
Nagy, Takeuchi & Berenyi, PLoS Biol 16(6): e2004712 (PMC6034886), from MATLAB's default random
stream (Mersenne Twister, seed 5489). NumPy only.

Recipe (one stream, drawn in this order; N = 289 cells in the "All cells" columns):
    u1 = u[0:289]      -> ML of the 289 cells        ML = (3.05 + 0.1 * bin) + 0.1 * u1
    u2 = u[289:578]    -> DV of the 289 cells        DV = (50 + 75 * bin)    + 75  * u2
    u3 = u[578:867]    -> second ML draw (aVis+)     ML = (3.05 + 0.1 * bin) + 0.1 * u3[idx]
    u4 = u[867:1156]   -> second DV draw (aVis+)     DV = (50 + 75 * bin)    + 75  * u4[idx]

`bin` is an integer per cell (ML 0..7, DV 36..56). The draws do not give it; it is the cell's
position bin and is taken from the published "All cells" value (the nearest bin to the generated
value). A cell's aVis+ value uses the bin of the same cell in "All cells" (cell index `idx`), not a
bin fitted to the aVis+ value itself. Which cells are pVis+ / aVis+ is listed below (PVIS_IDX,
AVIS_IDX), found by matching the published values to the stream.

Reads fig3f_fig4c_locations.csv, writes compare.csv, and exits non-zero unless every cell is
reproduced to the 15 significant digits Excel stores.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 5489
N = 289
ML0, ML_STEP = 3.05, 0.1
DV0, DV_STEP = 50.0, 75.0

# 0-based cell index (row in "All cells" minus 3) of each pVis+ cell in Fig3F (25 cells)
PVIS_IDX = [
    21, 22, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 50,
    51, 59
]
# 0-based cell index of each aVis+ cell in Fig4C (139 cells), in sheet order
AVIS_IDX = [
    0, 1, 2, 7, 8, 11, 12, 13, 14, 15, 22, 23, 25, 27, 28, 29, 30, 31, 36, 37, 41, 42, 43, 44,
    47, 48, 49, 50, 53, 55, 56, 59, 60, 62, 63, 64, 65, 66, 67, 68, 70, 72, 73, 80, 82, 83, 84,
    85, 86, 88, 90, 91, 99, 100, 102, 103, 106, 113, 114, 115, 116, 117, 118, 119, 120, 122,
    123, 124, 126, 129, 130, 132, 134, 137, 139, 140, 142, 143, 144, 145, 148, 149, 154, 156,
    157, 158, 163, 164, 165, 167, 168, 169, 170, 172, 173, 174, 176, 177, 179, 180, 182, 183,
    189, 192, 193, 194, 210, 214, 217, 218, 220, 224, 225, 229, 230, 234, 235, 236, 237, 240,
    242, 247, 250, 251, 252, 253, 257, 258, 259, 269, 270, 271, 272, 274, 275, 276, 277, 279,
    280
]

u = np.random.RandomState(SEED).random_sample(4 * N)   # np.random.seed(5489); rand in MATLAB
U_ML1, U_DV1, U_ML2, U_DV2 = u[0:N], u[N:2 * N], u[2 * N:3 * N], u[3 * N:4 * N]


def nearest_bin(published, gen_fraction, base0, step):
    """Integer bin k that makes base0 + step*k + step*u closest to the published value."""
    k0 = int(np.floor((published - base0) / step))
    cands = [k0 - 1, k0, k0 + 1]
    return min(cands, key=lambda k: abs(published - ((base0 + step * k) + step * gen_fraction)))


def tol(v):
    """Half a unit of the 15th significant digit (what Excel stores) plus 4 ulp of arithmetic."""
    e = np.floor(np.log10(abs(v)))
    return 0.5 * 10.0 ** (e - 14) + 4 * np.spacing(abs(v))


rows = list(csv.DictReader(open(HERE / "fig3f_fig4c_locations.csv")))
by = {}
for r in rows:
    by.setdefault((r["sheet"], r["group"]), []).append(r)

allcells = {}
for sheet in ("Fig3F", "Fig4C"):
    cells = by[(sheet, "All cells")]
    assert len(cells) == N
    allcells[sheet] = cells

out = []
bad = []
sheets = {"Fig3F": ("pVis+ cells", PVIS_IDX), "Fig4C": ("aVis+ cells", AVIS_IDX)}
bins = {}                      # per sheet: (ml bins, dv bins) of the 289 cells


def add(sheet, group, xrow, idx, pos_ml, pos_dv, kml, kdv, u_ml, u_dv, pub_ml, pub_dv):
    base_ml = ML0 + ML_STEP * kml
    base_dv = DV0 + DV_STEP * kdv
    g_ml = base_ml + ML_STEP * u_ml
    g_dv = base_dv + DV_STEP * u_dv
    ok = abs(pub_ml - g_ml) <= tol(pub_ml) and abs(pub_dv - g_dv) <= tol(pub_dv)
    if not ok:
        bad.append((sheet, group, xrow))
    d_ml, d_dv = pub_ml - g_ml, pub_dv - g_dv
    out.append([
        sheet, group, xrow, idx, kml, kdv, pos_ml, pos_dv,
        repr(pub_ml), repr(float(g_ml)), 0 if d_ml == 0 else f"{d_ml:.2e}",
        repr(pub_dv), repr(float(g_dv)), 0 if d_dv == 0 else f"{d_dv:.2e}",
    ])


for sheet, (grp, idxs) in sheets.items():
    cells = allcells[sheet]
    kml = [nearest_bin(float(c["ML"]), U_ML1[i], ML0, ML_STEP) for i, c in enumerate(cells)]
    kdv = [nearest_bin(float(c["DV"]), U_DV1[i], DV0, DV_STEP) for i, c in enumerate(cells)]
    bins[sheet] = (kml, kdv)
    for i, c in enumerate(cells):
        add(sheet, "All cells", int(c["xlsx_row"]), i, i, N + i, kml[i], kdv[i],
            U_ML1[i], U_DV1[i], float(c["ML"]), float(c["DV"]))
    sub = by[(sheet, grp)]
    assert len(sub) == len(idxs)
    for r, i in zip(sub, idxs):
        if sheet == "Fig3F":      # pVis+ cells reuse the first draws of their own cell
            add(sheet, grp, int(r["xlsx_row"]), i, i, N + i, kml[i], kdv[i],
                U_ML1[i], U_DV1[i], float(r["ML"]), float(r["DV"]))
        else:                     # aVis+ cells: second draws, bin of the same cell in "All cells"
            add(sheet, grp, int(r["xlsx_row"]), i, 2 * N + i, 3 * N + i, kml[i], kdv[i],
                U_ML2[i], U_DV2[i], float(r["ML"]), float(r["DV"]))

with open(HERE / "compare.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["sheet", "group", "xlsx_row", "cell_index", "ML_bin", "DV_bin",
                "ML_stream_pos", "DV_stream_pos",
                "ML_published", "ML_generated", "ML_diff",
                "DV_published", "DV_generated", "DV_diff"])
    w.writerows(out)

n_cells = 2 * len(out)   # ML and DV values
n_bad = 2 * len(bad)
for sheet in sheets:
    for grp in ("All cells", sheets[sheet][0]):
        k = [o for o in out if o[0] == sheet and o[1] == grp]
        okc = [o for o in k if (o[0], o[1], o[2]) not in set(bad)]
        print(f"{sheet} {grp}: {len(okc)} of {len(k)} locations (ML and DV) reproduced")
if bad:
    print("NOT reproduced:", bad[:10])
    print(f"{n_cells - n_bad} of {n_cells} values reproduced.")
    sys.exit(1)
print(f"{n_cells} of {n_cells} values reproduced.")
