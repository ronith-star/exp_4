"""Percent elongation (%EL) of the polymer tensile specimens (exp_4), two ways.

%EL = (permanent elongation) / L0 * 100, with L0 the original gauge length. The
measured route reads the gauge marks; the curve route takes the plastic strain
at the break by elastic unloading. The comparison checks the measured value.

Measured route
==============
exp_4_Data.xlsx holds three caliper readings of each specimen's gauge length
before the test (columns L-N) and three after fracture (columns P-R):
    L0 = mean of L-N,   L_f = mean of P-R
    dL_meas = L_f - L0,   %EL_meas = dL_meas / L0 * 100
The sheet's own averages and its column T are not read.

Curve route (elastic unloading from the last loaded row)
========================================================
processed_data/polymer/<run>.dat ends at the fracture point, where the load is
back to zero; the row before the load drops at the break is the last loaded
row (e_b, sigma_b) (process_polymer.last_loaded_index()). The elastic line
sigma = m * e + b and O' = e0 = -b / m are those of the 0.2 % offset method,
calc_offset_yield_polymer.elastic_fit() (its FIT_WINDOWS fractions of the first
maximum stress, by polymer).
    e_b - e0                 elongation at the break from O', elastic + plastic
    sigma_b / m              strain recovered along a line of slope m down to zero stress
    %EL_curve = e_b - e0 - sigma_b / m
    dL_curve = %EL_curve / 100 * L0
When the displacement is saturated at the last loaded row
(process_polymer.saturation_start()), e_b is the strain of the last unsaturated
row plus the crosshead speed times the time from that row to the last loaded
row, divided by L0.

Comparison
==========
    dL_meas - dL_curve,   %EL_meas - %EL_curve,   ratio = %EL_meas / %EL_curve
The curve strain is crosshead travel / L0: dL_curve is the permanent travel of
the whole length between the grips at fracture, dL_meas the permanent
extension between the gauge marks when they were read. Two more columns:
    lambda_g = L_f / L0                     draw ratio of the gauge section
    L_drawn  = L0 * %EL_curve / %EL_meas    original length that, drawn to lambda_g,
                                            gives dL_curve

Where each part lives in this script
====================================
  sheet_row()               reads one specimen's row and checks it against the DAQ header
  measured_elongation()     measured route
  curve_elongation()        curve route
  table_row(), build_header(), main()   report
"""

import calc_elongation
import calc_offset_yield
import calc_offset_yield_polymer
import process_polymer

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================
# Paths are anchored on this folder through the imported modules, so the
# script runs from anywhere.

XLSX_FILE = calc_elongation.XLSX_FILE
XLSX_SHEET_PART = calc_elongation.XLSX_SHEET_PART
OUTPUT_FILE = process_polymer.OUTPUT_DIR / "elongation.dat"

# Sheet row of each run and the text its column-A label must start with.
SAMPLE_ROWS = {
    "LDPE-1": (16, "LDPE 1 Rec"),
    "LDPE-2": (18, "LDPE 2 Quench"),
    "HDPE-1": (20, "HDPE 1 Rec"),
    "HDPE-2": (22, "HDPE 2 Rec"),
    "HDPE-3": (24, "HDPE 3 Rec"),
    "HDPE-4": (26, "HDPE 4 Quench"),
}
AREA_COL = "K"               # cross-sectional area computed by the sheet (mm^2)
GAUGE_COLS = "LMN"           # gauge length before the test, three readings (mm)
AFTER_COLS = "PQR"           # gauge length after fracture, three readings (mm)
HEADER_TOL = 0.0051          # largest |sheet - DAQ header| for A0 and L0, header written to 0.01

FLOAT_FMT = "%.9g"

