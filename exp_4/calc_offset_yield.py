"""0.2 % offset yield strength of the metal tensile runs (exp_4).

Reads the engineering stress-strain curves that process_metal.py writes to
processed_data/metal/, applies the 0.2 % offset method to every run in RUNS,
prints the results and writes processed_data/metal/offset_yield.dat.

How the 0.2 % offset method gives the yield strength
====================================================
While a metal deforms elastically, its stress-strain points fall on a straight
line whose slope is the modulus. Once it starts to yield, the curve bends away
from that line. For any point on the bent part, the horizontal distance from
the elastic line to the curve is the plastic (permanent) strain the specimen
keeps when unloaded from that point, because unloading runs back down a line
parallel to the elastic one. The 0.2 % offset yield strength (R_p0.2, written
sigma_y here) is the stress at which this plastic strain equals 0.2 % (0.002).
It is found in four steps:

  Step 1  Take the engineering stress-strain curve.
  Step 2  Fit a straight line, sigma = m * e + b, to the linear elastic part of
          the curve. m is its slope. The line meets zero stress at
          e0 = -b / m; this point is O' of ASTM E8/E8M-21 Appendix X5.9
          (Fig. X5.1d). Strain is then measured from O', eps = e - e0, so O'
          is the strain zero and the elastic line reads sigma = m * eps. This
          is the toe compensation: the curved start of the curve, where the
          grips seat, stays out of the fit and does not shift the offset.
  Step 3  Move that line OFFSET_STRAIN = 0.2 % to the right along the strain
          axis: sigma = m * (eps - 0.2). This offset line has the same slope
          and meets zero stress at eps = 0.2, 0.2 % to the right of O'.
  Step 4  Follow the curve from the elastic part toward larger strain. Its
          points lie above (left of) the offset line until the curve has bent
          0.2 % of strain away from the elastic line; there the curve meets
          the offset line. The stress at this intersection is sigma_y, and its
          strain eps_y is measured from O'.

          stress
            ^                       C
            |            _..-------X-----------  stress-strain curve
            |         .-'         /
            |       ,'           /
            |      /            /
            |     /            /
            |    A            B
            |   /            /
            |  /            /
            +-/------------/-----------------> strain from O', eps (%)
             O' = 0       0.2

          A  elastic line of Step 2: slope m, meets zero stress at O' (eps = 0)
          B  offset line of Step 3: slope m, meets zero stress at eps = 0.2
          C  intersection of Step 4: its stress is sigma_y
          (The toe at the very start of the curve is not drawn.)

Units: strain is in percent, so the offset is 0.2 and m is in MPa per % strain;
m / 10 is the same slope in GPa. e is the strain as recorded in the .dat files
(zeroed at their first row) and eps = e - e0 the strain measured from O'.
Strain here is crosshead travel divided by L0 (see CLAUDE.md), so m is an
apparent modulus of about 50 GPa rather than the steel's E of about 200 GPa.
The offset line uses the same m, so the 0.2 % is laid off on the same
crosshead-strain axis as the curve.

Where each step lives in this script
====================================
  Step 1   read_curve()            loads strain and stress of one run
  Step 2   select_fit_window()     picks the rows of the linear elastic part
           fit_elastic_line()      least-squares m and b, plus R^2 and O' (e0)
           strain_from_origin()    re-measures strain from O'
  Step 3   offset_line()           stress on the offset line at strains from O'
  Step 4   find_intersection()     finds where the curve meets the offset line
                                   and interpolates sigma_y between two rows
  Steps 2-4 offset_yield()         runs Steps 2-4 for one fit window
  Check    window_sensitivity()    repeats Steps 2-4 for SENSITIVITY_WINDOWS
  Report   round_sig(), notation_note(), table_row(), build_header(), write_table(), main()
"""

import numpy as np

import process_metal

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================
# Input and output paths come from process_metal.py, which anchors them on
# this folder, so the script runs from anywhere.

DATA_DIR = process_metal.OUTPUT_DIR
INPUT_NAME_FMT = process_metal.OUTPUT_NAME_FMT     # "sample_{run}.dat"
COL_STRAIN = process_metal.COL_STRAIN              # engineering strain (%)
COL_STRESS = process_metal.COL_STRESS              # engineering stress (MPa)
FILE_ENCODING = process_metal.OUTPUT_ENCODING      # ASCII, read and write
OUTPUT_FILE = DATA_DIR / "offset_yield.dat"

