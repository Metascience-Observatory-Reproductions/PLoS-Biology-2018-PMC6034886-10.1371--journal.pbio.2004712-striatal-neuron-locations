"""Consistency checks on the neuron locations in S1 Data (sheets Fig3F, Fig4C); no generator needed.
Run `python replay.py` first: it writes compare.csv, which supplies each location's cell index and bin."""
import csv
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fig3f_fig4c_locations.csv")))
cmp_ = list(csv.DictReader(open(HERE / "compare.csv")))


def grp(sheet, group):
    return [r for r in rows if r["sheet"] == sheet and r["group"] == group]


def arr(rs, col):
    return np.array([float(r[col]) for r in rs])


a3, a4 = grp("Fig3F", "All cells"), grp("Fig4C", "All cells")
pv, av = grp("Fig3F", "pVis+ cells"), grp("Fig4C", "aVis+ cells")

print("1. Transcription against the workbook")
xl = HERE / "sources" / "pbio.2004712.s001.xlsx"
try:
    import openpyxl
    wb = openpyxl.load_workbook(xl, read_only=True, data_only=True)
    n_same = n = 0
    for sheet, group, cols in [("Fig3F", "All cells", (0, 1)), ("Fig3F", "pVis+ cells", (2, 3)),
                               ("Fig4C", "All cells", (0, 1)), ("Fig4C", "aVis+ cells", (2, 3))]:
        mine = grp(sheet, group)
        src = [r for r in wb[sheet].iter_rows(min_row=3, values_only=True) if r[cols[0]] is not None]
        n += len(mine)
        n_same += sum(float(m["ML"]) == s[cols[0]] and float(m["DV"]) == s[cols[1]]
                      for m, s in zip(mine, src))
    print(f"   {n_same} of {n} locations equal the workbook cells")
except Exception as e:     # openpyxl or sources/ not available
    print(f"   skipped ({type(e).__name__}: sources/pbio.2004712.s001.xlsx and openpyxl needed)")

print("2. Counts against the text")
print(f"   'All cells' rows: Fig3F {len(a3)}, Fig4C {len(a4)}; text: 'Altogether, 289 neurons were tested"
      " using this paradigm (21 sessions of pVis stimulation), and only 25 of them were considered responsive'")
print(f"   pVis+ rows in Fig3F: {len(pv)}")
print(f"   aVis+ rows in Fig4C: {len(av)}; text: 'In total, 685 CPu neurons were tested in this task ...'"
      " '325 of them ... (aVis+ neurons)'")

print("3. The 'All cells' columns of Fig3F and Fig4C")
same = sum(x["ML"] == y["ML"] and x["DV"] == y["DV"] for x, y in zip(a3, a4))
print(f"   {same} of {len(a3)} rows are identical in the two sheets")

print("4. How the red dots relate to the grey dots")
allpos = {(r["ML"], r["DV"]): i for i, r in enumerate(a3)}
print(f"   Fig3F pVis+ rows that are exact copies of an 'All cells' row: "
      f"{sum((r['ML'], r['DV']) in allpos for r in pv)} of {len(pv)}")
print(f"   Fig4C aVis+ rows that are exact copies of an 'All cells' row: "
      f"{sum((r['ML'], r['DV']) in allpos for r in av)} of {len(av)}")
c = {(r["sheet"], r["group"]): [] for r in cmp_}
for r in cmp_:
    c[(r["sheet"], r["group"])].append(r)
av_idx = [int(r["cell_index"]) for r in c[("Fig4C", "aVis+ cells")]]
pv_idx = [int(r["cell_index"]) for r in c[("Fig3F", "pVis+ cells")]]
dml = np.abs(arr(av, "ML") - arr(a4, "ML")[av_idx])
ddv = np.abs(arr(av, "DV") - arr(a4, "DV")[av_idx])
print(f"   each Fig4C aVis+ row is a second draw for the same cell (replay.py), so it differs from that cell's "
      f"'All cells' row; |dML| mean {dml.mean():.3f} (max {dml.max():.3f}), |dDV| mean {ddv.mean():.1f} (max {ddv.max():.1f}) um")
both = set(pv_idx) & set(av_idx)
print(f"   cell indices of the 25 Fig3F pVis+ rows that are also among the 139 Fig4C aVis+ rows: {len(both)}; "
      f"in neither: {len(set(pv_idx) - set(av_idx))}")
print("   text: 'all pVis+ neurons were also responsive in this task' and 'those cells which were only "
      "responsive in the aVis environment ... (i.e., pVis-/aVis+) as aVis+ neurons'")

print("5. Bin structure of the 'All cells' locations (from compare.csv)")
ac = c[("Fig3F", "All cells")]
mlb = Counter(int(r["ML_bin"]) for r in ac)
dvb = Counter(int(r["DV_bin"]) for r in ac)
print("   ML bins (3.05 + 0.1 k mm, width 0.1):", dict(sorted(mlb.items())))
print(f"   DV bins (50 + 75 k um, width 75): k = {min(dvb)}..{max(dvb)}, {len(dvb)} distinct bins, "
      f"{min(50 + 75 * k for k in dvb)}..{max(50 + 75 * (k + 1) for k in dvb)} um")
ml_frac = (np.array([float(r["ML_published"]) for r in ac]) - (3.05 + 0.1 * np.array([int(r['ML_bin']) for r in ac]))) / 0.1
dv_frac = (np.array([float(r["DV_published"]) for r in ac]) - (50 + 75 * np.array([int(r['DV_bin']) for r in ac]))) / 75
for nm, f in (("ML", ml_frac), ("DV", dv_frac)):
    h = np.histogram(f, bins=10, range=(0, 1))[0]
    print(f"   position inside its bin ({nm}): min {f.min():.4f}, max {f.max():.4f}, mean {f.mean():.3f}; "
          f"counts per tenth of the bin {h.tolist()}")
dig = Counter(len(r["DV"].replace("-", "").replace(".", "").lstrip("0")) for r in a3)
print("   significant digits of the DV values:", dict(sorted(dig.items())))
print(f"   distinct (ML, DV) pairs among the 289 'All cells' rows: {len(allpos)}")

print("6. Group means (ML mm, DV um)")
for name, rs in (("All cells (Fig3F)", a3), ("pVis+ (Fig3F)", pv), ("aVis+ (Fig4C)", av)):
    print(f"   {name:18s} n={len(rs):3d}  ML {arr(rs, 'ML').mean():.3f}  DV {arr(rs, 'DV').mean():.0f}")
print("   Methods: 'the probes were moved gradually in 75 to 150 um steps per day' (DV bin width above: 75 um)")
