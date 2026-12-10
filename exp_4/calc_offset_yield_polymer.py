"""0.2 % offset yield strength of the polymer tensile runs (exp_4), for comparison.

The reported polymer yield strength is the ASTM D638 yield point
(calc_yield_point_polymer.py). This script's elastic fit, elastic_fit(), gives O' and the elastic slope to
calc_yield_point_polymer.py, calc_elongation_polymer.py, calc_toughness_polymer.py,
summarize_polymer.py and plot_polymer.py.

Applies the 0.2 % offset method of calc_offset_yield.py to the curves that
process_polymer.py writes to processed_data/polymer/, prints the results and
writes processed_data/polymer/offset_yield.dat. The method, its four steps and
the figure of the offset construction are described in calc_offset_yield.py;
this script imports its Steps 2b-4 (fit_elastic_line, strain_from_origin,
offset_line, find_intersection) and its report helpers.

Two steps differ from the metal script:
  Step 2a  The fit window is low to high times the first maximum stress
           (first_maximum(): the highest stress before the strain reaches
           YIELD_SEARCH_STRAIN) instead of the peak stress, with (low, high)
           from FIT_WINDOWS by polymer (fit_window_fractions()). When fewer than
           FIT_MIN_ROWS rows fall in the window, it takes in the rows below it
           while they lie at or above FIT_FLOOR, then the rows above it while
           they lie before the first maximum.
  Step 4   The intersection is the last crossing of the curve down through the
           offset line before the first maximum: the search starts at the row
           after the last row, from the start of the window up to the first
           maximum, that lies above the offset line.
The first maximum (stress and strain) is written next to sigma_y.

Where each step lives in this script
====================================
  Step 1    process_polymer.read_dat()
  Step 2a   fit_window_fractions(), first_maximum(), select_fit_window()
  Step 2b-4 calc_offset_yield.fit_elastic_line(), strain_from_origin(),
            offset_line(), find_intersection(), run by offset_yield()
  Shared    elastic_fit(): Step 2 of a run with its FIT_WINDOWS fractions and
            the modulus E, for the figures, the summaries and
            calc_elongation_polymer.py
  Check     sensitivity_windows(), window_sensitivity()
  Report    table_row(), build_header(), main()
"""

import numpy as np

import calc_offset_yield
import process_polymer

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================

OUTPUT_FILE = process_polymer.OUTPUT_DIR / "offset_yield.dat"
RUNS = list(process_polymer.RUNS)
FLOAT_FMT = "%.9g"

# Columns of offset_yield.dat, in order; table_row() fills them.
COLUMNS = [
    "run",
    "first maximum stress, the highest stress below YIELD_SEARCH_STRAIN (MPa)",
    "strain at the first maximum, measured from O' (%)",
    "fit window lower bound = low * first maximum (low from FIT_WINDOWS), or the stress of the "
    "first fitted row when the window was extended below it (MPa)",
    "fit window upper bound = high * first maximum, or the stress of the last fitted row when "
    "the window was extended above it (MPa)",
    "rows in the fit window",
    "m: slope of the elastic line (MPa per % strain)",
    "b: intercept of the elastic line (MPa)",
    "R^2 of the elastic fit",
    "apparent modulus = m / 10 (GPa)",
    "e0 = -b / m: O' on the recorded strain axis (%)",
    "eps_y: strain at the intersection, measured from O' (%)",
    "sigma_y: 0.2 % offset yield strength, unrounded (MPa); nan when the curve does not meet "
    "the offset line before the first maximum",
    "sigma_y, smallest over the sensitivity windows (MPa)",
    "sigma_y, largest over the sensitivity windows (MPa)",
    "number of sensitivity windows that give a sigma_y",
    "sigma_y reported to STRESS_SIGFIGS significant figures (MPa)",
    "first maximum stress reported to STRESS_SIGFIGS significant figures (MPa)",
]

# =====================================================================
#                          METHOD PARAMETERS
# =====================================================================

OFFSET_STRAIN = calc_offset_yield.OFFSET_STRAIN       # % strain

# Step 2a: fit window as fractions (low, high) of the first maximum stress, by
# polymer: the text before the comma in process_polymer.RUNS[run]["material"].
FIT_WINDOWS = {"LDPE": (0.1, 0.5), "HDPE": (0.2, 0.8)}
# Fewest rows of a fit window. A shorter window takes in the rows below it at or
# above FIT_FLOOR, then the rows above it before the first maximum.
FIT_MIN_ROWS = 5
FIT_FLOOR = 0.0                                        # MPa
YIELD_SEARCH_STRAIN = 200.0                            # %, recorded strain axis

# Check: Steps 2-4 are repeated with both bounds of a run's fit window moved by
# each of these shifts.
SENSITIVITY_SHIFTS = [-0.1, 0.0, 0.1]

# Report: significant figures of sigma_y and of the first maximum (D638-14 11.2).
STRESS_SIGFIGS = 3

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def fit_window_fractions(run):
    """Step 2a: return (low, high) of FIT_WINDOWS for the polymer of one run."""
    return FIT_WINDOWS[process_polymer.RUNS[run]["material"].split(",")[0].strip()]