# Columns of elongation.dat, in order; table_row() fills them.
COLUMNS = [
    "run",
    "L0: gauge length before, mean of three readings (mm)",
    "L_f: gauge length after fracture, mean of three readings (mm)",
    "spread of the three after-fracture readings, max - min (mm)",
    "dL_meas = L_f - L0 (mm)",
    "%EL_meas = dL_meas / L0 * 100 (%)",
    "rows in the elastic fit window",
    "m: elastic slope (MPa per % strain)",
    "R^2 of the elastic fit",
    "e0: O', recorded axis (%)",
    "e_b as recorded: strain at the last loaded row, the row before the load drops at the break (%)",
    "e_b used: as recorded, or extrapolated past a saturated displacement (%)",
    "sigma_b: stress at the last loaded row, the stress at break (MPa)",
    "e_b - e0: elongation at the break from O', elastic + plastic (%)",
    "sigma_b / m: elastic strain recovered at the break (%)",
    "%EL_curve = e_b - e0 - sigma_b / m (%)",
    "dL_curve = %EL_curve / 100 * L0 (mm)",
    "dL_meas - dL_curve (mm)",
    "%EL_meas - %EL_curve (percentage points)",
    "ratio = %EL_meas / %EL_curve",
    "lambda_g = L_f / L0, draw ratio of the gauge section",
    "L_drawn = L0 * %EL_curve / %EL_meas (mm)",
]

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def sheet_row(cells, run_name, curve):
    """Return (label, A0 of the sheet, gauge readings, after-fracture readings) of one run.

    Checks the column-A label, then that the sheet's A0 and mean gauge length
    agree with the A0 and L0 of the run's DAQ header within HEADER_TOL.
    """
    row, expected = SAMPLE_ROWS[run_name]
    label = str(cells.get(f"A{row}", "")).strip()
    if not label.startswith(expected):
        raise ValueError(f"{XLSX_FILE.name} 的 A{row} 应以“{expected}”开头，实际为 {label!r}，行可能移动过")
    area = calc_elongation.readings(cells, [f"{AREA_COL}{row}"])[0]
    gauge = calc_elongation.readings(cells, [f"{c}{row}" for c in GAUGE_COLS])
    after = calc_elongation.readings(cells, [f"{c}{row}" for c in AFTER_COLS])
    if abs(area - curve["area"]) > HEADER_TOL or abs(gauge.mean() - curve["gage"]) > HEADER_TOL:
        raise ValueError(f"{label}：表中 A0 = {area:.4f}、L0 = {gauge.mean():.4f}，DAQ 头部为 "
                         f"{curve['area']:g}、{curve['gage']:g}，文件与行的对应可能有误")
    return label, area, gauge, after


def measured_elongation(gauge, after):
    """Measured route: return a dict of L0, L_f, the reading spread, dL_meas and %EL_meas."""
    d_meas = after.mean() - gauge.mean()
    return {"L0": gauge.mean(), "L_f": after.mean(), "spread": after.max() - after.min(),
            "dL_meas": d_meas, "EL_meas": d_meas / gauge.mean() * 100}


def curve_elongation(curve, fit):
    """Curve route for one run: return a dict of the elastic fit, last loaded row, recovery and %EL_curve.

    curve and fit are the two values calc_offset_yield_polymer.elastic_fit() returns.
    """
    strain, stress = curve["strain"], curve["stress"]
    window, m, r2, e0 = fit["window"], fit["m"], fit["r2"], fit["e0"]
    b = process_polymer.last_loaded_index(stress)
    # A saturated displacement is carried forward at the crosshead speed.
    corrected, sat = process_polymer.corrected_strain(curve)
    e_b = corrected[b]

    recovery = stress[b] / m
    el_curve = e_b - e0 - recovery
    return {"n_fit": window.stop - window.start, "m": m, "r2": r2, "e0": e0,
            "e_b_recorded": strain[b], "e_b": e_b, "saturated_from": sat if sat is not None and sat <= b else None,
            "sigma_b": stress[b], "at_break": e_b - e0, "recovery": recovery, "EL_curve": el_curve,
            "dL_curve": el_curve / 100 * curve["gage"]}


def table_row(run_name, meas, res):
    """Return one row of elongation.dat as strings, in the order of COLUMNS."""
    numbers = [
        meas["L0"], meas["L_f"], meas["spread"], meas["dL_meas"], meas["EL_meas"],
        res["n_fit"], res["m"], res["r2"], res["e0"], res["e_b_recorded"], res["e_b"],
        res["sigma_b"], res["at_break"], res["recovery"], res["EL_curve"], res["dL_curve"],
        meas["dL_meas"] - res["dL_curve"], meas["EL_meas"] - res["EL_curve"],
        meas["EL_meas"] / res["EL_curve"], meas["L_f"] / meas["L0"],
        meas["L0"] * res["EL_curve"] / meas["EL_meas"],
    ]
    return [run_name] + [FLOAT_FMT % value for value in numbers]


