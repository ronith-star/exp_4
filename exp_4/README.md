# MSE 2010 Experiment 4: Tensile Testing and DSC

This folder holds the raw data, analysis scripts, processed results and figures for Experiment 4 of MSE 2010:

- uniaxial tensile tests on three steels: cold-rolled AISI 1018, hot-worked ASTM A-36 and quenched AISI 1095;
- uniaxial tensile tests on six polyethylene runs: LDPE and HDPE, unquenched and quenched, with HDPE also tested at three crosshead speeds;
- DSC melting scans of the four polyethylenes.

The scripts turn the raw data-acquisition files into engineering stress–strain data, compute the mechanical properties and draw the stress–strain figures. All tensile tests were run on an Instron 4206 (150 kN). Strain comes from the crosshead displacement; no extensometer was used.

## Folder layout

```
exp_4/
├── metal/               raw tensile files for the steels (read-only)
├── polymer/             raw tensile files for the polyethylenes (read-only)
├── dsc/                 TA Q2000 DSC files and the TA analysis plots (read-only)
├── exp_4_Data.xlsx      caliper readings and DSC sample masses (read-only)
├── process_*.py         raw .txt -> processed .dat
├── calc_*.py            property calculations
├── plot_*.py            stress–strain figures
├── summarize_*.py       one summary file per sample
├── processed_data/
│   ├── metal/           one .dat per run, analysis tables, summary/
│   └── polymer/         one .dat per run, analysis tables, summary/
├── figures/
│   ├── metal/           script output
│   ├── polymer/         script output
│   └── *.svg, *.png     composite figures for the memo (not made by these scripts)
├── *.pdf                test standards and reference papers (see below)
└── technical memo (.docx/.pdf) and its EndNote library (exp_4.enl, exp_4.Data/)
```

Do not edit the raw data in `metal/`, `polymer/`, `dsc/` or `exp_4_Data.xlsx`. The scripts regenerate everything in `processed_data/`, `figures/metal/` and `figures/polymer/`, and overwrite it on every run.

## Requirements

- Python 3.13 (tested), NumPy 2.2 and Matplotlib 3.10.
- SciPy, used only for a Simpson-rule cross-check in the two toughness scripts.
- No Excel library: `exp_4_Data.xlsx` is read with the standard library.

Every script locates its files relative to its own location, so it can be run from any directory.

## Quick start

Run from the repository root, or drop the `exp_4/` prefix when inside this folder:

```bash
# steels
python exp_4/process_metal.py        # run this first
python exp_4/calc_modulus.py
python exp_4/calc_offset_yield.py
python exp_4/calc_elongation.py
python exp_4/calc_toughness.py
python exp_4/summarize_metal.py
python exp_4/plot_metal.py

# polyethylenes
python exp_4/process_polymer.py      # run this first
python exp_4/calc_offset_yield_polymer.py
python exp_4/calc_yield_point_polymer.py
python exp_4/calc_elongation_polymer.py
python exp_4/calc_toughness_polymer.py
python exp_4/summarize_polymer.py
python exp_4/plot_polymer.py
```

Only the two `process_*` scripts must run first. The other scripts import each other and recompute what they need instead of reading each other's output files, so they can run in any order.

