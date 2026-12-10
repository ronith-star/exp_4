"""exp_4 figures: engineering stress versus engineering strain, one per metal tensile run.

Adapted from the repository-root plot_line_scatter.py scaffold. Reads the .dat
files that process_metal.py writes to processed_data/metal/ and writes
figures/metal/ next to this file. The strain axis of every figure is measured
from the corrected zero point O' of its run, with the data recorded before O'
at negative strain. Every figure also shows the elastic fit window, O' and the
elastic line extrapolated down to it (calc_modulus.py for the <n>-1 runs,
calc_offset_yield.py for the <n>-2 runs); the <n>-1 figures show the linear fit
and its results, the <n>-2 figures the 0.2 % offset line, the yield strength,
the UTS and the fracture point with its strain (calc_elongation.py). All are computed by importing those
scripts, so they match processed_data/metal/modulus.dat, offset_yield.dat and
elongation.dat.
"""

import re
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import matplotlib._mathtext as _mathtext
from matplotlib.colors import to_rgba
from matplotlib.patches import Rectangle
from matplotlib.ticker import AutoMinorLocator, FuncFormatter
from matplotlib.transforms import ScaledTranslation

import calc_elongation
import calc_modulus
import calc_offset_yield

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================
# Paths are anchored on this file, not the working directory, so the script
# runs from anywhere.
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "processed_data" / "metal"
FIGURE_DIR = BASE_DIR / "figures" / "metal"

# An axis label is built as "variable name (unit)" from two separate fields:
#   *_VAR : wrap symbols in $...$ for italics (r"$q$"); write function names
#           and words as plain text for upright type ("Time").
#   *_UNIT: plain text; mark exponents with ^ ("nm^-1"), which axis_label()
#           turns into upright bold superscripts.

X_VAR = "Engineering Strain"                   # x axis variable name
X_UNIT = "%"                                   # x axis unit
Y_VAR = "Engineering Stress"                   # y axis variable name
Y_UNIT = "MPa"                                 # y axis unit
TITLE = "Metal Tensile Tests"                  # figure title; a figure of one curve takes that curve's "title" instead
FONT = "Arial"                                 # font for the whole figure ("Arial", "Times New Roman")
OUTPUT_FILE = str(FIGURE_DIR / "stress_strain.svg")  # output file name
OUTPUT_FORMATS = ("svg",)                      # formats written per figure; add "pdf" for \includegraphics, never "eps"
X_MIN = None                                   # global x lower limit; None starts at the data. A curve's own "x_min" overrides it.
X_MAX = None                                   # global x upper limit; None ends at the data. A curve's own "x_max" overrides it.

# Map every mathtext weight onto FONT so that $...$ renders in the same
# typeface as the plain text, and map it (italic) onto bold italic so that
# symbols match the bold labels; mathtext does not inherit fontweight.
# bf carries the unit superscripts written by axis_label().
plt.rcParams["font.family"] = FONT
plt.rcParams["pdf.fonttype"] = 42   # embed TrueType instead of the default Type 3
plt.rcParams["mathtext.fontset"] = "custom"
plt.rcParams["mathtext.rm"] = FONT
plt.rcParams["mathtext.it"] = f"{FONT}:italic:bold"
plt.rcParams["mathtext.bf"] = f"{FONT}:bold"
plt.rcParams["mathtext.bfit"] = f"{FONT}:italic:bold"


# Measure x-height from the glyph instead of the PCLT table, so superscript
# height stops scaling with the save dpi for fonts that carry PCLT (Arial,
# Times New Roman). Uses the private _mathtext module, verified on matplotlib
# 3.10; delete this block if a future version breaks it.
def _measured_xheight(self, fontname, fontsize, dpi):
    font = self._get_font(fontname)
    font.set_size(fontsize, dpi)
    return self.get_metrics(fontname, plt.rcParams["mathtext.default"],
                            "x", fontsize, dpi).iceberg


_mathtext.TruetypeFonts.get_xheight = _measured_xheight

# =====================================================================
#                             FINE TUNING
# =====================================================================
# Visibility switches. Setting one to False hides that element while keeping
# its content in the variables above.

SHOW_TITLE  = False                            # draw the title; the layout keeps room for it either way
SHOW_XLABEL = True                            # draw the x axis name
SHOW_YLABEL = True                            # draw the y axis name
SHOW_LEGEND = True                            # draw the legend

# Legend position: "upper" or "lower" plus "left", "center" or "right"
# ("lower right"). It is inset from that edge by 1.5 * the major tick length.
# A figure of one curve takes that curve's "legend_loc" instead.
LEGEND_LOC = "lower right"

# Draw one figure per curve instead of all curves on one axes. Each output file
# gets the curve's "name" (or else its label, slugified) appended to
# OUTPUT_FILE's base name.
ONE_FIGURE_PER_CURVE = True