def build_header(materials, saturated):
    """Build the "#" header lines of elongation.dat: sources, method, columns.

    saturated lists the runs whose e_b was extrapolated past a saturated displacement.
    """
    sat_text = ", ".join(saturated) if saturated else "none"
    lines = [
        "Percent elongation of the polymer tensile specimens, MSE 2010 exp_4 (calc_elongation_polymer.py)",
        f"Measured: {XLSX_FILE.name}, gauge length before (columns {','.join(GAUGE_COLS)}) and after "
        f"fracture (columns {','.join(AFTER_COLS)}), three caliper readings each (mm)",
        "  Rows: " + "; ".join(f"{run} = row {row} ({materials[run]})"
                               for run, (row, _) in SAMPLE_ROWS.items()),
        "Curve: processed_data/polymer/<run>.dat (process_polymer.py), unloaded from the last loaded row,",
        "  the row before the load drops at the break (process_polymer.last_loaded_index()).",
        "  %EL_curve = e_b - e0 - sigma_b / m: plastic strain at the break from O' after unloading along",
        "  the elastic slope m; m and e0 from calc_offset_yield_polymer.elastic_fit() (fit window",
        f"  {calc_offset_yield_polymer.fit_windows_text()} of the first maximum stress).",
        "  The curve strain is crosshead travel / L0. e_b extrapolated at the measured crosshead speed",
        f"  past a saturated displacement (col 10 as recorded, col 11 used): {sat_text}.",
        "L_drawn: the original length that, drawn to the gauge's draw ratio lambda_g, gives dL_curve.",
        "",
    ]
    lines += [f"col {index}: {label}" for index, label in enumerate(COLUMNS)]
    return lines


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    cells = calc_elongation.read_xlsx_cells(XLSX_FILE, XLSX_SHEET_PART)
    rows, materials, saturated = [], {}, []
    print("Percent elongation: measured (gauge marks) vs curve (elastic unloading from the last loaded row)")
    for run_name in SAMPLE_ROWS:
        curve, fit = calc_offset_yield_polymer.elastic_fit(run_name)
        materials[run_name] = curve["material"]
        label, _, gauge, after = sheet_row(cells, run_name, curve)
        meas = measured_elongation(gauge, after)
        res = curve_elongation(curve, fit)
        readings_text = ", ".join(f"{value:.2f}" for value in after)
        print(f"  {run_name} ({label}; {curve['material']}): %EL_meas = {meas['EL_meas']:.1f} % "
              f"(L0 {meas['L0']:.3f} mm, L_f {meas['L_f']:.3f} mm from {readings_text})")
        sat_text = (f", e_b extrapolated from {res['e_b_recorded']:.2f} % past the saturated displacement"
                    if res["saturated_from"] is not None else "")
        print(f"           %EL_curve = {res['EL_curve']:.1f} % (e_b - e0 = {res['at_break']:.1f} %, "
              f"sigma_b / m = {res['recovery']:.2f} %; m {res['m']:.3f} MPa/%, {res['n_fit']} rows, "
              f"R^2 {res['r2']:.4f}{sat_text})")
        print(f"           dL_meas - dL_curve = {meas['dL_meas'] - res['dL_curve']:+.2f} mm "
              f"(reading spread {meas['spread']:.2f} mm); ratio {meas['EL_meas'] / res['EL_curve']:.3f}; "
              f"L_drawn {meas['L0'] * res['EL_curve'] / meas['EL_meas']:.1f} mm")
        rows.append(table_row(run_name, meas, res))
        if res["saturated_from"] is not None:
            saturated.append(run_name)
    calc_offset_yield.write_table(OUTPUT_FILE, rows, build_header(materials, saturated))
    print(f"Wrote {OUTPUT_FILE.relative_to(process_polymer.BASE_DIR)}")


if __name__ == "__main__":
    main()
