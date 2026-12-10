"""Percent elongation (%EL) of the metal tensile specimens (exp_4), two ways.

Ductility here is the percent elongation, %EL = (permanent elongation) / L0 * 100,
with L0 the original gauge length. It is computed from two independent sources
and the results are compared. The measured route gives the reported %EL
(summarize_metal.py); the curve route is the cross-check.

Measured route (ASTM E8/E8M-21 7.11.2, elongation after fracture)
================================================================
exp_4_Data.xlsx holds caliper readings of each specimen: the gauge length and
the total length before the test, and the total length after fracture with the
broken halves fitted together. No final gauge length was recorded for the
metals, so the permanent elongation is taken from the total length:
    dL_total = (total length after) - (total length before)
    %EL_meas = dL_total / L0 * 100
which counts all permanent elongation of the specimen against the gauge length.

Curve route (elastic unloading from the fracture point)
=======================================================
The engineering stress-strain curve of the run to fracture (<n>-2) ends at the
fracture point (e_f, sigma_f), the last row before the sudden load drop (E8
7.11.3.3, applied by process_metal.py). The elastic fit of calc_offset_yield
(Step 2, same window) gives the elastic slope m and the strain origin O' (e0).
    e_f - e0                 elongation at fracture from O', elastic + plastic (E8 7.11.3)
    sigma_f / m              elastic strain recovered when the load drops to zero along
                             a line of slope m through the fracture point
    %EL_curve = e_f - e0 - sigma_f / m
                             plastic strain at fracture from O'
    dL_curve = %EL_curve / 100 * L0
The strain of the curve is crosshead travel / L0, so dL_curve is the permanent
crosshead travel after the toe, the same quantity dL_total measures on the
specimen. m is the apparent slope of the crosshead curve, so sigma_f / m removes
the elastic part of the specimen and of the machine together.

Where each part lives in this script
====================================
  read_xlsx_cells()         reads the cell values of the worksheet
  measured_elongation()     measured route for one sample
  curve_elongation()        curve route for one sample
  table_row(), build_header(), write_table(), main()   report
"""

import re
import zipfile
import xml.etree.ElementTree as ET

import numpy as np

import calc_offset_yield
import process_metal

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================
# Paths are anchored on this folder through process_metal.BASE_DIR, so the
# script runs from anywhere.

XLSX_FILE = process_metal.BASE_DIR / "exp_4_Data.xlsx"
LENGTH_RESOLUTION = 0.01                               # caliper resolution of the readings (mm)
XLSX_SHEET_PART = "xl/worksheets/sheet1.xml"         # Sheet1 inside the .xlsx zip
OUTPUT_FILE = process_metal.OUTPUT_DIR / "elongation.dat"
FILE_ENCODING = process_metal.OUTPUT_ENCODING

# Cells of each metal sample in Sheet1. "label" is the column-A cell and the text
# it must start with; the readings are caliper values in mm. The sheet's own
# averages (columns L, Q, S) are not read. Sample 3 has two more readings, R5
# and R6, with no label of their own directly below its final total length R4;
# they are taken as repeat readings of that length (the sheet's S4 uses R4 only).
SAMPLE_CELLS = {
    1: {"label": ("A3", "1 White Cold Rolled"),
        "gauge": ["I3", "J3", "K3"],
        "total_before": ["N3", "O3", "P3"],
        "total_after": ["R3"]},
    2: {"label": ("A2", "2 Black Hot Rolled"),
        "gauge": ["I2", "J2", "K2"],
        "total_before": ["N2", "O2", "P2"],
        "total_after": ["R2"]},
    3: {"label": ("A4", "Quenched"),
        "gauge": ["I4", "J4", "K4"],
        "total_before": ["N4", "O4", "P4"],
        "total_after": ["R4", "R5", "R6"]},
}

# Run to fracture of each sample, analysed by the curve route.
RUN_TO_FRACTURE = "{n}-2"

FLOAT_FMT = "%.9g"
COLUMN_SEP = "  "