# Elastic fit window: a rectangle around the rows the run's elastic line is
# fitted to, in x from the smallest to the largest strain of those rows, in y
# from the window's lower to upper fraction of the peak stress. A run in
# calc_modulus.RUNS (<n>-1) takes calc_modulus's FIT_LOW and FIT_HIGH, the fit of
# the reported elastic modulus; any other run (<n>-2) takes calc_offset_yield's,
# the fit of the 0.2 % offset line (fit_window_fractions()). Drawn on a
# single-curve figure whose curve has a "run".
SHOW_FIT_WINDOW = True
FIT_WINDOW_COLOR = "#bfbfbf"                   # fill colour
FIT_WINDOW_ALPHA = 0.35                        # fill opacity (0 clear to 1 opaque); the outline stays opaque
FIT_WINDOW_EDGE_COLOR = "#595959"              # outline colour
FIT_WINDOW_EDGE_WIDTH = 2.0                    # outline width
FIT_WINDOW_LABEL = "Fit window"                # legend entry of the rectangle; None leaves it out

# Linear fit of the elastic modulus, drawn as in exp_1 on the figure of a run in
# calc_modulus.RUNS: the fitted line sigma = m * e + b of calc_modulus.modulus()
# over the fit window, and above the axes, in place of the title, a text block
# with the modulus E and R^2 from calc_modulus's report strings
# (calc_modulus.REPORT_SIGFIGS significant figures, without uncertainty). E is
# the slope with strain as a fraction, in GPa. The text block stays out of the
# layout, so the axes keep their standard size, and is added to the saved image.
SHOW_FIT_LINE = True
FIT_LINE_COLOR = "black"                       # fitted line colour
FIT_LINE_STYLE = "--"                          # fitted line style
FIT_LINE_WIDTH = 3.0                           # fitted line width, half the 6.0 of a main curve
FIT_LEGEND_LABEL = "Linear fit"                # legend entry of the fitted line; None leaves it out
SHOW_FIT_TEXT = True
FIT_FONTSIZE = 28                              # text block size, same as the tick labels
FIT_TEXT_PAD = 18                              # gap between the axes top and the block (pt), the title's pad
FIT_SYMBOL = "E"                               # symbol of the slope, in mathtext italics
FIT_SLOPE_UNIT = "GPa"                         # unit written after the slope

# 0.2 % offset line from calc_offset_yield.offset_yield() with that script's
# FIT_LOW, FIT_HIGH and OFFSET_STRAIN, so it matches
# processed_data/metal/offset_yield.dat. Drawn on a single-curve figure whose
# curve's "run" is in calc_offset_yield.RUNS.
SHOW_OFFSET_LINE = True
OFFSET_LINE_COLOR = "black"                    # offset line colour
OFFSET_LINE_STYLE = "--"                       # offset line style
OFFSET_LINE_WIDTH = 3.0                        # offset line width, half the 6.0 of a main curve
OFFSET_LINE_LABEL = f"{calc_offset_yield.OFFSET_STRAIN:g}% offset"  # legend entry of the offset line; None leaves it out
OFFSET_LINE_OVERSHOOT = 0.1                    # the line runs from zero stress up to (1 + this) * sigma_y

# Significant figures of every value written on the figures, without uncertainty.
VALUE_SIGFIGS = 3

# Yield strength sigma_s and tensile strength UTS of a run in
# calc_offset_yield.RUNS, drawn as in plot_polymer.py: an open diamond where the
# 0.2 % offset line meets the curve (the sigma_y of calc_offset_yield.offset_yield())
# and an open square at the maximum stress, each with the symbol and the value
# (VALUE_SIGFIGS significant figures) as its legend entry.
SHOW_STRENGTHS = True
YIELD_MARKER = "D"                             # sigma_s marker shape
UTS_MARKER = "s"                               # UTS marker shape
STRENGTH_MARKER_SIZE = 16                      # marker size
STRENGTH_MARKER_EDGE_WIDTH = 3.0               # marker outline width; the face is left empty
STRENGTH_COLOR = "black"                       # marker colour
STRENGTH_YIELD_LABEL = r"$\sigma_s$ = {value} MPa"  # legend entry of sigma_s
STRENGTH_UTS_LABEL = "UTS = {value} MPa"             # legend entry of UTS

# Fracture point of calc_elongation.curve_elongation(), the last row before the
# load drop, drawn on a single-curve figure whose curve's "run" is in
# calc_offset_yield.RUNS: a cross on the curve, with the strain at fracture
# measured from O' (e_f - e0) as its legend entry, to VALUE_SIGFIGS significant
# figures.
SHOW_FRACTURE = True
FRACTURE_MARKER = "x"                          # marker shape
FRACTURE_MARKER_SIZE = 16                      # marker size
FRACTURE_MARKER_EDGE_WIDTH = 3.0               # marker line width
FRACTURE_COLOR = "black"                       # marker colour
FRACTURE_LABEL = r"$\varepsilon_f$ = {value} %"  # legend entry; {value} is the strain at fracture