# Runs to analyse. The <n>-1 runs stop at about 286 MPa, below yield, and never
# meet the offset line.
RUNS = ["1-2", "2-2", "3-2"]

# Number format of offset_yield.dat.
FLOAT_FMT = "%.9g"
COLUMN_SEP = "  "

# Columns of offset_yield.dat, in order; table_row() fills them.
COLUMNS = [
    "sample",
    "run",
    "peak stress (MPa)",
    "fit window lower bound = FIT_LOW * peak (MPa)",
    "fit window upper bound = FIT_HIGH * peak (MPa)",
    "rows in the fit window",
    "m: slope of the elastic line (MPa per % strain)",
    "b: intercept of the elastic line (MPa)",
    "R^2 of the elastic fit",
    "apparent modulus = m / 10 (GPa)",
    "e0 = -b / m: O', where the elastic line meets zero stress, on the recorded strain axis (%)",
    "eps_y: strain at the intersection, measured from O' (%)",
    "sigma_y: 0.2 % offset yield strength, unrounded (MPa)",
    "sigma_y, smallest over SENSITIVITY_WINDOWS (MPa)",
    "sigma_y, largest over SENSITIVITY_WINDOWS (MPa)",
    "sigma_y reported to STRESS_SIGFIGS significant figures (MPa)",
]

# =====================================================================
#                          METHOD PARAMETERS
# =====================================================================

# Step 3: the offset along the strain axis, in percent strain (0.2 % = 0.002).
OFFSET_STRAIN = 0.2

# Step 2: the elastic fit window, as fractions of the run's peak stress. The
# fit takes the rising-branch rows from the first one at FIT_LOW * peak up to
# the last one below FIT_HIGH * peak.
FIT_LOW = 0.2
FIT_HIGH = 0.5

# Check: fit windows (low, high), in the same fractions, for which Steps 2-4
# are repeated to show how far sigma_y moves with the window.
SENSITIVITY_WINDOWS = [(0.1, 0.4), (0.2, 0.5), (0.3, 0.6)]

# Report: significant figures of the reported sigma_y; exp_4 reports every value
# to 3 significant figures, without uncertainty.
STRESS_SIGFIGS = 3

# Report: notation of a rounded value whose last significant figure lies left of
# the units place (1732 to 3 figures), used by round_sig() and so by every exp_4
# table, summary and figure: "full" writes it in full (1730), "scientific" as
# 1.73e+03 (1.73×10³ on the figures).
LARGE_VALUE_NOTATION = "full"

# =====================================================================
#                              FUNCTIONS
# =====================================================================

# ---------------------------------------------------------------------
# Step 1: the engineering stress-strain curve
# ---------------------------------------------------------------------

def check_strain_unit():
    """Stop unless the strain column is in percent, the unit OFFSET_STRAIN is written in."""
    label = process_metal.OUTPUT_LABELS[COL_STRAIN]
    if not label.endswith("(%)"):
        raise ValueError(f"应变列是“{label}”，不是百分数；"
                         f"OFFSET_STRAIN = {OFFSET_STRAIN} 按 % 写，需要一起改")


def read_curve(run):
    """Step 1: return (strain in %, stress in MPa, material) for one run.

    Loads the strain and stress columns of processed_data/metal/sample_<run>.dat.
    process_metal.py computed them from the load and the crosshead travel, both
    zeroed at the first row. The material is the text after "# Material:" in
    the file's header, up to "(from".
    """
    path = DATA_DIR / INPUT_NAME_FMT.format(run=run)
    strain, stress = np.loadtxt(path, comments="#", usecols=(COL_STRAIN, COL_STRESS),
                                unpack=True)
    material = "?"
    with open(path, encoding=FILE_ENCODING) as fh:
        for line in fh:
            if line.startswith("# Material:"):
                material = line.split(":", 1)[1].split("(from")[0].strip()
                break
    return strain, stress, material


# ---------------------------------------------------------------------
# Step 2: the elastic line
# ---------------------------------------------------------------------