# Columns of elongation.dat, in order; table_row() fills them.
COLUMNS = [
    "sample",
    "L0: gauge length before, mean of the readings (mm)",
    "total length before, mean of the readings (mm)",
    "total length after fracture, mean of the readings (mm)",
    "number of total-length readings after fracture",
    "dL_total = total after - total before (mm)",
    "%EL_meas = dL_total / L0 * 100 (%)",
    "e_f: strain at the fracture point, recorded axis (%)",
    "sigma_f: stress at the fracture point (MPa)",
    "e0: O', recorded axis (%)",
    "e_f - e0: elongation at fracture from O', elastic + plastic (%)",
    "sigma_f / m: elastic strain recovered at fracture (%)",
    "%EL_curve = e_f - e0 - sigma_f / m: plastic strain at fracture from O' (%)",
    "dL_curve = %EL_curve / 100 * L0 of the curve (mm)",
    "dL_total - dL_curve (mm)",
    "%EL_meas - %EL_curve (percentage points)",
]

# =====================================================================
#                              FUNCTIONS
# =====================================================================

XLSX_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def read_xlsx_cells(path, sheet_part):
    """Return {cell reference: value} for one worksheet of an .xlsx file.

    Reads the zip parts with the standard library: the shared strings, then each
    <c> element of the worksheet. Shared and formula strings come back as str,
    everything else as float; a formula cell gives its cached value.
    """
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared = ["".join(t.text or "" for t in si.iter(f"{{{XLSX_NS}}}t"))
                      for si in root.findall(f"{{{XLSX_NS}}}si")]
        sheet = ET.fromstring(z.read(sheet_part))
    cells = {}
    for c in sheet.iter(f"{{{XLSX_NS}}}c"):
        v = c.find(f"{{{XLSX_NS}}}v")
        if v is None or v.text is None:
            continue
        kind = c.get("t")
        if kind == "s":
            cells[c.get("r")] = shared[int(v.text)]
        elif kind == "str":
            cells[c.get("r")] = v.text
        else:
            cells[c.get("r")] = float(v.text)
    return cells


def readings(cells, refs):
    """Return the numeric values of the cells refs as an array; stop on an empty cell."""
    missing = [ref for ref in refs if not isinstance(cells.get(ref), float)]
    if missing:
        raise ValueError(f"{XLSX_FILE.name} 的单元格 {missing} 没有数值")
    return np.array([cells[ref] for ref in refs])


def measured_elongation(cells, spec):
    """Measured route for one sample: return a dict of L0, totals, dL_total and %EL_meas.

    Checks the label cell first, so a shifted row stops the script instead of
    reading another sample's values.
    """
    ref, expected = spec["label"]
    if not str(cells.get(ref, "")).strip().startswith(expected):
        raise ValueError(f"{XLSX_FILE.name} 的 {ref} 应以“{expected}”开头，"
                         f"实际为 {cells.get(ref)!r}，行可能移动过")
    gauge = readings(cells, spec["gauge"])
    before = readings(cells, spec["total_before"])
    after = readings(cells, spec["total_after"])
    d_total = after.mean() - before.mean()
    return {"L0": gauge.mean(), "total_before": before.mean(),
            "total_after": after.mean(), "n_after": len(after),
            "after_readings": after, "dL_total": d_total,
            "EL_meas": d_total / gauge.mean() * 100}


def curve_gauge_length(run):
    """Return the gauge length L0 (mm) that process_metal.py divided by, from the .dat header."""
    path = calc_offset_yield.DATA_DIR / calc_offset_yield.INPUT_NAME_FMT.format(run=run)
    with open(path, encoding=FILE_ENCODING) as fh:
        for line in fh:
            match = re.search(r"L0 = ([0-9.]+) mm", line)
            if match:
                return float(match.group(1))
    raise ValueError(f"{path.name} 的头部里没有 L0")


def curve_elongation(run):
    """Curve route for one run: return a dict of the fracture point, O', recovery and %EL_curve.

    The fracture point is process_metal.fracture_index(). m and e0 come from
    calc_offset_yield Step 2 with its FIT_LOW and FIT_HIGH.
    """
    strain, stress, _ = calc_offset_yield.read_curve(run)
    window = calc_offset_yield.select_fit_window(stress, calc_offset_yield.FIT_LOW,
                                                 calc_offset_yield.FIT_HIGH)
    m, _, _, e0 = calc_offset_yield.fit_elastic_line(strain, stress, window)
    f = process_metal.fracture_index(stress)
    e_f, sigma_f = strain[f], stress[f]
    recovery = sigma_f / m
    el_curve = e_f - e0 - recovery
    return {"e_f": e_f, "sigma_f": sigma_f, "e0": e0, "m": m,
            "at_fracture": e_f - e0, "recovery": recovery, "EL_curve": el_curve,
            "dL_curve": el_curve / 100 * curve_gauge_length(run)}