# Corrected zero point O': where the elastic line fitted over the run's fit
# window meets zero stress, ASTM E8/E8M-21 Appendix X5.9 (Fig. X5.1d); the O' of
# modulus.dat for a <n>-1 run and the e0 of offset_yield.dat for a <n>-2 run.
# With SHIFT_TO_CORRECTED_ZERO the strain axis of a single-curve figure whose
# curve has a "run" is measured from O' (e - e0): O' sits at zero strain, the
# data recorded before it at negative strain, and every overlay moves with them.
SHIFT_TO_CORRECTED_ZERO = True

# O' carries an open marker, and the elastic line is extrapolated from O' up to
# the first row of the fit window as a dashed line in the curve's colour. Marker
# and extrapolation are one artist, so the legend shows them as one entry.
SHOW_ORIGIN_MARK = True
SHOW_EXTRAPOLATION = True
ORIGIN_MARKER = "o"                            # marker shape
ORIGIN_MARKER_SIZE = 16                        # marker size
ORIGIN_MARKER_EDGE_WIDTH = 3.0                 # marker outline width; the face is left empty
ORIGIN_COLOR = "black"                         # marker colour
EXTRAPOLATION_STYLE = "--"                     # extrapolation line style; its colour is the curve's
EXTRAPOLATION_WIDTH = 3.0                      # extrapolation line width, half the 6.0 of a main curve
ORIGIN_LABEL = "Corrected zero point"          # legend entry of marker and extrapolation, the toe-compensation term for O'; None leaves it out

# Write each x tick as a normalised "coefficient x 10^exponent" (2x10^5).
X_SCI_NOTATION = False                         # scientific notation on the x axis

# Two independent background fills:
#   (1) axes background: the rectangle inside the spines (ax.set_facecolor).
#   (2) figure background: everything outside it (fig.patch + savefig).
# Colours take names or hex ("#eaf2ff", "lightyellow").

SHOW_AXES_BG = False                            # fill the axes background (inside the spines)
AXES_BG_COLOR = "#cacaca"                    # axes background colour
AXES_BG_ALPHA = 1.0                            # axes background opacity (0 clear to 1 opaque)

SHOW_FIGURE_BG = True                          # fill the figure background (the whole image)
FIGURE_BG_COLOR = "#ffffff"                  # figure background colour
FIGURE_BG_ALPHA = 1                            # figure background opacity (0 clear to 1 opaque)

# Error bands draw mean +/- standard deviation as dashed bounds plus a
# translucent fill. Kept from the scaffold; no curve here sets "std_col", so no
# curve gets one.

STD_MULT = 1.0                                 # band half-width in standard deviations (1.0 = +/-1 sigma)
STD_BAND_COLOR = "auto"                        # "auto" follows each curve's own colour; or write one colour for all bands
STD_BAND_ALPHA = 0.25                          # fill opacity (0 clear to 1 opaque)
STD_EDGE_STYLE = "--"                          # bound line style ("--" dashed, ":" dotted, "-." dash-dot)
STD_EDGE_WIDTH = 3.0                           # bound line width, half the 6.0 of a main curve

# =====================================================================
#                              CURVE LIST
# =====================================================================
# One dict per curve, each free to come from a different file or a different
# column of the same file. Copy an entry to add a curve; the legend lists them
# in this order.

#   file  : data file (lines starting with # are skipped as comments)
#   x_col : column holding the x data, counting from 0
#   y_col : column holding the y data
#   std_col: column holding the standard deviation (optional). Setting it draws
#            the error band described by the STD_* constants above.
#            omitted = no band
#            "auto"  = y_col + 1, for files with interleaved mean/std columns
#            integer = that column
#            "auto" on a file without std columns picks up a neighbouring data
#            column and silently draws a wrong band; omit std_col there.
#   label : legend text
#   name  : output file name stem with ONE_FIGURE_PER_CURVE (optional, falls
#           back to the label, slugified)
#   title : figure title when the figure holds this curve alone (optional,
#           falls back to TITLE); drawn only with SHOW_TITLE
#   legend_loc: legend position when the figure holds this curve alone
#           (optional, falls back to LEGEND_LOC)
#   xlim, ylim: (low, high) of the x or y axis when the figure holds this curve
#           alone (optional); None in either place keeps the automatic limit
#   run   : run name "<n>-<k>" (optional). A figure that holds this curve alone
#           has its strain measured from the run's O' (SHIFT_TO_CORRECTED_ZERO)
#           and gets the fit window, O' with the extrapolation; the linear fit
#           and its text when the run is in calc_modulus.RUNS; the 0.2 % offset
#           line when it is in calc_offset_yield.RUNS.
#   kind  : "line" or "scatter" (default "line")
#   color : colour ("black", "red", "tab:blue", "#1f77b4")
#   x_min : lower x limit for this curve (optional). Omitted falls back to the
#           global X_MIN; None removes the limit for this curve only.
#   x_max : upper x limit for this curve, same fallback rule as x_min.
#   --- kind="line" only ---
#   style : line style ("-" solid, "--" dashed, "-." dash-dot, ":" dotted)
#   width : line width
#   --- kind="scatter" only ---
#   marker: marker shape ("o" circle, "s" square, "^" triangle, "D" diamond)
#   size  : marker size

