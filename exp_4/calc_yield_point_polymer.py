"""Yield strength and tensile strength of the polymer tensile runs by ASTM D638-14 (exp_4).

D638-14 (exp_4/D638.38935.pdf) defines, on the nominal stress-strain curve:
  yield point (A2.22)       the first point at which an increase in strain occurs
                            without an increase in stress; only a curve with a point of
                            zero slope has one (Note A2.9)
  yield strength (A2.23)    unless otherwise specified, the stress at the yield point
  tensile strength (A2.18, 11.2)
                            the maximum stress sustained, designated "at yield" when it
                            occurs at the yield point and "at break" when it occurs at break
  tensile stress at yield / at break (11.2)
                            the stress at the yield point or at break where it is below
                            the maximum
All are reported to three significant figures (11.2). The summaries report the
yield strength and the tensile strength from here; the 0.2 % offset yield
strength of calc_offset_yield_polymer.py is for comparison.

How this script finds them on processed_data/polymer/<run>.dat:
  yield point       the first maximum, calc_offset_yield_polymer.first_maximum() (the
                    highest stress before the strain reaches its YIELD_SEARCH_STRAIN);
                    it counts as a point of zero slope when the stress after it, up to
                    that strain or the last loaded row, falls below
                    (1 - YIELD_DROP_MIN) times it
  tensile strength  the highest stress of the record, "at yield" when it is the yield
                    point and "at break" when it lies after it
  stress at break   the stress at the last loaded row, the row before the load drops
                    at the break (process_polymer.last_loaded_index()); the .dat goes
                    on to the fracture point, where the load is back to zero
  strains           measured from O' of calc_offset_yield_polymer.elastic_fit() (D638
                    A1.2); they are crosshead travel / L0, not the percent elongation of
                    D638 11.3.1
"""

import numpy as np

import calc_offset_yield
import calc_offset_yield_polymer
import process_polymer

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================

OUTPUT_FILE = process_polymer.OUTPUT_DIR / "yield_point.dat"
RUNS = list(process_polymer.RUNS)
FLOAT_FMT = "%.9g"

# Smallest fall of the stress after the first maximum, as a fraction of it, for
# the maximum to count as a point of zero slope.
YIELD_DROP_MIN = 0.05

# Significant figures of the reported strengths (D638-14 11.2).
STRESS_SIGFIGS = 3

# Columns of yield_point.dat, in order; table_row() fills them.
COLUMNS = [
    "run",
    "yield strength = stress at the yield point (MPa), unrounded",
    "strain at the yield point, crosshead travel / L0 measured from O' (%)",
    "lowest stress after the yield point up to YIELD_SEARCH_STRAIN or the last loaded row, as a fraction of the yield stress",
    "tensile strength = maximum stress of the record (MPa), unrounded",
    "strain at the maximum, from O' (%)",
    "tensile strength designation: yield or break (D638-14 A2.18)",
    "stress at break = stress at the last loaded row (MPa), unrounded",
    "strain at the last loaded row as recorded, from O' (%)",
    "yield strength reported to STRESS_SIGFIGS significant figures (MPa)",
    "tensile strength reported to STRESS_SIGFIGS significant figures (MPa)",
    "stress at break reported to STRESS_SIGFIGS significant figures (MPa)",
]

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def yield_point(strain, stress):
    """Return (row, drop) of the yield point; row is None when the curve has none.

    The candidate is calc_offset_yield_polymer.first_maximum(). drop is the
    lowest stress after it, up to the first row at YIELD_SEARCH_STRAIN or the
    last loaded row (process_polymer.last_loaded_index()), divided by its
    stress; the candidate is the yield point when drop < 1 - YIELD_DROP_MIN.
    """
    row, peak = calc_offset_yield_polymer.first_maximum(strain, stress)
    beyond = np.flatnonzero(strain >= calc_offset_yield_polymer.YIELD_SEARCH_STRAIN)
    stop = min(beyond[0] if len(beyond) else len(stress), process_polymer.last_loaded_index(stress) + 1)
    after = stress[row + 1:stop]
    drop = after.min() / peak if len(after) else np.nan
    return (row if drop < 1 - YIELD_DROP_MIN else None), drop