def table_row(n, meas, curve):
    """Return one row of elongation.dat as strings, in the order of COLUMNS."""
    numbers = [
        meas["L0"], meas["total_before"], meas["total_after"], meas["n_after"],
        meas["dL_total"], meas["EL_meas"],
        curve["e_f"], curve["sigma_f"], curve["e0"], curve["at_fracture"],
        curve["recovery"], curve["EL_curve"], curve["dL_curve"],
        meas["dL_total"] - curve["dL_curve"], meas["EL_meas"] - curve["EL_curve"],
    ]
    return [str(n)] + [FLOAT_FMT % value for value in numbers]


def build_header():
    """Build the "#" header lines of elongation.dat: sources, method, assumptions, columns."""
    lines = [
        "Percent elongation of the metal tensile specimens, MSE 2010 exp_4 (calc_elongation.py)",
        f"Measured: {XLSX_FILE.name} (caliper readings, mm); curve: processed_data/metal/sample_<n>-2.dat",
        "Measured route: %EL_meas = (total length after - total length before) / L0 * 100;",
        "  no final gauge length was recorded, so all permanent elongation is counted against L0.",
        "Curve route: %EL_curve = e_f - e0 - sigma_f / m, the plastic strain at the fracture point",
        "  (E8/E8M-21 7.11.3.3) from O' after elastic unloading along the elastic slope m;",
        f"  m and e0 from calc_offset_yield (FIT_LOW = {calc_offset_yield.FIT_LOW:g}, "
        f"FIT_HIGH = {calc_offset_yield.FIT_HIGH:g}).",
        "Cells: " + "; ".join(f"sample {n}: gauge {','.join(s['gauge'])}, before "
                              f"{','.join(s['total_before'])}, after {','.join(s['total_after'])}"
                              for n, s in SAMPLE_CELLS.items()),
        "Strain of the curve is crosshead travel / L0 (see CLAUDE.md).",
        "",
    ]
    lines += [f"col {index}: {label}" for index, label in enumerate(COLUMNS)]
    return lines


def write_table(path, rows, header_lines):
    """Write elongation.dat: "#" header lines, then one row per sample, ASCII only."""
    with open(path, "w", encoding=FILE_ENCODING, newline="\n") as fh:
        for line in header_lines:
            fh.write(f"# {line}\n".replace(" \n", "\n"))
        for row in rows:
            fh.write(COLUMN_SEP.join(row) + "\n")


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    cells = read_xlsx_cells(XLSX_FILE, XLSX_SHEET_PART)
    rows = []
    print("Percent elongation: measured (total length) vs curve (plastic strain at fracture from O')")
    for n, spec in SAMPLE_CELLS.items():
        meas = measured_elongation(cells, spec)
        curve = curve_elongation(RUN_TO_FRACTURE.format(n=n))
        readings_text = ", ".join(f"{value:.2f}" for value in meas["after_readings"])
        print(f"  sample {n}: %EL_meas = {meas['EL_meas']:.2f} % "
              f"(dL_total {meas['dL_total']:.3f} mm over L0 {meas['L0']:.3f} mm; "
              f"after-fracture readings {readings_text} mm)")
        print(f"            %EL_curve = {curve['EL_curve']:.2f} % "
              f"(e_f - e0 = {curve['at_fracture']:.2f} %, recovery {curve['recovery']:.2f} %; "
              f"dL_curve {curve['dL_curve']:.3f} mm)")
        print(f"            difference {meas['dL_total'] - curve['dL_curve']:+.3f} mm, "
              f"{meas['EL_meas'] - curve['EL_curve']:+.2f} percentage points")
        rows.append(table_row(n, meas, curve))
    write_table(OUTPUT_FILE, rows, build_header())
    print(f"Wrote {OUTPUT_FILE.relative_to(process_metal.BASE_DIR)}")


if __name__ == "__main__":
    main()