def select_fit_window(stress, low_frac, high_frac):
    """Step 2a: return the slice of rows that the elastic line is fitted to.

    The bounds are low_frac and high_frac times the run's peak stress. The
    window starts at the first row whose stress reaches the lower bound and
    stops before the first row that reaches the upper bound. Every fitted row
    therefore lies on the rising branch, before the peak, and above the toe
    when low_frac * peak is above it.
    """
    peak = stress.max()
    start = int(np.argmax(stress >= low_frac * peak))    # first row at or above the lower bound
    stop = int(np.argmax(stress >= high_frac * peak))    # first row at or above the upper bound
    if stop - start < 3:
        raise ValueError(f"拟合窗 {low_frac:g}-{high_frac:g} 只含 {stop - start} 个点，至少要 3 个")
    return slice(start, stop)


def fit_elastic_line(strain, stress, window):
    """Step 2b: fit sigma = m * e + b to the window; return (m, b, R^2, e0).

    Ordinary least squares, with x = strain and y = stress of the window rows:
        S_xx = sum((x - mean x)^2)
        S_xy = sum((x - mean x) * (y - mean y))
        S_yy = sum((y - mean y)^2)
        m    = S_xy / S_xx               slope (MPa per % strain)
        b    = mean y - m * mean x       intercept (MPa)
        SSR  = sum((y - (m * x + b))^2)  squared residuals left by the line
        R^2  = 1 - SSR / S_yy            1 for points exactly on a line
        e0   = -b / m                    strain where the line meets zero stress
    e0 is O', the toe-compensated strain origin (ASTM E8/E8M-21 X5.9), on the
    recorded strain axis.
    """
    x, y = strain[window], stress[window]
    dx, dy = x - x.mean(), y - y.mean()
    m = np.sum(dx * dy) / np.sum(dx ** 2)
    b = y.mean() - m * x.mean()
    ssr = np.sum((y - (m * x + b)) ** 2)
    r2 = 1 - ssr / np.sum(dy ** 2)
    e0 = -b / m
    return m, b, r2, e0


def strain_from_origin(strain, e0):
    """Step 2c: return the strain measured from O', eps = e - e0.

    O' (e0 from fit_elastic_line) becomes the strain zero. On this axis the
    elastic line is sigma = m * eps and passes through the origin.
    """
    return strain - e0


# ---------------------------------------------------------------------
# Step 3: the offset line
# ---------------------------------------------------------------------

def offset_line(strain_o, m):
    """Step 3: return the stress on the offset line at the given strains from O'.

    The offset line is the elastic line of Step 2, sigma = m * eps, moved
    OFFSET_STRAIN to the right along the strain axis:
    sigma = m * (eps - OFFSET_STRAIN). It keeps the slope m and meets zero
    stress at eps = OFFSET_STRAIN, that far to the right of O'.
    """
    return m * (strain_o - OFFSET_STRAIN)


# ---------------------------------------------------------------------
# Step 4: the intersection of the curve and the offset line
# ---------------------------------------------------------------------

def find_intersection(strain_o, stress, m, start, stop):
    """Step 4: return (eps_y, sigma_y), the point where the curve meets the offset line.

    strain_o is the strain measured from O'. gap = curve stress - offset-line
    stress at the same strain. On the elastic part the curve runs parallel to
    the offset line, above it, so
    gap = m * OFFSET_STRAIN > 0. As the curve bends away during yielding, gap
    shrinks; it is 0 where the curve meets the offset line and negative beyond.

    Rows start..stop (the end of the fit window to the peak stress) are scanned
    in order. The first row j with gap <= 0 and the row j - 1 before it bracket
    the intersection. The curve is taken as a straight segment between them,
    and the point on it where gap = 0 is
        t       = gap[j-1] / (gap[j-1] - gap[j])     fraction of the way from j-1 to j
        eps_y   = eps[j-1] + t * (eps[j] - eps[j-1])
        sigma_y = sigma[j-1] + t * (sigma[j] - sigma[j-1])
    sigma_y is the 0.2 % offset yield strength and eps_y its strain, measured
    from O'. Returns (nan, nan) when gap stays positive up to the peak, i.e. the
    curve never reaches the offset line.
    """
    gap = stress - offset_line(strain_o, m)
    rows = np.arange(start, stop + 1)
    reached = rows[gap[rows] <= 0]
    if len(reached) == 0:
        return np.nan, np.nan
    j = reached[0]
    t = gap[j - 1] / (gap[j - 1] - gap[j])
    eps_y = strain_o[j - 1] + t * (strain_o[j] - strain_o[j - 1])
    sigma_y = stress[j - 1] + t * (stress[j] - stress[j - 1])
    return eps_y, sigma_y