# Columns of processed_data/metal/sample_<n>-<run>.dat (see its "#" header).
COL_STRAIN, COL_STRESS = 3, 4

# Colour, legend label and title per sample; the materials are those of
# metal/sample_list.txt.
SPECIMENS = {
    1: {"color": "#d62728", "label": "AISI 1018 (cold-rolled)",
        "title": "Cold-Rolled AISI 1018 Steel"},
    2: {"color": "#1f77b4", "label": "ASTM A-36 (annealed)",
        "title": "Annealed ASTM A-36 Steel"},
    3: {"color": "#2ca02c", "label": "AISI 1095 (quenched)",
        "title": "Quenched AISI 1095 Steel"},
}
# Legend position and y-axis limits per run number after the hyphen: run 1
# stops at about 8 kN (peak about 286 MPa), run 2 runs to fracture. The y top of
# 400 MPa leaves room for the four-entry upper-left legend above run 1's fit window.
RUN_LAYOUT = {
    1: {"legend_loc": "upper left", "ylim": (None, 400.0)},
    2: {"legend_loc": "lower right", "ylim": (None, None)},
}
# Settings of one figure, by run name, that replace those of RUN_LAYOUT. The
# strain axis of 3-2 runs to 7.5 % so that its seven-entry lower-right legend
# clears the offset line and the curve.
FIGURE_LAYOUT = {
    "3-2": {"xlim": (None, 7.5)},
}

CURVES = [
    {"file": str(DATA_DIR / f"sample_{n}-{run}.dat"),
     "x_col": COL_STRAIN,
     "y_col": COL_STRESS,
     "label": spec["label"],
     "name": f"sample_{n}-{run}",
     "title": spec["title"],
     **layout,
     **FIGURE_LAYOUT.get(f"{n}-{run}", {}),
     "run": f"{n}-{run}",
     "kind": "line",
     "style": "-",
     "color": spec["color"],
     "width": 6.0,
     }
    for n, spec in SPECIMENS.items()
    for run, layout in RUN_LAYOUT.items()
]

# =====================================================================
#                              FUNCTIONS
# =====================================================================

def axis_label(var, unit):
    r"""Combine a variable name and a unit into "name (unit)".

    Rewrites each ^exponent in the unit as an upright bold superscript
    $^{\mathbf{...}}$, since mathtext does not inherit fontweight.
    """
    unit = re.sub(r"\^(-?\w+)", r"$^{\\mathbf{\1}}$", unit)
    return f"{var} ({unit})"


X_LABEL = axis_label(X_VAR, X_UNIT)
Y_LABEL = axis_label(Y_VAR, Y_UNIT)


def resolve_std_col(curve):
    """Resolve a curve's "std_col" to a column number, or None for no band.

    Omitted or None gives None, "auto" gives y_col + 1, and an integer is the
    column itself. Tested with is None / == "auto" rather than truthiness,
    because "std_col": 0 is a valid column and is falsy.
    """
    spec = curve.get("std_col")
    if spec is None:
        return None
    if spec == "auto":
        return curve["y_col"] + 1
    return spec


def load_curve(curve):
    """Read one curve's columns and return (x, y, std).

    Reads a third column only when std_col resolves to one; std is None
    otherwise, meaning the curve gets no error band.
    """
    std_col = resolve_std_col(curve)
    cols = (curve["x_col"], curve["y_col"])
    if std_col is not None:
        cols += (std_col,)
    try:
        data = np.loadtxt(curve["file"], comments="#", usecols=cols, unpack=True)
    except ValueError as err:
        # numpy names the bad column index but not the file, and an "auto"
        # std_col never appears in CURVES at all. Add both.
        raise ValueError(
            f"读取 {curve['file']}（{curve['label']}）的第 {cols} 列失败：{err}"
        ) from err
    if std_col is None:
        x, y = data
        std = None
    else:
        x, y, std = data
    return x, y, std


def draw_std_band(ax, x, y, std, color):
    """Draw one curve's error band: dashed bounds at y +/- STD_MULT * std
    plus a translucent fill between them.

    The band takes the curve's own colour when STD_BAND_COLOR is "auto", and
    carries no label, so it stays out of the legend.
    """
    band_color = color if STD_BAND_COLOR == "auto" else STD_BAND_COLOR
    lower = y - STD_MULT * std
    upper = y + STD_MULT * std

    # Layers: fill 1 < bounds 1.5 < curves 2 (matplotlib's default) < spines 2.5.
    # The whole band sits below 2 so every main curve draws over every band,
    # while the curves keep the default that puts them under the spines.
    # linewidth=0 removes the 1pt outline fill_between draws by default, which
    # would double up with the bound lines.
    ax.fill_between(x, lower, upper, color=band_color, alpha=STD_BAND_ALPHA,
                    linewidth=0, zorder=1)
    for bound in (lower, upper):
        ax.plot(x, bound, linestyle=STD_EDGE_STYLE, color=band_color,
                linewidth=STD_EDGE_WIDTH, zorder=1.5)