def strength_properties(run):
    """Return a dict with the D638 strength properties of one run.

    Keys: material, yield_row, yield_stress, yield_strain, drop, max_row,
    tensile, tensile_strain, designation, break_stress, break_strain. Strains
    are measured from O'.
    """
    curve, fit = calc_offset_yield_polymer.elastic_fit(run)
    strain, stress = curve["strain"], curve["stress"]
    eps = strain - fit["e0"]
    y_row, drop = yield_point(strain, stress)
    m_row = int(np.argmax(stress))
    b_row = process_polymer.last_loaded_index(stress)
    if y_row is None:
        print(f"    警告：{run} 的第一个极大值之后应力下降不到 {YIELD_DROP_MIN:.0%}，按 D638 Note A2.9 没有屈服点")
    return {"material": curve["material"],
            "yield_row": y_row,
            "yield_stress": stress[y_row] if y_row is not None else np.nan,
            "yield_strain": eps[y_row] if y_row is not None else np.nan,
            "drop": drop,
            "max_row": m_row, "tensile": stress[m_row], "tensile_strain": eps[m_row],
            "designation": "yield" if m_row == y_row else "break",
            "break_stress": stress[b_row], "break_strain": eps[b_row]}


def table_row(run, res):
    """Return one row of yield_point.dat as strings, in the order of COLUMNS."""
    numbers = [res["yield_stress"], res["yield_strain"], res["drop"],
               res["tensile"], res["tensile_strain"]]
    tail = [res["break_stress"], res["break_strain"]]
    reported = [calc_offset_yield.round_sig(value, STRESS_SIGFIGS)
                for value in (res["yield_stress"], res["tensile"], res["break_stress"])]
    return ([run] + [FLOAT_FMT % value for value in numbers] + [res["designation"]]
            + [FLOAT_FMT % value for value in tail] + reported)


def build_header(materials):
    """Build the "#" header lines of yield_point.dat: definitions, method, columns."""
    lines = [
        "Yield strength and tensile strength of the polymer tensile runs by ASTM D638-14, MSE 2010 exp_4",
        "  (calc_yield_point_polymer.py)",
        "Input: processed_data/polymer/<run>.dat (process_polymer.py), nominal stress (MPa)",
        "Runs: " + "; ".join(f"{run} {materials[run]}" for run in RUNS),
        "Yield point (A2.22): the first maximum, the highest stress below "
        f"YIELD_SEARCH_STRAIN = {calc_offset_yield_polymer.YIELD_SEARCH_STRAIN:g} %",
        f"  (calc_offset_yield_polymer.first_maximum()), taken as zero slope when the stress after it, up to "
        f"the last loaded row, falls by more than YIELD_DROP_MIN = {YIELD_DROP_MIN:g}.",
        "Yield strength (A2.23) = stress at the yield point. Tensile strength (A2.18) = maximum stress,",
        "  designated at yield when the maximum is the yield point, at break when it lies after it.",
        "Stress at break: stress at the last loaded row, the row before the load drops at the break",
        "  (process_polymer.last_loaded_index()); the .dat ends at the fracture point, where the load is back to zero.",
        f"Reported to {STRESS_SIGFIGS} significant figures (D638-14 11.2). Strains are crosshead travel / L0",
        "  from O' (calc_offset_yield_polymer.elastic_fit()), not the percent elongation of D638-14 11.3.1.",
        "The summary files report the yield strength and the tensile strength from here; the 0.2 % offset",
        "  yield strength (processed_data/polymer/offset_yield.dat) is for comparison.",
        "",
    ]
    lines += [f"col {index}: {label}" for index, label in enumerate(COLUMNS)]
    return lines


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    rows, materials = [], {}
    print("Yield strength and tensile strength by ASTM D638-14 "
          f"({STRESS_SIGFIGS} significant figures)")
    for run in RUNS:
        res = strength_properties(run)
        materials[run] = res["material"]
        rnd = lambda value: calc_offset_yield.round_sig(value, STRESS_SIGFIGS)
        print(f"  {run} ({res['material']}): yield strength {rnd(res['yield_stress'])} MPa at "
              f"{res['yield_strain']:.1f} % (stress after it falls to {res['drop']:.2f} of it); "
              f"tensile strength at {res['designation']} {rnd(res['tensile'])} MPa at "
              f"{res['tensile_strain']:.1f} %; stress at break {rnd(res['break_stress'])} MPa at "
              f"{res['break_strain']:.1f} %")
        rows.append(table_row(run, res))
    calc_offset_yield.write_table(OUTPUT_FILE, rows, build_header(materials))
    print(f"Wrote {OUTPUT_FILE.relative_to(process_polymer.BASE_DIR)}")


if __name__ == "__main__":
    main()