# ---------------------------------------------------------------------
# Steps 2-4 for one window, and the window check
# ---------------------------------------------------------------------

def offset_yield(strain, stress, low_frac, high_frac):
    """Run Steps 2-4 with one fit window and return the results as a dict.

    Keys: peak, window (the row slice), m, b, r2, e0 (O' on the recorded strain
    axis), eps_y (from O'), sigma_y. Warns when the curve never meets the offset
    line, or when the window's upper bound is not below the resulting sigma_y,
    i.e. the fit reached into yielding.
    """
    peak_row = int(np.argmax(stress))
    window = select_fit_window(stress, low_frac, high_frac)              # Step 2a
    m, b, r2, e0 = fit_elastic_line(strain, stress, window)              # Step 2b
    strain_o = strain_from_origin(strain, e0)                            # Step 2c
    eps_y, sigma_y = find_intersection(strain_o, stress, m,              # Steps 3 and 4
                                       start=window.stop, stop=peak_row)
    tag = f"拟合窗 {low_frac:g}-{high_frac:g}"
    if np.isnan(sigma_y):
        print(f"    警告：{tag} 下曲线到峰值为止都没碰到偏移线，得不到 0.2 % 屈服强度")
    elif not high_frac * stress[peak_row] < sigma_y:
        print(f"    警告：{tag} 的上限 {high_frac * stress[peak_row]:.1f} MPa "
              f"不低于所得屈服强度 {sigma_y:.1f} MPa，拟合段已进入屈服")
    return {"peak": stress[peak_row], "window": window, "m": m, "b": b,
            "r2": r2, "e0": e0, "eps_y": eps_y, "sigma_y": sigma_y}


def window_sensitivity(strain, stress):
    """Check: return sigma_y for each fit window in SENSITIVITY_WINDOWS.

    Repeats Steps 2-4 with every (low, high) pair. The spread of the returned
    values is how far sigma_y moves with the choice of the elastic fit window.
    """
    return [offset_yield(strain, stress, low, high)["sigma_y"]
            for low, high in SENSITIVITY_WINDOWS]


# ---------------------------------------------------------------------
# Report: rounding, table rows, header, file
# ---------------------------------------------------------------------

def round_sig(value, sigfigs):
    """Return value rounded to sigfigs significant figures, as a string.

    The number of decimals is sigfigs - 1 - floor(log10 |value|). It is
    recomputed from the rounded value, so a rounding that adds a digit
    (999.96 -> 1000) still gives sigfigs digits. Trailing zeros are kept
    (404.0). When the count of decimals is negative, i.e. the last significant
    digit lies left of the units place, LARGE_VALUE_NOTATION picks the form:
    "full" writes the rounded value as an integer (1732 to 3 figures: 1730),
    "scientific" writes sigfigs digits in scientific notation (1.73e+03).
    """
    if not np.isfinite(value) or value == 0:
        return f"{value:g}"
    decimals = sigfigs - 1 - int(np.floor(np.log10(abs(value))))
    rounded = round(value, decimals)
    decimals = sigfigs - 1 - int(np.floor(np.log10(abs(rounded))))
    rounded = round(value, decimals)
    if decimals < 0:
        if LARGE_VALUE_NOTATION == "full":
            return f"{rounded:.0f}"
        if LARGE_VALUE_NOTATION == "scientific":
            return f"{rounded:.{sigfigs - 1}e}"
        raise ValueError(f'LARGE_VALUE_NOTATION 只能是 "full" 或 "scientific"，现为 {LARGE_VALUE_NOTATION!r}')
    return f"{rounded:.{decimals}f}"


def notation_note(sigfigs):
    """Return the clause of a file header that says how round_sig() writes values from 10**sigfigs up."""
    if LARGE_VALUE_NOTATION == "scientific":
        return f"in scientific notation from {10 ** sigfigs} up"
    return f"written in full: from {10 ** sigfigs} up, the zeros after the first {sigfigs} figures only hold places"


_SUPERSCRIPT_DIGITS = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def round_sig_display(value, sigfigs):
    """Return round_sig() for a figure: scientific notation ("scientific") is written as 1.73×10³."""
    text = round_sig(value, sigfigs)
    if "e" not in text:
        return text
    mantissa, exponent = text.split("e")
    return f"{mantissa}×10{str(int(exponent)).translate(_SUPERSCRIPT_DIGITS)}"