def legend_anchor(loc):
    """Return (anchor_x, anchor_y, dx, dy) for a legend position.

    The anchor is the matching point of the axes edge in axes fractions; dx and
    dy are the inward directions of the inset (0 along a centred axis).
    """
    try:
        vertical, horizontal = loc.split()
        anchor_y, dy = {"upper": (1, -1), "lower": (0, 1)}[vertical]
        anchor_x, dx = {"left": (0, 1), "center": (0.5, 0), "right": (1, -1)}[horizontal]
    except (ValueError, KeyError):
        raise ValueError(
            f"图例位置只能是 upper/lower 加 left/center/right（如 \"lower right\"），当前为 {loc!r}"
        ) from None
    return anchor_x, anchor_y, dx, dy


def fit_window_fractions(run):
    """Return (lower, upper) fraction of the peak stress of the run's elastic fit window.

    calc_modulus's FIT_LOW and FIT_HIGH for a run in calc_modulus.RUNS,
    calc_offset_yield's for any other run.
    """
    if run in calc_modulus.RUNS:
        return calc_modulus.FIT_LOW, calc_modulus.FIT_HIGH
    return calc_offset_yield.FIT_LOW, calc_offset_yield.FIT_HIGH


def elastic_fit(run):
    """Return (strain, stress, window, m, b, e0) of the run's elastic fit.

    strain and stress are the recorded columns; window is the row slice that
    calc_offset_yield.select_fit_window() picks with fit_window_fractions();
    m, b and e0 = -b / m come from calc_offset_yield.fit_elastic_line(). For a
    run of calc_modulus this is the fit of calc_modulus.modulus(), for a run of
    calc_offset_yield its Step 2.
    """
    strain, stress, _ = calc_offset_yield.read_curve(run)
    window = calc_offset_yield.select_fit_window(stress, *fit_window_fractions(run))
    m, b, _, e0 = calc_offset_yield.fit_elastic_line(strain, stress, window)
    return strain, stress, window, m, b, e0


def draw_fit_window(ax, run, shift):
    """Draw the elastic fit window of one run as a filled, outlined rectangle.

    The rows are those of elastic_fit(). The rectangle spans them in x from the
    smallest to the largest strain, moved by -shift onto the figure's strain
    axis, and in y from the lower to the upper fraction of fit_window_fractions()
    times the peak stress. Its fill carries FIT_WINDOW_ALPHA in an RGBA colour,
    so the outline stays opaque. The axis limits are read first and restored
    afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    strain, stress, window, _, _, _ = elastic_fit(run)
    fit_low, fit_high = fit_window_fractions(run)
    fitted = strain[window] - shift
    x0, x1 = fitted.min(), fitted.max()
    y0, y1 = fit_low * stress.max(), fit_high * stress.max()

    # Layers: window 1 < curve 2 < offset line 2.2 < spines 2.5.
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                           facecolor=to_rgba(FIT_WINDOW_COLOR, FIT_WINDOW_ALPHA),
                           edgecolor=FIT_WINDOW_EDGE_COLOR,
                           linewidth=FIT_WINDOW_EDGE_WIDTH,
                           zorder=1, label=FIT_WINDOW_LABEL))

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_fit_line(ax, run, shift):
    """Draw the fitted elastic line of one run of calc_modulus over its fit window.

    The line is sigma = m * e + b of calc_modulus.modulus(), from the smallest
    to the largest strain of the fitted rows, drawn at e - shift on the figure's
    strain axis. The axis limits are read first and restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    strain, _, _ = calc_offset_yield.read_curve(run)
    fit = calc_modulus.modulus(run)
    fitted = strain[fit["window"]]
    ends = np.array([fitted.min(), fitted.max()])

    # Layers: window 1 < curve 2 < fitted line 2.2 < spines 2.5.
    ax.plot(ends - shift, fit["m"] * ends + fit["b"], color=FIT_LINE_COLOR,
            linestyle=FIT_LINE_STYLE, linewidth=FIT_LINE_WIDTH, zorder=2.2,
            label=FIT_LEGEND_LABEL)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_fit_text(ax, run):
    """Write the fit results of one run of calc_modulus above the axes; return the text.

    Two lines, from calc_modulus.modulus()'s report strings: the modulus
    (FIT_SYMBOL) in FIT_SLOPE_UNIT and R^2. Symbols are in mathtext italics,
    the exponent of R^2 upright bold as in axis_label(). The block is centred
    on the axes top, raised by FIT_TEXT_PAD pt, with its lines left-aligned,
    and kept out of tight_layout().
    """
    fit = calc_modulus.modulus(run)
    lines = [
        f"${FIT_SYMBOL}$ = {fit['E_report']} {FIT_SLOPE_UNIT}",
        rf"$R^{{\mathbf{{2}}}}$ = {fit['r2_report']}",
    ]
    raise_by = ScaledTranslation(0, FIT_TEXT_PAD / 72, ax.figure.dpi_scale_trans)
    block = ax.text(0.5, 1, "\n".join(lines), transform=ax.transAxes + raise_by,
                    ha="center", va="bottom", multialignment="left",
                    color="black", fontsize=FIT_FONTSIZE, fontweight="bold")
    block.set_in_layout(False)
    return block


