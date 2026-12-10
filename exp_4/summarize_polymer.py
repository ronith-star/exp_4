"""Per-sample summary of the polymer tensile properties (exp_4), one .dat file per run.

For quick look-up while writing the report. Each file holds, for one specimen,
the elastic modulus, the yield strength, the tensile strength, the ductility and
the toughness, all computed from the exp_4 data by importing the scripts that
define them:
  E         calc_offset_yield_polymer.elastic_fit(), slope of the elastic line
  sigma_y   calc_yield_point_polymer.strength_properties(), ASTM D638-14 yield point
  UTS       the same, D638-14 tensile strength (at yield or at break)
  %EL       calc_elongation_polymer, gauge marks measured before and after fracture
  U_T       calc_toughness_polymer.toughness()
The header also gives the 0.2 % offset yield strength of
calc_offset_yield_polymer.elastic_fit() for comparison. The files go to
processed_data/polymer/summary/<run>_<material>_<speed>mm-min.dat.

Each data line holds the unrounded value, the reported value and, after "#",
the quantity, its unit and its source; np.loadtxt(path, comments="#") reads the
two numeric columns, one row per quantity in the order above.
"""

import numpy as np

import calc_elongation
import calc_elongation_polymer
import calc_offset_yield
import calc_offset_yield_polymer
import calc_toughness_polymer
import calc_yield_point_polymer
import process_polymer
import summarize_metal

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================

OUTPUT_DIR = process_polymer.OUTPUT_DIR / "summary"
OUTPUT_NAME_FMT = "{run}_{material}_{speed:g}mm-min.dat"
FILE_ENCODING = process_polymer.FILE_ENCODING
RUNS = list(process_polymer.RUNS)

# Significant figures of every reported value and of the values written in the
# notes; exp_4 reports without uncertainty. Measured inputs (A0, L0, caliper
# readings) are written as recorded.
REPORT_SIGFIGS = 3

FLOAT_FMT = "%.9g"

# Notes written into one run's file only.
SAMPLE_NOTES = {
    "LDPE-2": ["The yield point is the top of a broad, jagged maximum; sigma_y is its highest recorded stress.",
               "The maximum stress lies in the strain hardening just before fracture: tensile strength at break."],
    "HDPE-1": ["The load falls gradually from about 236 % strain (tearing). The stress at break is that of the",
               "last row above 10 % of the maximum load; the load is back to zero three rows later, at the",
               "fracture point."],
    "HDPE-2": ["At 5 mm/min the displacement moves in 0.146 mm steps, so the start of the curve is a staircase",
               "that crosses the offset line six times. The load drops twice near 7 MPa (probably grip slip)",
               "inside the elastic fit window."],
    "HDPE-3": ["At 500 mm/min the record holds six rows from the start of loading to fracture (11 % strain per",
               "row). The elastic line rests on the only two rows before the first maximum, so E is a two-point",
               "slope (R^2 = 1 by construction), and the offset line meets the straight segment between the",
               "rows at 16 % and 27 % strain from O': neither E nor the offset value is reliable. The yield",
               "point, the fracture point and U_T are coarse."],
    "HDPE-4": ["The load drops from 10.6 to 7.07 MPa (probably grip slip) inside the elastic fit window.",
               "The displacement reached its 10 V limit in the last rows before fracture; U_T carries the strain",
               "forward at the crosshead speed (process_polymer.corrected_strain())."],
}

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def sample_entries(run, cells):
    """Return (context, entries) for one run; each entry is (value, reported, description).

    context holds what the header needs: curve, elastic fit (with the 0.2 %
    offset yield strength), the offset value over the sensitivity windows, sheet
    row and label, the after-fracture readings, the measured and curve %EL dicts
    and the toughness dict.
    """
    strength = calc_yield_point_polymer.strength_properties(run)
    curve, fit = calc_offset_yield_polymer.elastic_fit(run)
    spread = calc_offset_yield_polymer.window_sensitivity(curve["strain"], curve["stress"], fit["fractions"])
    label, _, gauge, after = calc_elongation_polymer.sheet_row(cells, run, curve)
    measured = calc_elongation_polymer.measured_elongation(gauge, after)
    check = calc_elongation_polymer.curve_elongation(curve, fit)
    tough = calc_toughness_polymer.toughness(run)
    row, _ = calc_elongation_polymer.SAMPLE_ROWS[run]

    sig = lambda value: calc_offset_yield.round_sig(value, REPORT_SIGFIGS)
    window, (low, high) = fit["window"], fit["fractions"]
    fitted = curve["stress"][window]
    entries = [
        (fit["E"], sig(fit["E"]),
         f"E (MPa), elastic modulus: slope of the linear fit to {window.stop - window.start} rows, "
         f"{sig(fitted.min())}-{sig(fitted.max())} MPa, in the fit window {low:.0%}-{high:.0%} of the first "
         f"maximum, strain as a fraction; R^2 = {sig(fit['r2'])}"),
        (strength["yield_stress"], sig(strength["yield_stress"]),
         "sigma_y (MPa), yield strength: stress at the yield point, the first point of zero slope "
         f"(ASTM D638-14 A2.22, A2.23), at {sig(strength['yield_strain'])} % strain from O'"),
        (strength["tensile"], sig(strength["tensile"]),
         f"UTS (MPa), tensile strength at {strength['designation']}: maximum engineering stress (ASTM D638-14 "
         "A2.18; at yield when the maximum is the D638 yield point, at break when it lies after it), at "
         f"{sig(strength['tensile_strain'])} % strain from O'"),
        (measured["EL_meas"], sig(measured["EL_meas"]),
         "%EL (%), ductility: (gauge length after fracture - before) / L0 * 100, three caliper "
         f"readings each, exp_4_Data.xlsx row {row}"),
        (tough["U_T"], sig(tough["U_T"]),
         "U_T (MJ/m^3), toughness: area under the engineering stress-strain curve up to fracture"),
    ]
    context = {"curve": curve, "fit": fit, "spread": spread, "row": row,
               "label": label, "after": after, "measured": measured, "check": check, "tough": tough}
    return context, entries