def fit_windows_text():
    """Return FIT_WINDOWS as text, e.g. "LDPE 0.1-0.5, HDPE 0.2-0.8"."""
    return ", ".join(f"{polymer} {low:g}-{high:g}" for polymer, (low, high) in FIT_WINDOWS.items())


def first_maximum(strain, stress):
    """Step 2a: return (row, stress) of the first maximum.

    The highest stress among the rows before the strain first reaches
    YIELD_SEARCH_STRAIN; all rows when it never does.
    """
    beyond = np.flatnonzero(strain >= YIELD_SEARCH_STRAIN)
    row = int(np.argmax(stress[:beyond[0] if len(beyond) else len(stress)]))
    return row, stress[row]


def select_fit_window(strain, stress, low_frac, high_frac):
    """Step 2a: return the slice of rows the elastic line is fitted to, or None.

    The window starts at the first row at or above low_frac times the first
    maximum and stops before the first row at or above high_frac times it.
    While it holds fewer than FIT_MIN_ROWS rows, it takes in the row below it
    when that row lies at or above FIT_FLOOR, and after that the row above it
    when that row lies before the first maximum. None when it ends with fewer
    than two rows.
    """
    fm_row, fm = first_maximum(strain, stress)
    start = int(np.argmax(stress >= low_frac * fm))
    stop = int(np.argmax(stress >= high_frac * fm))
    while stop - start < FIT_MIN_ROWS and start > 0 and stress[start - 1] >= FIT_FLOOR:
        start -= 1
    while stop - start < FIT_MIN_ROWS and stop < fm_row:
        stop += 1
    if stop - start < 2:
        return None
    return slice(start, stop)


def offset_yield(strain, stress, low_frac, high_frac):
    """Run Steps 2-4 with one fit window and return the results as a dict.

    Keys: fm_row, fm (first maximum), fractions (low_frac, high_frac), window
    (slice or None), lower and upper (bounds of the window in MPa), m, b, r2,
    e0 (O' on the recorded strain axis), eps_y (from O'), sigma_y. The fit
    values are nan when no window can be formed; eps_y and sigma_y are nan when
    the curve does not meet the offset line before the first maximum.
    """
    fm_row, fm = first_maximum(strain, stress)
    out = {"fm_row": fm_row, "fm": fm, "fractions": (low_frac, high_frac), "window": None,
           "lower": low_frac * fm, "upper": np.nan, "m": np.nan, "b": np.nan, "r2": np.nan,
           "e0": np.nan, "eps_y": np.nan, "sigma_y": np.nan}
    window = select_fit_window(strain, stress, low_frac, high_frac)           # Step 2a
    if window is None:
        return out
    m, b, r2, e0 = calc_offset_yield.fit_elastic_line(strain, stress, window)  # Step 2b
    strain_o = calc_offset_yield.strain_from_origin(strain, e0)               # Step 2c
    # Step 4 scans from the row after the last row, from the start of the window
    # up to the first maximum, that lies above the offset line (from the end of
    # the window when none does), so it brackets the last crossing.
    gap = stress - calc_offset_yield.offset_line(strain_o, m)
    above = window.start + np.flatnonzero(gap[window.start:fm_row + 1] > 0)
    start = int(above[-1]) + 1 if len(above) else window.stop
    eps_y, sigma_y = calc_offset_yield.find_intersection(strain_o, stress, m,  # Steps 3 and 4
                                                         start=start, stop=fm_row)
    out.update(window=window, lower=min(low_frac * fm, stress[window].min()),
               upper=max(high_frac * fm, stress[window].max()),
               m=m, b=b, r2=r2, e0=e0, eps_y=eps_y, sigma_y=sigma_y)
    return out


def elastic_fit(run):
    """Return (curve, result): process_polymer.read_dat(run) and offset_yield() with the run's window.

    The window is fit_window_fractions(run). result also holds E = m * 100, the
    elastic modulus in MPa (the slope with strain as a fraction). Stops when the
    window cannot be formed, since O' and m are needed.
    """
    curve = process_polymer.read_dat(run)
    low, high = fit_window_fractions(run)
    result = offset_yield(curve["strain"], curve["stress"], low, high)
    if result["window"] is None:
        raise ValueError(f"{run} 的拟合窗 {low:g}-{high:g} 在第一个极大值之前凑不够 "
                         f"{FIT_MIN_ROWS} 个点")
    result["E"] = result["m"] * 100
    return curve, result


def sensitivity_windows(fractions):
    """Check: return the (low, high) windows of fractions moved by each of SENSITIVITY_SHIFTS."""
    low, high = fractions
    return [(low + shift, high + shift) for shift in SENSITIVITY_SHIFTS]


def window_sensitivity(strain, stress, fractions):
    """Check: return sigma_y for each window of sensitivity_windows(fractions) (nan where none)."""
    return [offset_yield(strain, stress, low, high)["sigma_y"]
            for low, high in sensitivity_windows(fractions)]