def draw_offset_line(ax, run, shift):
    """Draw the 0.2 % offset line of one run.

    Runs calc_offset_yield.read_curve() and offset_yield() with that script's
    FIT_LOW and FIT_HIGH, the same calls that produce offset_yield.dat. The line
    is calc_offset_yield.offset_line(), sigma = m * (eps - OFFSET_STRAIN) on the
    strain eps measured from O', drawn at eps + e0 - shift on the figure's strain
    axis (at eps itself when the figure is shifted by e0), from zero stress up to
    (1 + OFFSET_LINE_OVERSHOOT) * sigma_y so that it runs past the point where it
    meets the curve. The axis limits are read first and restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    strain, stress, _ = calc_offset_yield.read_curve(run)
    result = calc_offset_yield.offset_yield(strain, stress, calc_offset_yield.FIT_LOW,
                                            calc_offset_yield.FIT_HIGH)

    if np.isnan(result["sigma_y"]):
        print(f"    警告：{run} 的曲线没有碰到偏移线，图上不画偏移线")
    else:
        # Strains from O' where the offset line is at zero stress and at the top of
        # the drawn segment, eps = sigma / m + OFFSET_STRAIN; adding e0 - shift
        # places them on the strain axis of the figure.
        ends = np.array([0.0, (1 + OFFSET_LINE_OVERSHOOT) * result["sigma_y"]])
        ends_eps = ends / result["m"] + calc_offset_yield.OFFSET_STRAIN
        ax.plot(ends_eps + result["e0"] - shift,
                calc_offset_yield.offset_line(ends_eps, result["m"]),
                color=OFFSET_LINE_COLOR, linestyle=OFFSET_LINE_STYLE,
                linewidth=OFFSET_LINE_WIDTH, zorder=2.2, label=OFFSET_LINE_LABEL)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_strengths(ax, run, shift):
    """Mark the yield strength sigma_s and the tensile strength UTS of one run.

    Runs calc_offset_yield.offset_yield() with that script's FIT_LOW and
    FIT_HIGH, as draw_offset_line() does: sigma_s is its sigma_y at the
    intersection eps_y (from O'), drawn at eps_y + e0 - shift on the figure's
    strain axis; UTS is the maximum stress of the run, at its recorded strain -
    shift. The markers are open, and each legend entry gives the symbol and the
    value to VALUE_SIGFIGS significant figures. The axis limits are read first
    and restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    strain, stress, _ = calc_offset_yield.read_curve(run)
    result = calc_offset_yield.offset_yield(strain, stress, calc_offset_yield.FIT_LOW,
                                            calc_offset_yield.FIT_HIGH)
    peak = int(np.argmax(stress))
    marks = [(strain[peak], stress[peak], UTS_MARKER, STRENGTH_UTS_LABEL)]
    if not np.isnan(result["sigma_y"]):
        marks.insert(0, (result["eps_y"] + result["e0"], result["sigma_y"], YIELD_MARKER,
                         STRENGTH_YIELD_LABEL))

    # Layers: curve 2 < markers 2.4 < spines 2.5.
    for x, y, marker, label in marks:
        value = calc_offset_yield.round_sig_display(y, VALUE_SIGFIGS)
        ax.plot(x - shift, y, linestyle="none", marker=marker,
                markersize=STRENGTH_MARKER_SIZE, markerfacecolor="none",
                markeredgecolor=STRENGTH_COLOR, markeredgewidth=STRENGTH_MARKER_EDGE_WIDTH,
                zorder=2.4, label=label.format(value=value))

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_fracture(ax, run, shift):
    """Mark the fracture point of one run with a cross and give its strain in the legend.

    From calc_elongation.curve_elongation(): the fracture point (e_f, sigma_f),
    drawn at e_f - shift on the figure's strain axis; the legend entry gives the
    strain at fracture from O', e_f - e0, to VALUE_SIGFIGS significant figures.
    The axis limits are read first and restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    curve = calc_elongation.curve_elongation(run)
    value = calc_offset_yield.round_sig_display(curve["at_fracture"], VALUE_SIGFIGS)
    label = FRACTURE_LABEL.format(value=value)

    # Layers: curve 2 < fracture marker 2.4 < spines 2.5.
    ax.plot(curve["e_f"] - shift, curve["sigma_f"], linestyle="none", marker=FRACTURE_MARKER,
            markersize=FRACTURE_MARKER_SIZE, markeredgecolor=FRACTURE_COLOR,
            markeredgewidth=FRACTURE_MARKER_EDGE_WIDTH, zorder=2.4, label=label)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_corrected_zero(ax, run, shift, color):
    """Mark O' of one run and extrapolate its elastic line down to it, as one artist.

    From elastic_fit(): the line sigma = m * e + b runs from O' (e0, zero stress)
    up to the strain of the first row of the fit window, drawn at e - shift on
    the figure's strain axis, dashed in color; O' carries the open marker
    (markevery=[0]). Without SHOW_EXTRAPOLATION only the marker is drawn. The
    axis limits are read first and restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    strain, _, window, m, b, e0 = elastic_fit(run)
    if SHOW_EXTRAPOLATION:
        x = np.array([e0, strain[window.start]])
        style = EXTRAPOLATION_STYLE
    else:
        x = np.array([e0])
        style = "none"

    # Layers: curve 2 < offset line 2.2 < O' and extrapolation 2.3 < spines 2.5.
    ax.plot(x - shift, m * x + b, color=color, linestyle=style,
            linewidth=EXTRAPOLATION_WIDTH, marker=ORIGIN_MARKER, markevery=[0],
            markersize=ORIGIN_MARKER_SIZE, markerfacecolor="none",
            markeredgecolor=ORIGIN_COLOR, markeredgewidth=ORIGIN_MARKER_EDGE_WIDTH,
            zorder=2.3, label=ORIGIN_LABEL)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def make_plot(curves, output_file, t_min=None, t_max=None):
    """Draw every curve in curves on one axes and save it as SVG and PDF.

    curves : list of curve dicts (see CURVES at the top). With a single curve,
             its "title" and "legend_loc" replace TITLE and LEGEND_LOC.
    t_min  : global x lower limit; when set, each curve keeps only x >= t_min.
    t_max  : global x upper limit; when set, each curve keeps only x <= t_max.
    """
    own = curves[0] if len(curves) == 1 else {}
    title = own.get("title", TITLE)
    legend_loc = own.get("legend_loc", LEGEND_LOC)
    # The strain axis of a single-curve figure of a run starts at that run's O'
    # when SHIFT_TO_CORRECTED_ZERO is on: every strain drawn is e - shift.
    run = own.get("run")
    shift = elastic_fit(run)[5] if (SHIFT_TO_CORRECTED_ZERO and run) else 0.0

    fig, ax = plt.subplots(figsize=(10, 10))

    # (1) Axes background: the rectangle inside the spines.
    if SHOW_AXES_BG:
        ax.set_facecolor(AXES_BG_COLOR)
        ax.patch.set_alpha(AXES_BG_ALPHA)
    # (2) Figure background: everything outside it. savefig must be given the
    #     facecolor for this to reach the file (see the save call below).
    if SHOW_FIGURE_BG:
        fig.patch.set_facecolor(FIGURE_BG_COLOR)
        fig.patch.set_alpha(FIGURE_BG_ALPHA)

    # Draw the curves in order; the legend lists them in the same order.
    for curve in curves:
        x, y, std = load_curve(curve)
        x = x - shift
        # A curve's own x_min / x_max wins over the global limits.
        lo = curve.get("x_min", t_min)
        hi = curve.get("x_max", t_max)
        mask = np.ones(len(x), dtype=bool)
        if lo is not None:
            mask &= x >= lo
        if hi is not None:
            mask &= x <= hi
        x, y = x[mask], y[mask]
        if std is not None:
            std = std[mask]

        # Band first, curve second; the final stacking comes from the zorders
        # set in draw_std_band. std is None when the curve has no std_col.
        if std is not None:
            draw_std_band(ax, x, y, std, curve["color"])

        kind = curve.get("kind", "line")
        if kind == "scatter":
            # Markers only, no connecting line.
            ax.plot(x, y, linestyle="none", color=curve["color"],
                    marker=curve.get("marker", "o"),
                    markersize=curve.get("size", 8), label=curve["label"])
        else:
            ax.plot(x, y, linestyle=curve["style"], color=curve["color"],
                    linewidth=curve["width"], label=curve["label"])

    # A single curve's own "xlim" / "ylim" replace the automatic limits where they
    # are not None; set before the overlays, which keep whatever limits they find.
    left, right = own.get("xlim", (None, None))
    if left is not None or right is not None:
        ax.set_xlim(left=left, right=right)
    bottom, top = own.get("ylim", (None, None))
    if bottom is not None or top is not None:
        ax.set_ylim(bottom=bottom, top=top)

    # The fit window and O' with its extrapolation go on a single-curve figure of
    # any run, the linear fit and its text on one of a run that calc_modulus
    # analyses, the 0.2 % offset line, sigma_s, the UTS and the fracture point on
    # one of a run that calc_offset_yield analyses; all are drawn on the shifted
    # strain axis. The legend lists them after the curve in this order.
    fit_text = None
    if SHOW_FIT_WINDOW and run:
        draw_fit_window(ax, run, shift)
    if SHOW_FIT_LINE and run in calc_modulus.RUNS:
        draw_fit_line(ax, run, shift)
    if SHOW_OFFSET_LINE and run in calc_offset_yield.RUNS:
        draw_offset_line(ax, run, shift)
    if SHOW_ORIGIN_MARK and run:
        draw_corrected_zero(ax, run, shift, own["color"])
    if SHOW_STRENGTHS and run in calc_offset_yield.RUNS:
        draw_strengths(ax, run, shift)
    if SHOW_FRACTURE and run in calc_offset_yield.RUNS:
        draw_fracture(ax, run, shift)
    if SHOW_FIT_TEXT and run in calc_modulus.RUNS:
        fit_text = draw_fit_text(ax, run)

    # labelpad / pad push the names and title away from the plot body. The title
    # is always set here so that tight_layout() leaves room for it; it is cleared
    # after the layout unless SHOW_TITLE is on and no fit text takes its place.
    if SHOW_XLABEL:
        ax.set_xlabel(X_LABEL, fontsize=30, fontweight="bold", labelpad=12)
    if SHOW_YLABEL:
        ax.set_ylabel(Y_LABEL, fontsize=30, fontweight="bold", labelpad=12)
    ax.set_title(title, fontsize=30, fontweight="bold", pad=18)

    # One minor tick between each pair of major ticks.
    ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    ax.yaxis.set_minor_locator(AutoMinorLocator(2))

    # Thick, inward-pointing ticks on all four sides (group publication style).
    # pad moves the tick labels away from the plot body; width thickens the ticks.
    major_tick_length = 12  # major tick length in pt; the legend gap is derived from it
    ax.tick_params(axis="both", which="major", labelsize=28, pad=10,
                   width=4.0, length=major_tick_length,
                   direction="in", top=True, right=True)
    ax.tick_params(axis="both", which="minor", labelsize=28,
                   width=2.5, length=6, direction="in", top=True, right=True)
    # Bold tick labels.
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontweight("bold")

    # Scientific x ticks, each a normalised coefficient in [1, 10) times a power
    # of ten. Built from Unicode superscript digits as plain text rather than
    # mathtext, so the ticks render in font.family and honour the bold loop above.
    if X_SCI_NOTATION:
        _SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
        def _sci_tick(value, _pos):
            if value == 0:
                return "0"
            exp = int(np.floor(np.log10(abs(value)) + 1e-10))
            mant = value / 10.0 ** exp
            if abs(mant) >= 10:            # floating-point guard, keeps the coefficient in [1, 10)
                mant /= 10.0
                exp += 1
            return f"{mant:g}×10{str(exp).translate(_SUP)}"
        ax.xaxis.set_major_formatter(FuncFormatter(_sci_tick))

    # Legend at legend_loc, offset inward so it keeps a gap of 0.5 * tick
    # length from the inward-pointing tick tips:
    #   distance from the spine = tick length + 0.5 * tick length.
    # A centred legend is shifted along the vertical only.
    if SHOW_LEGEND:
        anchor_x, anchor_y, dx, dy = legend_anchor(legend_loc)
        gap_pt = 1.5 * major_tick_length
        offset = ScaledTranslation(dx * gap_pt / 72, dy * gap_pt / 72,
                                   fig.dpi_scale_trans)
        legend = ax.legend(loc=legend_loc, bbox_to_anchor=(anchor_x, anchor_y),
                           bbox_transform=ax.transAxes + offset,
                           fontsize=26, frameon=True, edgecolor="black",
                           framealpha=1.0, borderaxespad=0)
        legend.get_frame().set_linewidth(2.5)
        for text in legend.get_texts():
            text.set_fontweight("bold")

    # No grid lines; keep the plot border and make it thick.
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_linewidth(5.0)
    # Square plot box: 1:1 ratio between the x- and y-axis lengths.
    ax.set_box_aspect(1)

    fig.tight_layout()
    if not SHOW_TITLE or fit_text is not None:
        ax.set_title("")
    # bbox_extra_artists extends the saved image to include the fit text, which
    # stays out of the layout.
    extra_artists = [fit_text] if fit_text is not None else None
    # Save once per format in OUTPUT_FORMATS from the same figure. Passing
    # facecolor writes the figure background into the file. Do not use EPS:
    # PostScript has no transparency and would flatten the translucent sigma
    # bands into opaque blocks over the curves.
    _base = output_file[:-4] if output_file.lower().endswith(".svg") else output_file
    for _fmt in OUTPUT_FORMATS:
        fig.savefig(_base + "." + _fmt, format=_fmt, bbox_inches="tight",
                    bbox_extra_artists=extra_artists, facecolor=fig.get_facecolor())
    print(f"Saved figure to {output_file}")
    plt.close(fig)

# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    if not ONE_FIGURE_PER_CURVE:
        make_plot(CURVES, OUTPUT_FILE, t_min=X_MIN, t_max=X_MAX)
        return
    # One figure per curve, named "<base>_<name>.svg"; without a "name", the label
    # slugified (letters, digits and hyphens kept, every other run of characters
    # -> "_").
    base = OUTPUT_FILE[:-4] if OUTPUT_FILE.lower().endswith(".svg") else OUTPUT_FILE
    for curve in CURVES:
        name = curve.get("name") or re.sub(r"[^0-9a-zA-Z-]+", "_", curve["label"]).strip("_").lower()
        make_plot([curve], f"{base}_{name}.svg", t_min=X_MIN, t_max=X_MAX)


if __name__ == "__main__":
    main()