def build_lines(run, ctx, entries):
    """Return the lines of one summary file: "#" header, then one line per quantity."""
    curve, measured, fit = ctx["curve"], ctx["measured"], ctx["fit"]
    decimals = max(0, -int(np.floor(np.log10(calc_elongation.LENGTH_RESOLUTION))))
    after = ", ".join(f"{value:.{decimals}f}" for value in ctx["after"])
    spread = [value for value in ctx["spread"] if np.isfinite(value)]
    shifts = ", ".join(f"{shift:+g}" if shift else "0" for shift in calc_offset_yield_polymer.SENSITIVITY_SHIFTS)
    sig = lambda value: calc_offset_yield.round_sig(value, REPORT_SIGFIGS)
    notes = list(SAMPLE_NOTES.get(run, []))
    if ctx["tough"]["U_saturation"] > 0:
        notes.append(f"The saturation correction adds {sig(ctx['tough']['U_saturation'])} MJ/m^3 to U_T.")
    header = [
        f"Sample {run}: {curve['material']}, crosshead speed {process_polymer.RUNS[run]['speed']:g} mm/min",
        "Tensile properties from the exp_4 data, MSE 2010 (summarize_polymer.py)",
        f"Specimen: A0 = {curve['area']:g} mm^2 (DAQ header); L0 = {measured['L0']:.{decimals}f} mm "
        f"(gauge length, mean of three caliper readings); exp_4_Data.xlsx row {ctx['row']} ({ctx['label']})",
        "Columns: value (unrounded), reported value, then the quantity, unit and source after '#'.",
        f"Reported values and the values in the notes: {REPORT_SIGFIGS} significant figures, without uncertainty,",
        f"  {calc_offset_yield.notation_note(REPORT_SIGFIGS)}.",
        "Notes:",
        f"  0.2 % offset yield strength, for comparison: {sig(fit['sigma_y'])} MPa at {sig(fit['eps_y'])} % "
        "strain from O'",
        "  (processed_data/polymer/offset_yield.dat). The offset line runs parallel to the elastic line of E",
        f"  from 0.2 % to the right of O' (O' at {sig(fit['e0'])} % recorded strain); the offset value is the",
        "  last crossing of the curve down through it before the first maximum. With both window bounds",
        f"  moved by {shifts}: {sig(min(spread))}-{sig(max(spread))} MPa, which is not an uncertainty.",
        "  One specimen per condition, so no average or standard deviation (D638-14 7.1 asks for five).",
        "  Stress = (load - load read after the break) / A0. With the first-row load as the zero every",
        f"  stress would be {sig(-curve['stress'][0])} MPa higher (process_polymer.LOAD_ZERO).",
        "  Strain is crosshead travel / L0, measured from O'. E is the slope of that curve and U_T the area",
        "  under it, so both count the extension of the whole length between the grips against L0.",
        "  D638-14 takes the modulus from an extensometer, never from the jaw separation (Note 11).",
        f"  %EL uses the gauge marks measured after fracture ({after} mm). D638-14 11.3 would report",
        "  nominal strain at break for a necking specimen. Elastic unloading of the curve gives "
        f"{sig(ctx['check']['EL_curve'])} %",
        "  (processed_data/polymer/elongation.dat), an upper bound: the curve counts extension outside the marks.",
        *(f"  {line}" for line in notes),
        "",
    ]
    lines = [f"# {line}".rstrip() for line in header]
    for value, reported, description in entries:
        lines.append(f"{FLOAT_FMT % value:<16}{reported:<10}# {description}")
    return lines


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    cells = calc_elongation.read_xlsx_cells(calc_elongation.XLSX_FILE, calc_elongation.XLSX_SHEET_PART)
    for run in RUNS:
        ctx, entries = sample_entries(run, cells)
        name = OUTPUT_NAME_FMT.format(run=run, material=summarize_metal.material_slug(ctx["curve"]["material"]),
                                      speed=process_polymer.RUNS[run]["speed"])
        path = OUTPUT_DIR / name
        with open(path, "w", encoding=FILE_ENCODING, newline="\n") as fh:
            fh.write("\n".join(build_lines(run, ctx, entries)) + "\n")
        print(f"Wrote {path.relative_to(process_polymer.BASE_DIR)}")
        for _, reported, description in entries:
            print(f"    {reported:>8}  {description.split(',')[0]}")


if __name__ == "__main__":
    main()
