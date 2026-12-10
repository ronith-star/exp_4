"""Toughness of the metal tensile specimens (exp_4): area under the stress-strain curve.

The toughness U_T is the energy absorbed per unit volume up to fracture, the
area under the engineering stress-strain curve:
    U_T = integral of sigma de, from the start of the record to the fracture point
With sigma in MPa and e as a fraction (strain in % / 100), U_T is in MJ/m^3
(1 MPa times unit strain = 1 MJ/m^3).

The curve of each run to fracture is processed_data/metal/sample_<n>-2.dat, cut
at its fracture point by process_metal.fracture_index() (ASTM E8/E8M-21
7.11.3.3). The integral is the trapezoidal rule over the recorded points: each
pair of neighbouring rows i, i+1 adds (sigma_i + sigma_i+1) / 2 * (e_i+1 - e_i).

Three checks are written next to U_T:
  - Simpson's rule over the same points, for the integration error;
  - the part of U_T from the rows left of O' (e0 of calc_offset_yield Step 2),
    the toe before the strain origin that the whole-record integral includes;
  - the elastic energy the load train holds at fracture, which the crosshead
    strain adds to the area: 0.5 * sigma_f^2 * (1 / (100 m) - 1 / E_REF), with
    m the apparent elastic slope (MPa per %) and E_REF the steel's Young's
    modulus. It uses a literature E and is an estimate, not part of U_T.
"""

import numpy as np
from scipy.integrate import simpson

import calc_offset_yield
import process_metal

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================

OUTPUT_FILE = process_metal.OUTPUT_DIR / "toughness.dat"

# Samples and the run to fracture of each.
SAMPLES = [1, 2, 3]
RUN_TO_FRACTURE = "{n}-2"

# Young's modulus of steel for the load-train estimate (MPa), a literature value.
E_REF = 200000.0

FLOAT_FMT = "%.9g"

# Columns of toughness.dat, in order; main() fills them.
COLUMNS = [
    "sample",
    "e_f: strain at the fracture point, recorded axis (%)",
    "sigma_f: stress at the fracture point (MPa)",
    "U_T: toughness, trapezoidal rule over the whole record up to fracture (MJ/m^3)",
    "U_T by Simpson's rule over the same points (MJ/m^3)",
    "part of U_T from the rows left of O' (MJ/m^3)",
    "load-train elastic energy at fracture, 0.5 * sigma_f^2 * (1/(100 m) - 1/E_REF), estimate (MJ/m^3)",
    "that estimate as a share of U_T (%)",
]

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def toughness(run):
    """Return a dict with U_T and its checks for one run to fracture.

    Reads strain (%) and stress (MPa) with calc_offset_yield.read_curve(), keeps
    the rows up to process_metal.fracture_index(), turns strain into a fraction
    and integrates stress over it. m and e0 for the checks come from
    calc_offset_yield Step 2 with its FIT_LOW and FIT_HIGH.
    """
    strain, stress, material = calc_offset_yield.read_curve(run)
    f = process_metal.fracture_index(stress)
    e, s = strain[:f + 1] / 100, stress[:f + 1]        # strain as a fraction, up to fracture

    window = calc_offset_yield.select_fit_window(stress, calc_offset_yield.FIT_LOW,
                                                 calc_offset_yield.FIT_HIGH)
    m, _, _, e0 = calc_offset_yield.fit_elastic_line(strain, stress, window)
    left = e * 100 < e0                                # rows before O'
    u_left = np.trapezoid(s[left], e[left]) if left.sum() > 1 else 0.0

    return {"material": material, "e_f": strain[f], "sigma_f": stress[f],
            "U_T": np.trapezoid(s, e), "U_T_simpson": simpson(s, x=e),
            "U_left": u_left,
            "load_train": 0.5 * stress[f] ** 2 * (1 / (100 * m) - 1 / E_REF)}


def build_header():
    """Build the "#" header lines of toughness.dat: definition, method, columns."""
    lines = [
        "Toughness of the metal tensile specimens, MSE 2010 exp_4 (calc_toughness.py)",
        "U_T = integral of sigma de over run <n>-2 from the first row to the fracture point",
        "  (process_metal.fracture_index(), ASTM E8/E8M-21 7.11.3.3); sigma in MPa, e as a fraction.",
        "Trapezoidal rule over the recorded points; Simpson's rule is the integration check.",
        "Strain is crosshead travel / L0, so the area includes the elastic energy stored in the load",
        f"  train; the estimate uses E_REF = {E_REF / 1000:g} GPa (literature) and the apparent slope m",
        f"  of calc_offset_yield (FIT_LOW = {calc_offset_yield.FIT_LOW:g}, "
        f"FIT_HIGH = {calc_offset_yield.FIT_HIGH:g}).",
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
    for n in SAMPLES:
        res = toughness(RUN_TO_FRACTURE.format(n=n))
        share = res["load_train"] / res["U_T"] * 100
        print(f"  sample {n} ({res['material']}): U_T = {res['U_T']:.2f} MJ/m^3 "
              f"(Simpson {res['U_T_simpson']:.2f}; rows left of O' {res['U_left']:.3f}; "
              f"load-train estimate {res['load_train']:.2f} = {share:.1f} %)")
        numbers = [res["e_f"], res["sigma_f"], res["U_T"], res["U_T_simpson"],
                   res["U_left"], res["load_train"], share]
        rows.append([str(n)] + [FLOAT_FMT % value for value in numbers])
    calc_offset_yield.write_table(OUTPUT_FILE, rows, build_header())
    print(f"Wrote {OUTPUT_FILE.relative_to(process_metal.BASE_DIR)}")


if __name__ == "__main__":
    main()
