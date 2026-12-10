"""Elastic modulus E of the metal specimens (exp_4), from the elastic loading runs.

Each <n>-1 run loads its specimen to about 8 kN (about 286 MPa) and stays
elastic. The modulus is the slope of the least-squares line sigma = m * e + b
through the rising-branch points between FIT_LOW and FIT_HIGH of the run's peak
stress (25-85 %, about 72-242 MPa, the same stress range for all three samples):
    E = m / 10    (GPa, with m in MPa per % strain)
The window is picked by calc_offset_yield.select_fit_window() and fitted by
calc_offset_yield.fit_elastic_line(), which also returns R^2 and O' = -b / m.

Strain is crosshead travel / L0, so E includes the compliance of the load
train and is not the steel's Young's modulus (see CLAUDE.md). The local slope
rises with load across the window, so E is the mean stiffness over that stress
range. The OLS standard error of the slope,
    SE_m = sqrt(SSR / (n - 2) / S_xx),
assumes independent residuals; the residuals here follow that curvature, which
their lag-1 autocorrelation (written next to SE) shows, so SE understates the
uncertainty of E.
"""

import numpy as np

import calc_offset_yield
import process_metal

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================

OUTPUT_FILE = process_metal.OUTPUT_DIR / "modulus.dat"

# Elastic loading runs, one per sample.
RUNS = ["1-1", "2-1", "3-1"]

# Fit window as fractions of the run's peak stress.
FIT_LOW = 0.25
FIT_HIGH = 0.85

# Reported values: E and R^2 to REPORT_SIGFIGS significant figures, without
# uncertainty (exp_4 reports every value this way).
REPORT_SIGFIGS = 3

FLOAT_FMT = "%.9g"

# Columns of modulus.dat, in order; main() fills them.
COLUMNS = [
    "sample",
    "peak stress of the run (MPa)",
    "rows in the fit window",
    "lowest stress in the window (MPa)",
    "highest stress in the window (MPa)",
    "m: slope (MPa per % strain)",
    "b: intercept (MPa)",
    "R^2",
    "E = m / 10 (GPa)",
    "SE of E, OLS (GPa); assumes independent residuals",
    "lag-1 autocorrelation of the residuals",
    "O' = -b / m, recorded strain axis (%)",
    "E reported, REPORT_SIGFIGS significant figures (GPa)",
    "R^2 reported, REPORT_SIGFIGS significant figures",
]

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def modulus(run):
    """Return a dict with the modulus fit of one elastic loading run.

    Keys: peak, window (the row slice), stress_min, stress_max, m, b, r2, e0,
    E, se, lag1, and the report strings E_report, r2_report.
    """
    strain, stress, _ = calc_offset_yield.read_curve(run)
    window = calc_offset_yield.select_fit_window(stress, FIT_LOW, FIT_HIGH)
    m, b, r2, e0 = calc_offset_yield.fit_elastic_line(strain, stress, window)
    x, y = strain[window], stress[window]
    residual = y - (m * x + b)
    se_m = np.sqrt(np.sum(residual ** 2) / (len(x) - 2) / np.sum((x - x.mean()) ** 2))
    return {"peak": stress.max(), "window": window,
            "stress_min": y.min(), "stress_max": y.max(),
            "m": m, "b": b, "r2": r2, "e0": e0,
            "E": m / 10, "se": se_m / 10,
            "lag1": np.corrcoef(residual[:-1], residual[1:])[0, 1],
            "E_report": calc_offset_yield.round_sig(m / 10, REPORT_SIGFIGS),
            "r2_report": calc_offset_yield.round_sig(r2, REPORT_SIGFIGS)}


def build_header():
    """Build the "#" header lines of modulus.dat: method, caveats, columns."""
    lines = [
        "Elastic modulus E of the metal specimens, MSE 2010 exp_4 (calc_modulus.py)",
        "Runs <n>-1 (elastic loading to about 8 kN). Least-squares line sigma = m*e + b through the",
        f"  rising-branch points from FIT_LOW to FIT_HIGH of the peak stress (FIT_LOW = {FIT_LOW:g}, "
        f"FIT_HIGH = {FIT_HIGH:g}).",
        "Strain is crosshead travel / L0, so E includes the load-train compliance and is not the",
        "  steel's Young's modulus. The local slope rises with load across the window; the residuals",
        "  follow that curvature (see the lag-1 autocorrelation), so the OLS SE understates the",
        "  uncertainty of E.",
        f"Reported: E and R^2 to {REPORT_SIGFIGS} significant figures, without uncertainty; the",
        "  SE column describes the fit only.",
        "",
    ]
    lines += [f"col {index}: {label}" for index, label in enumerate(COLUMNS)]
    return lines


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    rows = []
    print(f"Elastic modulus E, runs <n>-1, fit over {FIT_LOW:.0%}-{FIT_HIGH:.0%} of the peak stress")
    for run in RUNS:
        res = modulus(run)
        n_rows = res["window"].stop - res["window"].start
        print(f"  {run}: E = {res['E_report']} GPa ({n_rows} rows, "
              f"{res['stress_min']:.1f}-{res['stress_max']:.1f} MPa, R^2 {res['r2_report']}, "
              f"SE {res['se']:.2f} GPa, lag-1 {res['lag1']:.2f}); O' {res['e0']:.3f} %")
        numbers = [res["peak"], n_rows, res["stress_min"], res["stress_max"], res["m"], res["b"],
                   res["r2"], res["E"], res["se"], res["lag1"], res["e0"]]
        rows.append([run.split("-")[0]] + [FLOAT_FMT % value for value in numbers]
                    + [res["E_report"], res["r2_report"]])
    calc_offset_yield.write_table(OUTPUT_FILE, rows, build_header())
    print(f"Wrote {OUTPUT_FILE.relative_to(process_metal.BASE_DIR)}")


if __name__ == "__main__":
    main()