| Script | What it does | Output |
|---|---|---|
| `process_metal.py` | Converts `metal/*.txt` to strain and stress; trims the rows after fracture | `processed_data/metal/sample_<n>-<k>.dat` |
| `calc_modulus.py` | Elastic modulus from the `-1` runs | `processed_data/metal/modulus.dat` |
| `calc_offset_yield.py` | 0.2 % offset yield strength from the `-2` runs | `processed_data/metal/offset_yield.dat` |
| `calc_elongation.py` | %EL from caliper lengths, with a curve-based cross-check | `processed_data/metal/elongation.dat` |
| `calc_toughness.py` | Area under the stress–strain curve | `processed_data/metal/toughness.dat` |
| `summarize_metal.py` | Collects the reported values for each steel | `processed_data/metal/summary/` |
| `plot_metal.py` | One figure per run | `figures/metal/` |
| `process_polymer.py` | Converts `polymer/*.txt`; sets the load zero and the fracture point | `processed_data/polymer/<run>.dat` |
| `calc_offset_yield_polymer.py` | Elastic fit and corrected zero point shared by the other polymer scripts; 0.2 % offset values for comparison only | `processed_data/polymer/offset_yield.dat` |
| `calc_yield_point_polymer.py` | ASTM D638 yield point, tensile strength and stress at break | `processed_data/polymer/yield_point.dat` |
| `calc_elongation_polymer.py` | %EL from gauge marks, with a curve-based cross-check | `processed_data/polymer/elongation.dat` |
| `calc_toughness_polymer.py` | Area under the stress–strain curve | `processed_data/polymer/toughness.dat` |
| `summarize_polymer.py` | Collects the reported values for each run | `processed_data/polymer/summary/` |
| `plot_polymer.py` | Two figures per run: whole test and start of the test | `figures/polymer/` |

## Samples

### Steels (`metal/`)

| Sample | Material | A₀ (mm²) | L₀ (mm) |
|---|---|---|---|
| 1 | cold-rolled AISI 1018 | 28.24 | 50.9 |
| 2 | annealed (hot-worked) ASTM A-36 | 28.31 | 48.99 |
| 3 | quenched AISI 1095 | 28.21 | 50.16 |

Each specimen was loaded twice:

- `sample_<n>-1.txt`: elastic loading to about 8.1 kN (about 286 MPa) at 0.5 mm/min;
- `sample_<n>-2.txt`: reloading to fracture at 2 mm/min.

### Polyethylenes (`polymer/`)

| Run | File | Material | Crosshead speed (mm/min) | A₀ (mm²) | L₀ (mm) |
|---|---|---|---|---|---|
| LDPE-1 | `LDPE_1_50mmps.txt` | LDPE, not quenched | 50 | 22.16 | 13.79 |
| LDPE-2 | `LDPE_Quenched.txt` | LDPE, quenched | 50 | 18.73 | 17.22 |
| HDPE-1 | `HDPE_1_50mmps.txt` | HDPE, not quenched | 50 | 22.27 | 14.22 |
| HDPE-2 | `HDPE_2_5mmps.txt` | HDPE, not quenched | 5 | 22.49 | 12.33 |
| HDPE-3 | `HDPE_3_500mmps.txt` | HDPE, not quenched | 500 | 19.44 | 15.12 |
| HDPE-4 | `HDPE_Quenched_50mmps.txt` | HDPE, quenched | 50 | 18.99 | 15.06 |

"mmps" in the file names means mm/min. The unquenched samples are labelled "Rec" in the spreadsheet; their thermal history is not known.

## How the properties are obtained

**Stress and strain**
- Engineering stress = load / A₀. Engineering strain = crosshead displacement / L₀.
- Load zero: the steels use the first reading. The polymers use the mean reading after fracture, because the clamped specimens started in slight compression.
- In the figures, strain is measured from the corrected zero point O'. O' is where the fitted elastic line meets zero stress: the toe compensation of ASTM E8 Appendix X5.9 and ASTM D638 Annex A1. The `.dat` files keep the recorded axis, with the first row as zero.

**Fracture point**
- Steels follow ASTM E8 §7.11.3.3: the last row before a single-step load drop larger than 5 % of the maximum load. If there is no such drop, the 10 % rule of §7.11.3.4 applies.
- Polymers: the first row after the last loaded row in which the load is back to 1 % of the maximum or less. ASTM D638 gives no criterion. The stress at break is taken from the last loaded row.

**Elastic modulus E**
- Steels: linear fit of the `-1` runs between 25 % and 85 % of the peak stress.
- Polymers: linear fit between 10–50 % (LDPE) or 20–80 % (HDPE) of the first stress maximum, using at least 5 points. HDPE-3 has only 2 points in this range.

