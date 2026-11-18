# Reproducing data in "Coding of self-motion-induced and self-independent visual motion in the rat dorsomedial striatum" with a random number generator

**Summary**

- All 1,484 coordinate values in S1 Data sheets `Fig3F` and `Fig4C` (742 locations, each with an ML and a DV value) equal the output of MATLAB's default random stream (Mersenne Twister, seed 5489) added to an integer position bin: `bin + width * rand`, with width 0.1 mm for ML and 75 µm for DV.
- The sheets are the paper's "Location of the pVis+ neurons" (Fig 3F) and "Location of the aVis+ neurons" (Fig 4C) plots. The Methods say "the numerical values used to generate figure plots can be found in S1 Data".
- The paper does not mention adding random offsets to these coordinates; the only random-order statements concern stimulus order, and it says "No randomization or blinding was employed."
- The whole column is one stream: 289 draws for ML, then 289 for DV, then a second 289 + 289 used for the aVis+ cells. The automated screen flagged only 254 of these values (the DV runs with a constant bin).

## Paper

Nagy A. J., Takeuchi Y., Berényi A. "Coding of self-motion-induced and self-independent visual motion in the rat dorsomedial striatum." *PLoS Biology* 2018; 16(6): e2004712.
[doi:10.1371/journal.pbio.2004712](https://doi.org/10.1371/journal.pbio.2004712) · [Europe PMC](https://europepmc.org/article/PMC/PMC6034886).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`pbio.2004712.s001.xlsx` (S1 Data) has one sheet per figure panel. Two matter here, each with four columns (`ML`, `DV` for "All cells", then `ML`, `DV` for the responsive cells):

- `Fig3F`: 289 "All cells" rows (ML 3.05–3.85 mm, DV 2,773–4,321 µm) and 25 "pVis+ cells" rows.
- `Fig4C`: the same 289 "All cells" rows, and 139 "aVis+ cells" rows.

`fig3f_fig4c_locations.csv` transcribes them (742 rows; `python checks.py` compares it with the workbook in `sources/`).

What the paper says they are:

- Fig 3 caption: "(F) Location of the pVis+ neurons (red dots) in the coronal plane. Gray dots denote the location of the nonresponsive neurons."
- Fig 4 caption: "(C) Location of the aVis+ neurons (red dots) in the coronal plane. The gray dots denote the location of the nonresponsive aVis− neurons."
- Methods, Awake electrophysiological experiments: "the probes were moved gradually in 75 to 150 μm steps per day until the desired position was reached" and "The exact electrode locations were identified post hoc from histological sections."
- Methods, Statistics and data availability: "the numerical values used to generate figure plots can be found in S1 Data"; "All data analyses were performed in MATLAB (Mathworks, Natick, MA), unless otherwise noted." Data Availability: "All relevant data are within the paper and its Supporting Information files."

## Finding

```matlab
rng('default')                       % Mersenne Twister, seed 5489
N = 289;                             % cells in the "All cells" columns
ML1 = 3.05 + 0.1*mlBin + 0.1*rand(N,1);   % draws    0-288   mlBin: integer 0..7 per cell
DV1 = 50   + 75*dvBin  + 75*rand(N,1);    % draws  289-577   dvBin: integer 36..56 per cell
ML2 = 3.05 + 0.1*mlBin + 0.1*rand(N,1);   % draws  578-866
DV2 = 50   + 75*dvBin  + 75*rand(N,1);    % draws  867-1155
% "All cells" (Fig3F and Fig4C) = [ML1 DV1];  pVis+ (Fig3F) = [ML1 DV1](pvisIdx,:)
% aVis+ (Fig4C) = [ML2 DV2](avisIdx,:)
```

- **Each location is a bin plus a uniform draw.** ML is uniform inside a 0.1 mm bin (bins start at 3.05, 3.15, … 3.75 mm), DV inside a 75 µm bin (bins start at 50 + 75·k µm, k = 36…56). The draws do not determine the bins; they are taken from the published values (the nearest bin to the generated value), and the fractional position inside the bin is what the stream must match (`replay.py`).
- **All cells.** 289 rows in each sheet, identical in the two sheets. Both coordinates match at every row (578 values per sheet).
- **pVis+ (Fig3F).** 25 rows that are exact copies of "All cells" rows, so they reuse those draws.
- **aVis+ (Fig4C).** 139 rows. Each is a different cell's *second* draw: its bin is the bin of the same cell in "All cells" (all 139 agree), and its fractional position comes from the second pair of draws at that cell's index. They are therefore not copies of the "All cells" rows (0 of 139 equal one).
- **Precision.** Values agree to the 15 significant digits Excel stores (largest relative difference 1.8 × 10⁻¹⁵).
- **Disclosure.** The paper does not say that random offsets were added to the coordinates, or that the plotted positions are anything but measured locations.

```
python replay.py        # NumPy only; writes compare.csv
1484 of 1484 values reproduced.
```

`octave --no-gui --quiet replay.m` (or MATLAB) prints `1484 of 1484 values reproduced in MATLAB/Octave.`

## Published vs generated values

First two and last row of each group (from `compare.csv`, which has all 742 locations; generated values shown to 15 significant digits, stored in full in `compare.csv`):

<table>
<tr><th rowspan="2">group (sheet)</th><th rowspan="2">xlsx row</th><th colspan="2">ML (mm)</th><th colspan="2">DV (&micro;m)</th><th rowspan="2">stream positions (ML, DV)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>All cells (Fig3F and Fig4C)</td><td>3</td><td>3.23147236863932</td><td>3.23147236863932</td><td>2943.2541136711</td><td>2943.2541136711</td><td>0, 289</td></tr>
<tr><td>All cells (Fig3F and Fig4C)</td><td>4</td><td>3.24057919370756</td><td>3.24057919370756</td><td>2988.71918520612</td><td>2988.71918520612</td><td>1, 290</td></tr>
<tr><td>All cells (Fig3F and Fig4C)</td><td>291</td><td>3.83054894245297</td><td>3.83054894245297</td><td>4262.5440159121</td><td>4262.5440159121</td><td>288, 577</td></tr>
<tr><td>pVis+ cells (Fig3F)</td><td>3</td><td>3.75357116785742</td><td>3.75357116785742</td><td>3249.47039396812</td><td>3249.47039396812</td><td>21, 310</td></tr>
<tr><td>pVis+ cells (Fig3F)</td><td>4</td><td>3.23491293058688</td><td>3.23491293058688</td><td>3313.89462068829</td><td>3313.89462068829</td><td>22, 311</td></tr>
<tr><td>pVis+ cells (Fig3F)</td><td>27</td><td>3.47238119394911</td><td>3.47238119394911</td><td>3606.33080782375</td><td>3606.33080782375</td><td>59, 348</td></tr>
<tr><td>aVis+ cells (Fig4C)</td><td>3</td><td>3.23619804787021</td><td>3.23619804787021</td><td>2952.23247417546</td><td>2952.23247417546</td><td>578, 867</td></tr>
<tr><td>aVis+ cells (Fig4C)</td><td>4</td><td>3.24898721536315</td><td>3.24898721536315</td><td>2984.39991358319</td><td>2984.39991358319</td><td>579, 868</td></tr>
<tr><td>aVis+ cells (Fig4C)</td><td>141</td><td>3.47729387941237</td><td>3.47729387941237</td><td>4279.2503685834</td><td>4279.2503685834</td><td>858, 1147</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The transcription equals the workbook.** 742 of 742 locations (with `sources/` present).
2. **Counts versus the text.** The text says "Altogether, 289 neurons were tested using this paradigm (21 sessions of pVis stimulation), and only 25 of them were considered responsive", which matches the 289 and 25 rows of `Fig3F`. For the active-visual task it says "In total, 685 CPu neurons were tested in this task" and "325 of them (62% PFN, 26% FFN, and 11% TFN) displayed a significant change in their FRs in response to the striped environment (aVis+ neurons)"; `Fig4C` has 289 "All cells" rows (the same ones as `Fig3F`) and 139 aVis+ rows.
3. **pVis+ and aVis+ overlap.** The text says "all pVis+ neurons were also responsive in this task" and calls "those cells which were only responsive in the aVis environment but not in the pVis one (i.e., pVis−/aVis+)" aVis+. In the sheets, 14 of the 25 pVis+ cells are among the 139 aVis+ rows and 11 are in neither.
4. **Two positions for one cell.** For the 139 aVis+ cells, the red-dot coordinates differ from the same cell's grey-dot coordinates in the same sheet: mean |ΔML| 0.034 mm (max 0.095), mean |ΔDV| 22.6 µm (max 68.3), always inside the same bin.
5. **Positions inside the bins are uniform.** For the 289 cells, the position inside the ML bin and the DV bin lies between 0.001 and 0.999, with a mean near 0.5 and 22–42 cells per tenth of the bin (`checks.py` prints the counts). The DV bins are 75 µm wide, the lower end of the "75 to 150 μm steps per day" in the Methods.
6. **Bin occupancy.** 8 ML bins (40, 69, 36, 35, 38, 6, 31, 34 cells) and 21 DV bins (2,750–4,325 µm); all 289 (ML, DV) pairs are distinct and the DV values carry 14–15 significant digits.
7. **Group means.** ML / DV: all cells 3.395 mm / 3,623 µm; pVis+ 3.294 mm / 3,354 µm; aVis+ 3.355 mm / 3,565 µm.

## Not explained

- **Where the bins come from.** The integer bins (8 ML, 21 DV) are inputs; nothing in the stream gives them. They could be rounded electrode or session positions, but the paper does not describe such a step.
- **Why the offsets are there.** The match fits a random jitter added to binned positions (for example for display), but the paper and the sheet say nothing about one, and the S1 Data are described as the values used to plot the figures.
- **Counts.** 139 aVis+ rows against the text's 325 aVis+ of 685 tested neurons, and the pVis+/aVis+ overlap in observation 3.
- **Stream beyond draw 1155.** `replay.py` uses 1,156 draws; any later use of the stream in this paper was not found (the screen's other hits for this workbook were only these blocks, `forensic_review_rng/run_meta.json`: 14 blocks, 7 per sheet).
- **Other sheets.** No other sheet of S1 Data was flagged; this repository does not rule out other uses of the same stream with parameters the screen could not fit.

## Open checks

- Whether the published Fig 3F and Fig 4C dot positions are plotted from these values or from the unjittered locations (the figure was not compared).
- An earlier version of the work (a preprint or thesis by the same authors) was not searched for.
- The authors' analysis code and the original histology-based coordinates were not available.

## Technical notes

- `rngdetect` stream names: `numpy_legacy:uniform`, seed 5489. `random_sample` draws one double from two 32-bit words; positions above are in doubles, counted from 0 after seeding.
- The screen reported seven blocks per sheet (draws 406–577 of the DV column, runs of cells sharing one bin, 127 values per sheet). Per-row bins break the run structure elsewhere, which is why the rest of the column was not reported.
- Octave reproduces MATLAB's default stream only after loading `mt19937_seed5489_state.txt`.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pbio.2004712.s001.xlsx [Fig3F], column 'DV' | `np.random.seed(5489)`, then `4250 + 75 * np.random.random_sample(578)` | `rng('default')`, then `4250 + 75 * rand(578, 1)` | 554–577 | 24 of 24 |
| F1B2 | pbio.2004712.s001.xlsx [Fig3F], column 'DV' | `np.random.seed(5489)`, then `3425 + 75 * np.random.random_sample(426)` | `rng('default')`, then `3425 + 75 * rand(426, 1)` | 406–425 | 20 of 20 |
| F1B3 | pbio.2004712.s001.xlsx [Fig3F], column 'DV' | `np.random.seed(5489)`, then `3575 + 75 * np.random.random_sample(465)` | `rng('default')`, then `3575 + 75 * rand(465, 1)` | 445–464 | 20 of 20 |
| F1B4 | pbio.2004712.s001.xlsx [Fig3F], column 'DV' | `np.random.seed(5489)`, then `3500 + 75 * np.random.random_sample(445)` | `rng('default')`, then `3500 + 75 * rand(445, 1)` | 426–444 | 19 of 19 |
| F1B5 | pbio.2004712.s001.xlsx [Fig3F], column 'DV' | `np.random.seed(5489)`, then `3875 + 75 * np.random.random_sample(515)` | `rng('default')`, then `3875 + 75 * rand(515, 1)` | 499–514 | 16 of 16 |
| F1B6 | pbio.2004712.s001.xlsx [Fig3F], column 'DV' | `np.random.seed(5489)`, then `3800 + 75 * np.random.random_sample(499)` | `rng('default')`, then `3800 + 75 * rand(499, 1)` | 484–498 | 15 of 15 |
| F1B7 | pbio.2004712.s001.xlsx [Fig3F], column 'DV' | `np.random.seed(5489)`, then `4175 + 75 * np.random.random_sample(554)` | `rng('default')`, then `4175 + 75 * rand(554, 1)` | 541–553 | 13 of 13 |
| F2B1 | pbio.2004712.s001.xlsx [Fig4C], column 'DV' | `np.random.seed(5489)`, then `4250 + 75 * np.random.random_sample(578)` | `rng('default')`, then `4250 + 75 * rand(578, 1)` | 554–577 | 24 of 24 |
| F2B2 | pbio.2004712.s001.xlsx [Fig4C], column 'DV' | `np.random.seed(5489)`, then `3425 + 75 * np.random.random_sample(426)` | `rng('default')`, then `3425 + 75 * rand(426, 1)` | 406–425 | 20 of 20 |
| F2B3 | pbio.2004712.s001.xlsx [Fig4C], column 'DV' | `np.random.seed(5489)`, then `3575 + 75 * np.random.random_sample(465)` | `rng('default')`, then `3575 + 75 * rand(465, 1)` | 445–464 | 20 of 20 |
| F2B4 | pbio.2004712.s001.xlsx [Fig4C], column 'DV' | `np.random.seed(5489)`, then `3500 + 75 * np.random.random_sample(445)` | `rng('default')`, then `3500 + 75 * rand(445, 1)` | 426–444 | 19 of 19 |
| F2B5 | pbio.2004712.s001.xlsx [Fig4C], column 'DV' | `np.random.seed(5489)`, then `3875 + 75 * np.random.random_sample(515)` | `rng('default')`, then `3875 + 75 * rand(515, 1)` | 499–514 | 16 of 16 |
| F2B6 | pbio.2004712.s001.xlsx [Fig4C], column 'DV' | `np.random.seed(5489)`, then `3800 + 75 * np.random.random_sample(499)` | `rng('default')`, then `3800 + 75 * rand(499, 1)` | 484–498 | 15 of 15 |
| F2B7 | pbio.2004712.s001.xlsx [Fig4C], column 'DV' | `np.random.seed(5489)`, then `4175 + 75 * np.random.random_sample(554)` | `rng('default')`, then `4175 + 75 * rand(554, 1)` | 541–553 | 13 of 13 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fig3f_fig4c_locations.csv` | the published values, transcribed from S1 Data sheets `Fig3F` and `Fig4C` |
| `replay.py` | regenerates the values with NumPy and compares every one; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | counts, copies, bins and group means, with no generator |
| `compare.csv` | published, generated and difference for every value (written by `replay.py`) |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding statement). "Momentum Grant of the Hungarian Academy of Sciences www.mta.hu. Received by AB. The funder had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript. European Research Council erc.europa.eu (grant number EU-FP7-ERC-2013-Starting grant (No.337075)). Recieved by AB. The funder had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript. National Research, Development and Innovation Office www.nkfih.hu (grant number EFOP-3.6.1-16-2016-00008). Recieved by AB. The funder had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript. Uehara Memorial Fund www.taisho-holdings.co.jp. Recieved by YT. The funder had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
