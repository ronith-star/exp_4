"""Per-sample summary of the metal tensile properties (exp_4), one .dat file per sample.

For quick look-up while writing the report. Each file holds, for one specimen,
the elastic modulus, the yield strength, the ultimate tensile strength, the
ductility and the toughness, all computed from the exp_4 data by importing the
scripts that define them:
  E         calc_modulus.modulus(), run <n>-1 (elastic loading)
  sigma_y   calc_offset_yield.offset_yield(), run <n>-2
  UTS       maximum engineering stress of run <n>-2
  %EL       calc_elongation.measured_elongation(), measured total lengths
  U_T       calc_toughness.toughness(), run <n>-2
The files go to processed_data/metal/summary/sample_<n>_<material>.dat, with the
material taken from the header of the run's .dat file.

Each data line holds the unrounded value, the reported value and, after "#",
the quantity, its unit and its source; np.loadtxt(path, comments="#") reads the
two numeric columns, one row per quantity in the order above.
"""

import re

import numpy as np

import calc_elongation
import calc_modulus
import calc_offset_yield
import calc_toughness
import process_metal

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================

OUTPUT_DIR = process_metal.OUTPUT_DIR / "summary"
OUTPUT_NAME_FMT = "sample_{n}_{material}.dat"
FILE_ENCODING = process_metal.OUTPUT_ENCODING
SAMPLES = [1, 2, 3]

# Significant figures of every reported value; exp_4 reports without uncertainty.
REPORT_SIGFIGS = 3

FLOAT_FMT = "%.9g"

# Notes written into one sample's file only.
SAMPLE_NOTES = {
    2: ["Discontinuous yielding: an upper yield point and a yield-point plateau; the 0.2 % offset",
        "line meets the curve on the plateau."],
    3: ["%EL uses the mean of three after-fracture total-length readings, cells R4, R5 and R6 of",
        "exp_4_Data.xlsx (R5 and R6 carry no label of their own)."],
}

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def material_slug(material):
    """Return the material for a file name: runs of characters other than letters, digits and "-" become "_"."""
    return re.sub(r"[^0-9A-Za-z-]+", "_", material).strip("_")


def specimen_line(run, gauge_length):
    """Return the specimen line: A0 from the header of the run's .dat file, L0 as given.

    gauge_length is the mean of the caliper readings, written to
    calc_elongation.LENGTH_RESOLUTION so that its trailing zero shows (50.90).
    """
    path = calc_offset_yield.DATA_DIR / calc_offset_yield.INPUT_NAME_FMT.format(run=run)
    area = "?"
    with open(path, encoding=FILE_ENCODING) as fh:
        for line in fh:
            match = re.search(r"A0 = ([0-9.]+) mm\^2", line)
            if match:
                area = match.group(1)
                break
    decimals = max(0, -int(np.floor(np.log10(calc_elongation.LENGTH_RESOLUTION))))
    return (f"Specimen: A0 = {area} mm^2 (DAQ header); L0 = {gauge_length:.{decimals}f} mm "
            "(gauge length, mean of three caliper readings)")


def sample_entries(n, cells):
    """Return (material, entries, L0) for one sample; each entry is (value, reported, description)."""
    run2, run1 = f"{n}-2", f"{n}-1"

    strain2, stress2, material = calc_offset_yield.read_curve(run2)
    yielding = calc_offset_yield.offset_yield(strain2, stress2, calc_offset_yield.FIT_LOW,
                                              calc_offset_yield.FIT_HIGH)
    elastic = calc_modulus.modulus(run1)
    low, high = calc_modulus.FIT_LOW, calc_modulus.FIT_HIGH
    fit_rows = elastic["window"].stop - elastic["window"].start
    measured = calc_elongation.measured_elongation(cells, calc_elongation.SAMPLE_CELLS[n])
    tough = calc_toughness.toughness(run2)

    round_sig = calc_offset_yield.round_sig
    entries = [
        (elastic["E"], round_sig(elastic["E"], REPORT_SIGFIGS),
         f"E (GPa), elastic modulus of run {run1} (elastic loading only): slope of the linear fit to "
         f"{fit_rows} rows over {low:.0%}-{high:.0%} of its peak stress, "
         f"{round_sig(low * elastic['peak'], REPORT_SIGFIGS)}-{round_sig(high * elastic['peak'], REPORT_SIGFIGS)} MPa, "
         f"strain as a fraction; R^2 = {elastic['r2_report']}"),
        (yielding["sigma_y"], round_sig(yielding["sigma_y"], REPORT_SIGFIGS),
         f"sigma_y (MPa), 0.2 % offset yield strength of run {run2}, offset laid off from O' "
         "(ASTM E8/E8M-21 7.7.1, X5.9)"),
        (stress2.max(), round_sig(stress2.max(), REPORT_SIGFIGS),
         f"UTS (MPa), ultimate tensile strength: maximum engineering stress of run {run2}"),
        (measured["EL_meas"], round_sig(measured["EL_meas"], REPORT_SIGFIGS),
         "%EL (%), ductility: (total length after fracture - total length before) / L0 * 100, "
         "caliper readings"),
        (tough["U_T"], round_sig(tough["U_T"], REPORT_SIGFIGS),
         f"U_T (MJ/m^3), toughness: area under the engineering stress-strain curve of run {run2} "
         "up to fracture"),
    ]
    return material, entries, measured["L0"]


def build_lines(n, material, specimen, entries):
    """Return the lines of one summary file: "#" header, then one line per quantity."""
    header = [
        f"Sample {n}: {material}",
        "Tensile properties from the exp_4 data, MSE 2010 (summarize_metal.py)",
        specimen,
        f"Runs: {n}-1 elastic loading to about 8 kN; {n}-2 loading to fracture",
        "Columns: value (unrounded), reported value, then the quantity, unit and source after '#'.",
        f"Reported values: {REPORT_SIGFIGS} significant figures, without uncertainty,",
        f"  {calc_offset_yield.notation_note(REPORT_SIGFIGS)}.",
        "Notes:",
        "  Strain is crosshead travel / L0, so E includes the compliance of the load train outside the",
        "  gauge length, and U_T the elastic energy stored in it (estimate in",
        "  processed_data/metal/toughness.dat).",
        "  No final gauge length was recorded; %EL counts the whole change in total length against L0.",
        *(f"  {line}" for line in SAMPLE_NOTES.get(n, [])),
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
    for n in SAMPLES:
        material, entries, gauge_length = sample_entries(n, cells)
        path = OUTPUT_DIR / OUTPUT_NAME_FMT.format(n=n, material=material_slug(material))
        lines = build_lines(n, material, specimen_line(f"{n}-2", gauge_length), entries)
        with open(path, "w", encoding=FILE_ENCODING, newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
        print(f"Wrote {path.relative_to(process_metal.BASE_DIR)}")
        for _, reported, description in entries:
            print(f"    {reported:>8}  {description.split(',')[0]}")


if __name__ == "__main__":
    main()