**Yield strength**
- Steels: 0.2 % offset method on the `-2` runs. The elastic line is fitted between 20 % and 50 % of the peak stress.
- Polymers: ASTM D638 yield point, the first stress maximum within 200 % strain that is followed by a drop of at least 5 %. The 0.2 % offset values in `offset_yield.dat` are kept for comparison only.

**UTS**: the maximum engineering stress of the whole record. For each polymer the summary states whether it occurs at yield or at break.

**%EL**
- Steels: (total length after fracture − total length before) / L₀, from caliper readings. Post-fracture gauge marks were not recorded.
- Polymers: (gauge length after fracture − before) / L₀, each from three caliper readings.
- A curve-based value, from elastic unloading at the fracture point, is kept in `elongation.dat` as a cross-check.

**Toughness**: trapezoidal integration of the engineering stress–strain curve from the first row to the fracture point, in MJ/m³. It uses the crosshead strain up to fracture, which is larger than the caliper %EL, so toughness can exceed UTS × %EL.

**Reporting**: 3 significant figures, with no uncertainties, as the instructor required. Values of 1000 or more are written in full, so 1730 has 3 significant figures.

## Where to find the results

- `processed_data/<metal|polymer>/summary/`: one file per sample with E, yield strength, UTS, %EL and toughness. **Use these for reports.**
  - Each data line holds the unrounded value, the reported value and a description after `#`.
  - `numpy.loadtxt(path, comments="#")` returns a 5 × 2 array in that fixed order.
- `processed_data/<metal|polymer>/<run>.dat`: the curves.
  - Columns: time (s), load (kN), displacement (mm), engineering strain (%), engineering stress (MPa).
  - A commented header records the source file, scale factors, A₀, L₀, load zero and fracture point.
- `modulus.dat`, `offset_yield.dat`, `yield_point.dat`, `elongation.dat`, `toughness.dat`: analysis tables with unrounded values. The header gives the method and parameters.
- Figures, SVG only:
  - `figures/metal/stress_strain_sample_<n>-<k>.svg`;
  - `figures/polymer/stress_strain_<run>.svg` for the whole test, and `figures/polymer/stress_strain_<run>_start.svg` for the start of the test with the modulus fit.

### Current values

Steels:

| Sample | E (GPa)* | Yield strength (MPa) | UTS (MPa) | %EL | Toughness (MJ/m³) |
|---|---|---|---|---|---|
| 1018, cold-rolled | 46.4 | 538 | 622 | 11.7 | 68.2 |
| A-36, hot-worked | 44.7 | 404 | 533 | 24.8 | 122 |
| 1095, quenched | 43.5 | 1730 | 1940 | 2.88 | 81.9 |

Polyethylenes:

| Run | E (MPa)* | Yield strength (MPa) | UTS (MPa) | %EL | Toughness (MJ/m³) |
|---|---|---|---|---|---|
| HDPE-2, 5 mm/min | 225 | 27.6 | 27.6 | 1020 | 181 |
| HDPE-1, 50 mm/min | 283 | 32.7 | 32.7 | 280 | 47.4 |
| HDPE-3, 500 mm/min | 167 | 34.8 | 34.8 | 35.8 | 13.9 |
| HDPE-4, quenched, 50 mm/min | 209 | 26.5 | 26.5 | 692 | 229 |
| LDPE-1, 50 mm/min | 101 | 12.4 | 12.4 | 488 | 71.4 |
| LDPE-2, quenched, 50 mm/min | 73.0 | 9.73 | 14.8 | 445 | 91.4 |

\* Apparent modulus; see the limitations below.

DSC (first heating at 10 °C/min; crystallinity = ΔH_m / 293 J/g):

| Sample | Onset (°C) | Peak (°C) | ΔH_m (J/g) | Crystallinity (%) |
|---|---|---|---|---|
| HDPE | 126 | 134 | 174 | 59.2 |
| Quenched HDPE | 123 | 131 | 161 | 55.1 |
| LDPE | 105 | 112 | 117 | 40.0 |
| Quenched LDPE | 98.4 | 108 | 78.7 | 26.8 (lower bound) |