def table_row(run, result, spread):
    """Return one row of offset_yield.dat as strings, in the order of COLUMNS."""
    window = result["window"]
    valid = [value for value in spread if np.isfinite(value)]
    numbers = [
        result["fm"],
        result["eps_fm"],
        result["lower"],
        result["upper"],
        window.stop - window.start,
        result["m"],
        result["b"],
        result["r2"],
        result["m"] / 10,
        result["e0"],
        result["eps_y"],
        result["sigma_y"],
        min(valid) if valid else np.nan,
        max(valid) if valid else np.nan,
        len(valid),
    ]
    return ([run] + [FLOAT_FMT % value for value in numbers]
            + [calc_offset_yield.round_sig(result["sigma_y"], STRESS_SIGFIGS),
               calc_offset_yield.round_sig(result["fm"], STRESS_SIGFIGS)])


def build_header(materials):
    """Build the "#" header lines of offset_yield.dat: runs, method, parameters, columns."""
    shifts = ", ".join(f"{shift:+g}" for shift in SENSITIVITY_SHIFTS)
    lines = [
        "0.2 % offset yield strength of the polymer tensile runs, MSE 2010 exp_4 "
        "(calc_offset_yield_polymer.py)",
        "For comparison only: the reported yield strength is the ASTM D638 yield point, "
        "processed_data/polymer/yield_point.dat.",
        "Input: processed_data/polymer/<run>.dat (process_polymer.py), engineering strain (%) and stress (MPa)",
        "Runs: " + "; ".join(f"{run} {materials[run]}" for run in RUNS),
        "Method: as calc_offset_yield.py, with the fit window from low to high times the first maximum",
        "  stress (highest stress below YIELD_SEARCH_STRAIN), (low, high) by polymer from FIT_WINDOWS.",
        "  A window of fewer than FIT_MIN_ROWS rows takes in the rows below it at or above FIT_FLOOR, then",
        "  the rows above it before the first maximum. The intersection is the last crossing of the",
        "  curve down through the offset line before the first maximum.",
        f"Parameters: OFFSET_STRAIN = {OFFSET_STRAIN:g} %, FIT_WINDOWS = {fit_windows_text()}, "
        f"FIT_MIN_ROWS = {FIT_MIN_ROWS}, FIT_FLOOR = {FIT_FLOOR:g} MPa,",
        f"  YIELD_SEARCH_STRAIN = {YIELD_SEARCH_STRAIN:g} %, STRESS_SIGFIGS = {STRESS_SIGFIGS}, "
        f"SENSITIVITY_SHIFTS = {shifts}",
        "Strain is crosshead travel / L0. The smallest and largest sigma_y over the sensitivity windows",
        "(both bounds of the run's window moved by each of SENSITIVITY_SHIFTS) show the effect of the",
        "fit window; they are not an uncertainty.",
        "",
    ]
    lines += [f"col {index}: {label}" for index, label in enumerate(COLUMNS)]
    return lines


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    calc_offset_yield.check_strain_unit()
    rows, materials = [], {}
    print(f"0.2 % offset yield strength (elastic fit window as fractions of the first maximum: "
          f"{fit_windows_text()})")
    for run in RUNS:
        curve, result = elastic_fit(run)
        strain, stress = curve["strain"], curve["stress"]
        materials[run] = curve["material"]
        result["eps_fm"] = strain[result["fm_row"]] - result["e0"]
        spread = window_sensitivity(strain, stress, result["fractions"])
        windows = " / ".join(f"{low:.0%}-{high:.0%}" for low, high in sensitivity_windows(result["fractions"]))
        window = result["window"]
        sigma_text = (f"{result['sigma_y']:.2f} MPa at {result['eps_y']:.2f} % from O'"
                      if np.isfinite(result["sigma_y"])
                      else "none (the curve stays above the offset line up to the first maximum)")
        print(f"  {run} ({curve['material']}): sigma_y = {sigma_text}; "
              f"first maximum {result['fm']:.2f} MPa at {result['eps_fm']:.1f} %")
        low, high = result["fractions"]
        n_rows = window.stop - window.start
        print(f"       elastic line ({low:.0%}-{high:.0%}): m {result['m']:.3f} MPa/%, R^2 {result['r2']:.4f}, "
              f"{n_rows} rows ({stress[window].min():.2f}-{stress[window].max():.2f} MPa); "
              f"O' at {result['e0']:.2f} % recorded strain")
        if n_rows < FIT_MIN_ROWS:
            print(f"       注意：{run} 在 {FIT_FLOOR:g} MPa 与第一个极大值之间只有 {n_rows} 行，凑不够 "
                  f"FIT_MIN_ROWS = {FIT_MIN_ROWS} 行")
        print(f"       windows {windows}: " + " / ".join(f"{value:.2f}" for value in spread) + " MPa")
        rows.append(table_row(run, result, spread))
    calc_offset_yield.write_table(OUTPUT_FILE, rows, build_header(materials))
    print(f"Wrote {OUTPUT_FILE.relative_to(process_polymer.BASE_DIR)}")


if __name__ == "__main__":
    main()