def table_row(run, result, spread, report):
    """Return one row of offset_yield.dat as strings, in the order of COLUMNS."""
    sample, run_number = run.split("-")
    window = result["window"]
    numbers = [
        result["peak"],
        FIT_LOW * result["peak"],
        FIT_HIGH * result["peak"],
        window.stop - window.start,
        result["m"],
        result["b"],
        result["r2"],
        result["m"] / 10,
        result["e0"],
        result["eps_y"],
        result["sigma_y"],
        np.nanmin(spread),
        np.nanmax(spread),
    ]
    return [sample, run_number] + [FLOAT_FMT % value for value in numbers] + [report]


def build_header(materials):
    """Build the "#" header lines of offset_yield.dat: runs, method, parameters, columns."""
    windows = ", ".join(f"{low:g}-{high:g}" for low, high in SENSITIVITY_WINDOWS)
    lines = [
        "0.2 % offset yield strength of the metal tensile runs, MSE 2010 exp_4 (calc_offset_yield.py)",
        "Input: processed_data/metal/sample_<run>.dat, engineering strain (%) and stress (MPa)",
        "Runs: " + "; ".join(f"{run} {materials[run]}" for run in RUNS),
        "Method: elastic line sigma = m*e + b, least squares over the rising-branch rows from",
        "  FIT_LOW*peak to FIT_HIGH*peak; strain re-measured from O' (e0 = -b/m, ASTM E8/E8M-21",
        "  X5.9) as eps = e - e0; offset line sigma = m*(eps - OFFSET_STRAIN);",
        "  sigma_y = stress where the curve first meets the offset line, interpolated between rows.",
        f"Parameters: OFFSET_STRAIN = {OFFSET_STRAIN:g} %, FIT_LOW = {FIT_LOW:g}, "
        f"FIT_HIGH = {FIT_HIGH:g}, STRESS_SIGFIGS = {STRESS_SIGFIGS}",
        f"  SENSITIVITY_WINDOWS = {windows} (fractions of the peak stress)",
        "Strain is crosshead travel / L0, so m is an apparent modulus, not the steel's E.",
        "The smallest and largest sigma_y over SENSITIVITY_WINDOWS show the effect of the",
        "fit window; they are not an uncertainty.",
        "",
    ]
    lines += [f"col {index}: {label}" for index, label in enumerate(COLUMNS)]
    return lines


def write_table(path, rows, header_lines):
    """Write offset_yield.dat: "#" header lines, then one row per run.

    Opening with an ASCII encoding makes Python raise on any non-ASCII
    character instead of writing a file np.loadtxt cannot read back.
    """
    with open(path, "w", encoding=FILE_ENCODING, newline="\n") as fh:
        for line in header_lines:
            fh.write(f"# {line}\n".replace(" \n", "\n"))
        for row in rows:
            fh.write(COLUMN_SEP.join(row) + "\n")


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    check_strain_unit()
    rows, materials = [], {}
    windows = " / ".join(f"{low:.0%}-{high:.0%}" for low, high in SENSITIVITY_WINDOWS)
    print(f"0.2 % offset yield strength (elastic fit {FIT_LOW:.0%}-{FIT_HIGH:.0%} of the peak stress)")
    for run in RUNS:
        strain, stress, materials[run] = read_curve(run)                  # Step 1
        result = offset_yield(strain, stress, FIT_LOW, FIT_HIGH)          # Steps 2-4
        spread = window_sensitivity(strain, stress)                       # Check
        report = round_sig(result["sigma_y"], STRESS_SIGFIGS)            # Report
        window = result["window"]
        print(f"  {run}  {materials[run]}: sigma_y = {report} MPa at {result['eps_y']:.3f} % "
              f"strain from O'")
        print(f"       elastic line: {result['m'] / 10:.2f} GPa apparent, R^2 {result['r2']:.5f}, "
              f"{window.stop - window.start} rows; O' at {result['e0']:.3f} % recorded strain")
        print(f"       windows {windows}: "
              + " / ".join(f"{value:.1f}" for value in spread) + " MPa")
        rows.append(table_row(run, result, spread, report))
    write_table(OUTPUT_FILE, rows, build_header(materials))
    print(f"Wrote {OUTPUT_FILE.relative_to(process_metal.BASE_DIR)}")


if __name__ == "__main__":
    main()