These values are a snapshot; the summary files are the authoritative source.

## Limitations

- **Moduli are apparent values.** The crosshead displacement includes more than the gauge-section extension, so E comes out several times below handbook values (steel about 200 GPa, polyethylene about 0.2–1 GPa).
  - For the steels, the grips and load train absorb most of the crosshead travel; only about 20 % of it is gauge-section deformation.
  - For the polymers, the whole length between the grips stretches. For HDPE the fitting window also includes the curved part before yield.
  - Strengths are not affected, because they use only load and area.
- **1095 toughness** includes roughly 23 MJ/m³ of elastic energy stored in the load train, about 28 % of the value.
- **Polymer data resolution.**
  - The displacement channel is 12-bit, so strain moves in steps of about 0.6–1.2 %.
  - HDPE-3 (500 mm/min) has only six points before fracture.
  - HDPE-4's displacement reading saturated near 10 V at the end of the test; those strains are extrapolated from the measured crosshead speed.
- **Grip slip**: early load drops suggest some slipping in HDPE-2, HDPE-4 and LDPE-1.
- **One specimen per condition**, so there are no standard deviations.
- **Steel sample 3 %EL** uses the unlabelled cells R5 and R6 as repeat post-fracture readings. This has not been confirmed: the result is 2.88 % with all three readings and 3.63 % with R4 alone.
- **Polymer %EL is not the D638 quantity.** For necking materials, ASTM D638 asks for the nominal strain at break based on grip separation, which was not recorded.

## DSC (`dsc/`)

- Four TA Q2000 native files, analysed in TA Universal Analysis. There are no scripts for them in this folder.
  - `crystallinity.pdf` shows the TA analysis.
  - `figures/DSC.svg` is an annotated grayscale version.
- Method: a single ramp at 10 °C/min to 160 °C, starting from whatever temperature the cell was at; there was no equilibration step.
- The quenched LDPE scan started at 83.7 °C, so crystals that melt below that temperature were missed and its crystallinity is a lower bound.

## Reference documents in this folder

| File | Content |
|---|---|
| `Standard Test Methods for  Tension Testing of Metallic Materials.pdf` | ASTM E8/E8M-21 |
| `D638.38935.pdf` | ASTM D638-14 |
| `ASTM_D638-22.pdf` | ASTM D638-22 (English with Chinese translation); technically identical to D638-14 for the clauses used here |
| `ASTM-D638-22-en.pdf` | 4-page preview of ASTM D638-22 |
| `10.22063_poj.2025.35741.1368.pdf` | Dadache et al., *Polyolefins J.* 2025: heat treatment of LDPE |
| `J Polym Sci B Polym Phys - March 1987 - Popli - ….pdf` | Popli & Mandelkern, *J. Polym. Sci. B* 1987: mechanical properties of polyethylenes |

The standards and papers are copyrighted. Keep this repository private and do not redistribute them.

## Conventions for contributors

- Treat the raw data as read-only.
- Scripts in this folder build paths from their own location (`Path(__file__).resolve().parent`).
- The plotting style is copied from the template `../plot_line_scatter.py`. Copy the template into your own script; do not edit it.
- Write code comments in English, and only to say what the code does and how.
- A linear fit uses at least 5 points.
- Figures are written as SVG only, set by `OUTPUT_FORMATS` in the plot scripts. Add `"pdf"` if needed, but never EPS: it cannot store transparency.
- The plot scripts patch a private Matplotlib module (`matplotlib._mathtext`) to fix superscript placement, checked on Matplotlib 3.10. If a Matplotlib upgrade breaks it, delete that block; the only cost is that superscripts sit higher.

## More detail

- `../CLAUDE.md` (in Chinese) holds the full working notes: data formats, every method decision and its reason, and the reference values used in the memo.
- The module docstrings explain each method. For example, `calc_offset_yield.py` walks through the 0.2 % offset method step by step.
