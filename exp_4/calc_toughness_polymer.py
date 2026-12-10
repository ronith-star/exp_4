"""Toughness of the polymer tensile runs (exp_4): area under the stress-strain curve.

The toughness U_T is the energy absorbed per unit volume up to fracture, the
area under the engineering stress-strain curve:
    U_T = integral of sigma de, from the first row of the record to the fracture point
With sigma in MPa and e as a fraction (strain in % / 100), U_T is in MJ/m^3.
The curve is processed_data/polymer/<run>.dat, which ends at its fracture point,
where the load is back to zero (process_polymer.fracture_index()), so the
integral runs over the drop of the load at the break. The strain is
process_polymer.corrected_strain(): crosshead travel / L0, with the rows of a
saturated displacement carried forward at the crosshead speed. The integral is
the trapezoidal rule over the recorded points, as in calc_toughness.py.

Checks written next to U_T:
  - Simpson's rule over the same points;
  - the part of U_T from the rows left of O' (calc_offset_yield_polymer.elastic_fit());
  - the part added by the saturation correction: U_T minus the same integral
    over the strain as recorded.
"""

import numpy as np
from scipy.integrate import simpson

import calc_offset_yield
import calc_offset_yield_polymer
import process_polymer

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================

OUTPUT_FILE = process_polymer.OUTPUT_DIR / "toughness.dat"
RUNS = list(process_polymer.RUNS)
FLOAT_FMT = "%.9g"

# Columns of toughness.dat, in order; main() fills them.
COLUMNS = [
    "run",
    "e_f: strain at the fracture point, where the load is back to zero, recorded axis, saturation corrected (%)",
    "sigma_f: stress at the fracture point, about zero (MPa)",
    "U_T: toughness, trapezoidal rule over the whole record up to fracture (MJ/m^3)",
    "U_T by Simpson's rule over the same points (MJ/m^3)",
    "part of U_T from the rows left of O' (MJ/m^3)",
    "part of U_T added by the saturation correction (MJ/m^3)",
]

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def toughness(run):
    """Return a dict with U_T and its checks for one run.

    Reads the curve and O' with calc_offset_yield_polymer.elastic_fit(), takes
    the strain of process_polymer.corrected_strain() as a fraction and
    integrates the stress over it up to process_polymer.fracture_index().
    """
    curve, fit = calc_offset_yield_polymer.elastic_fit(run)
    stress = curve["stress"]
    strain, _ = process_polymer.corrected_strain(curve)
    f = process_polymer.fracture_index(stress)
    e, s = strain[:f + 1] / 100, stress[:f + 1]
    recorded = curve["strain"][:f + 1] / 100

    left = strain[:f + 1] < fit["e0"]                  # rows before O'
    u_left = np.trapezoid(s[left], e[left]) if left.sum() > 1 else 0.0
    u_t = np.trapezoid(s, e)
    return {"material": curve["material"], "e_f": strain[f], "sigma_f": stress[f],
            "U_T": u_t, "U_T_simpson": simpson(s, x=e), "U_left": u_left,
            "U_saturation": u_t - np.trapezoid(s, recorded)}


def build_header():
    """Build the "#" header lines of toughness.dat: definition, method, columns."""
    lines = [
        "Toughness of the polymer tensile runs, MSE 2010 exp_4 (calc_toughness_polymer.py)",
        "U_T = integral of sigma de over processed_data/polymer/<run>.dat from the first row to the",
        "  fracture point, where the load is back to zero; sigma in MPa (zeroed at the load after the",
        "  break), e as a fraction.",
        "Trapezoidal rule over the recorded points; Simpson's rule is the integration check.",
        "Strain is crosshead travel / L0 (process_polymer.corrected_strain(): a saturated displacement",
        "  is carried forward at the crosshead speed), so the area counts the extension of the whole",
        "  length between the grips against the gauge length L0.",
        "",
    ]
    lines += [f"col {index}: {label}" for index, label in enumerate(COLUMNS)]
    return lines


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    rows = []
    print("Toughness U_T = area under the engineering stress-strain curve up to fracture")
    for run in RUNS:
        res = toughness(run)
        print(f"  {run} ({res['material']}): U_T = {res['U_T']:.2f} MJ/m^3 "
              f"(Simpson {res['U_T_simpson']:.2f}; rows left of O' {res['U_left']:.3f}; "
              f"saturation correction {res['U_saturation']:.2f})")
        numbers = [res["e_f"], res["sigma_f"], res["U_T"], res["U_T_simpson"],
                   res["U_left"], res["U_saturation"]]
        rows.append([run] + [FLOAT_FMT % value for value in numbers])
    calc_offset_yield.write_table(OUTPUT_FILE, rows, build_header())
    print(f"Wrote {OUTPUT_FILE.relative_to(process_polymer.BASE_DIR)}")


if __name__ == "__main__":
    main()
