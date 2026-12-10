"""exp_4 figures: engineering stress versus engineering strain of the polymer tensile runs.

Adapted from the repository-root plot_line_scatter.py scaffold, by way of
plot_metal.py. Reads the .dat files that process_polymer.py writes to
processed_data/polymer/ and writes figures/polymer/ next to this file, two
figures per run: the whole curve up to the fracture point with the corrected
zero point O', the yield strength, the UTS and the fracture point marked, and
the start of the curve with the elastic fit window, the linear fit with its
slope and R^2 above the axes, and O'. Both figures extrapolate the elastic line
down to O', and the strain axis of both is measured from O'. The fit and O' come from
calc_offset_yield_polymer.elastic_fit() and the yield point from
calc_yield_point_polymer.yield_point(), so they match
processed_data/polymer/offset_yield.dat and yield_point.dat.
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

import calc_offset_yield
import calc_offset_yield_polymer
import calc_yield_point_polymer
import process_polymer

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================
# Paths are anchored on this file, not the working directory, so the script
# runs from anywhere.
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "processed_data" / "polymer"
FIGURE_DIR = BASE_DIR / "figures" / "polymer"

# An axis label is built as "variable name (unit)" from two separate fields:
#   *_VAR : wrap symbols in $...$ for italics (r"$q$"); write function names
#           and words as plain text for upright type ("Time").
#   *_UNIT: plain text; mark exponents with ^ ("nm^-1"), which axis_label()
#           turns into upright bold superscripts.

X_VAR = "Engineering Strain"                   # x axis variable name
X_UNIT = "%"                                   # x axis unit
Y_VAR = "Engineering Stress"                   # y axis variable name
Y_UNIT = "MPa"                                 # y axis unit
TITLE = "Polymer Tensile Tests"                # figure title; a figure of one curve takes that curve's "title" instead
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
# from the window's lower to its upper bound (the run's
# calc_offset_yield_polymer.FIT_WINDOWS fractions of the first maximum stress,
# or the outermost fitted rows of a window extended to FIT_MIN_ROWS rows).
# Drawn on a single-curve figure whose curve has "overlays".
SHOW_FIT_WINDOW = True
FIT_WINDOW_COLOR = "#bfbfbf"                   # fill colour
FIT_WINDOW_ALPHA = 0.35                        # fill opacity (0 clear to 1 opaque); the outline stays opaque
FIT_WINDOW_EDGE_COLOR = "#595959"              # outline colour
FIT_WINDOW_EDGE_WIDTH = 2.0                    # outline width
FIT_WINDOW_LABEL = "Fit window"                # legend entry of the rectangle; None leaves it out

# Linear fit of calc_offset_yield_polymer.elastic_fit(), drawn as in
# plot_metal.py on a single-curve figure whose curve has "overlays": the fitted
# line sigma = m * e + b from the smallest to the largest strain of the fitted
# rows. The extrapolation to O' (draw_corrected_zero()) ends where it starts.
SHOW_FIT_LINE = True
FIT_LINE_COLOR = "black"                       # fitted line colour
FIT_LINE_STYLE = "--"                          # fitted line style
FIT_LINE_WIDTH = 3.0                           # fitted line width, half the 6.0 of a main curve
FIT_LEGEND_LABEL = "Linear fit"                # legend entry of the fitted line; None leaves it out

# Results of the same fit, written as in plot_metal.py above the axes of a
# single-curve figure whose curve has "overlays", in place of the title: the
# modulus E, the slope with strain as a fraction (E of elastic_fit(), in
# FIT_SLOPE_UNIT), and R^2, to VALUE_SIGFIGS significant figures. The text block
# stays out of the layout, so the axes keep their standard size, and is added to
# the saved image.
SHOW_FIT_TEXT = True
FIT_FONTSIZE = 28                              # text block size, same as the tick labels
FIT_TEXT_PAD = 18                              # gap between the axes top and the block (pt), the title's pad
FIT_SYMBOL = "E"                               # symbol of the slope, in mathtext italics
FIT_SLOPE_UNIT = "MPa"                         # unit written after the slope

# 0.2 % offset line of calc_offset_yield_polymer, drawn on a single-curve figure
# whose curve has "overlays". It runs from zero stress up to (1 + overshoot) *
# sigma_y, or up to the strain of the first maximum when the curve does not meet
# it before there.
SHOW_OFFSET_LINE = False
OFFSET_LINE_COLOR = "black"                    # offset line colour
OFFSET_LINE_STYLE = "--"                       # offset line style
OFFSET_LINE_WIDTH = 3.0                        # offset line width, half the 6.0 of a main curve
OFFSET_LINE_LABEL = f"{calc_offset_yield.OFFSET_STRAIN:g}% offset"  # legend entry of the offset line; None leaves it out
OFFSET_LINE_OVERSHOOT = 0.1                    # the line runs from zero stress up to (1 + this) * sigma_y

# ASTM D638 yield point of calc_yield_point_polymer.yield_point(), whose stress is
# the reported yield strength: an open marker on the curve, drawn on a
# single-curve figure whose curve has "overlays". No value is written on the
# figure. The YIELD_* marker style also serves sigma_s of draw_strengths().
SHOW_YIELD_POINT = False
YIELD_MARKER = "D"                             # marker shape
YIELD_MARKER_SIZE = 16                         # marker size
YIELD_MARKER_EDGE_WIDTH = 3.0                  # marker outline width; the face is left empty
YIELD_COLOR = "black"                          # marker colour
YIELD_LABEL = "Yield point"                    # legend entry, the D638 term; None leaves it out

# Significant figures of every value written on the figures, without uncertainty.
VALUE_SIGFIGS = 3

# Yield strength sigma_s (the stress at the D638 yield point) and tensile
# strength UTS (the maximum stress) of calc_yield_point_polymer.strength_properties(),
# drawn on a single-curve figure whose curve has "strengths": an open marker on
# each point, with the symbol and the value (VALUE_SIGFIGS significant figures)
# as its legend entry. When the maximum stress is at the yield point, one marker
# carries STRENGTH_BOTH_LABEL. sigma_s takes the YIELD_* marker style, UTS the
# same size, outline and colour with UTS_MARKER.
SHOW_STRENGTHS = True
UTS_MARKER = "s"                               # UTS marker shape
STRENGTH_YIELD_LABEL = r"$\sigma_s$ = {value} MPa"      # legend entry of sigma_s
STRENGTH_UTS_LABEL = "UTS = {value} MPa"                 # legend entry of UTS
STRENGTH_BOTH_LABEL = r"$\sigma_s$ = UTS = {value} MPa"  # legend entry when both lie at one point

# Fracture point, the last row of the curve, where the load is back to zero
# (process_polymer.fracture_index()), drawn on a single-curve figure whose curve
# has "fracture": a cross at the strain of process_polymer.corrected_strain() (a
# saturated displacement carried forward at the crosshead speed) and the stress
# of that row, with the strain at fracture measured from O' (VALUE_SIGFIGS
# significant figures) as its legend entry.
SHOW_FRACTURE = True
FRACTURE_MARKER = "x"                          # marker shape
FRACTURE_MARKER_SIZE = 16                      # marker size
FRACTURE_MARKER_EDGE_WIDTH = 3.0               # marker line width
FRACTURE_COLOR = "black"                       # marker colour
FRACTURE_LABEL = r"$\varepsilon_f$ = {value} %"  # legend entry; {value} is the strain at fracture

# Corrected zero point O': where the elastic line of
# calc_offset_yield_polymer.elastic_fit() meets zero stress, the e0 of
# processed_data/polymer/offset_yield.dat. With SHIFT_TO_CORRECTED_ZERO the
# strain axis of a single-curve figure whose curve has a "run" is measured from
# O' (e - e0): O' sits at zero strain, the data recorded before it at negative
# strain, and every overlay moves with them.
SHIFT_TO_CORRECTED_ZERO = True

# O' carries an open marker, and the elastic line is extrapolated from O' up to
# the smallest strain of the fitted rows, where the linear fit starts, as a
# dashed line in the curve's colour. Marker
# and extrapolation are one artist, so the legend shows them as one entry.
# Drawn on a single-curve figure whose curve has "corrected_zero".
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
#   run   : run name of process_polymer.RUNS (optional). A figure that holds
#           this curve alone has its strain measured from the run's O'
#           (SHIFT_TO_CORRECTED_ZERO).
#   overlays: True draws the fit window, the linear fit and its results, the
#           offset line and the yield point on a figure that holds this curve
#           alone (optional)
#   corrected_zero: True marks O' and draws the extrapolation of the elastic
#           line on a figure that holds this curve alone (optional)
#   strengths: True marks the yield strength sigma_s and the UTS on a figure
#           that holds this curve alone (optional)
#   fracture: True marks the fracture point and its strain on a figure that
#           holds this curve alone (optional)
#   kind  : "line" or "scatter" (default "line")
#   color : colour ("black", "red", "tab:blue", "#1f77b4")
#   x_min : lower x limit for this curve (optional); data below it is not drawn.
#           Omitted falls back to the global X_MIN; None removes the limit for
#           this curve only.
#   x_max : upper x limit for this curve, same fallback rule as x_min.
#   --- kind="line" only ---
#   style : line style ("-" solid, "--" dashed, "-." dash-dot, ":" dotted)
#   width : line width
#   marker: marker drawn on every data point (optional, none by default)
#   size  : marker size
#   --- kind="scatter" only ---
#   marker: marker shape ("o" circle, "s" square, "^" triangle, "D" diamond)
#   size  : marker size

# Columns of processed_data/polymer/<run>.dat (see its "#" header).
COL_STRAIN, COL_STRESS = process_polymer.COL_STRAIN, process_polymer.COL_STRESS

# Colour, legend label and title per run. The speeds are the nominal crosshead
# speeds of process_polymer.RUNS. The colours are ColorBrewer Dark2; the HDPE
# speed series (HDPE-2, HDPE-1, HDPE-3) and each quenched / not quenched pair
# pass the dataviz validator for all pairs.
SPECIMENS = {
    "LDPE-1": {"color": "#1f78b4", "label": "LDPE, 50 mm/min", "title": "LDPE, Not Quenched"},
    "LDPE-2": {"color": "#a6761d", "label": "Quenched LDPE, 50 mm/min", "title": "LDPE, Quenched"},
    "HDPE-1": {"color": "#d95f02", "label": "HDPE, 50 mm/min", "title": "HDPE, 50 mm/min"},
    "HDPE-2": {"color": "#1b9e77", "label": "HDPE, 5 mm/min", "title": "HDPE, 5 mm/min"},
    "HDPE-3": {"color": "#7570b3", "label": "HDPE, 500 mm/min", "title": "HDPE, 500 mm/min"},
    "HDPE-4": {"color": "#e7298a", "label": "Quenched HDPE, 50 mm/min", "title": "HDPE, Quenched"},
}

# The two figures of each run. "whole" shows the curve to the fracture point
# with O', sigma_s, the UTS and the fracture point marked; "start" shows the
# strains up to x_max (% from O') with the fit window, the linear fit and its
# results, and O', and a marker on every recorded row.
VIEWS = {
    "whole": {"suffix": "", "overlays": False, "corrected_zero": True, "strengths": True,
              "fracture": True},
    "start": {"suffix": "_start", "overlays": True, "corrected_zero": True, "strengths": False,
              "fracture": False, "marker": "o", "size": 12},
}
# Legend position and strain range per run and view. The start view's x axis
# runs from START_X_LOW to its x_max, so O' is in view also where the recorded
# data begin to the right of it (e0 < 0).
START_X_LOW = -6.0
RUN_LAYOUT = {
    "LDPE-1": {"whole": {"legend_loc": "lower center"},
               "start": {"legend_loc": "lower right", "x_max": 50.0}},
    "LDPE-2": {"whole": {"legend_loc": "lower center"},
               "start": {"legend_loc": "lower right", "x_max": 120.0}},
    "HDPE-1": {"whole": {"legend_loc": "upper right"},
               "start": {"legend_loc": "lower right", "x_max": 40.0}},
    "HDPE-2": {"whole": {"legend_loc": "upper right"},
               "start": {"legend_loc": "lower right", "x_max": 40.0}},
    "HDPE-3": {"whole": {"legend_loc": "lower center"},
               "start": {"legend_loc": "upper left", "x_max": 40.0, "ylim": (None, 55.0)}},
    "HDPE-4": {"whole": {"legend_loc": "lower center"},
               "start": {"legend_loc": "upper left", "x_max": 40.0, "ylim": (None, 45.0)}},
}

CURVES = []
for _run, _spec in SPECIMENS.items():
    for _view, _settings in VIEWS.items():
        _layout = dict(RUN_LAYOUT[_run][_view])
        if _view == "start":
            _layout["xlim"] = (START_X_LOW, _layout["x_max"])
        CURVES.append({
            "file": str(DATA_DIR / process_polymer.OUTPUT_NAME_FMT.format(run=_run)),
            "x_col": COL_STRAIN,
            "y_col": COL_STRESS,
            "label": _spec["label"],
            "name": f"{_run}{_settings['suffix']}",
            "title": _spec["title"],
            "run": _run,
            "overlays": _settings["overlays"],
            "corrected_zero": _settings["corrected_zero"],
            "strengths": _settings["strengths"],
            "fracture": _settings["fracture"],
            "kind": "line",
            "style": "-",
            "color": _spec["color"],
            "width": 6.0,
            **({"marker": _settings["marker"], "size": _settings["size"]} if "marker" in _settings else {}),
            **_layout,
        })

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


def draw_fit_window(ax, run, shift):
    """Draw the elastic fit window of one run as a filled, outlined rectangle.

    The rows are those of calc_offset_yield_polymer.elastic_fit(). The
    rectangle spans them in x from the smallest to the largest strain, moved by
    -shift onto the figure's strain axis, and in y from the window's lower to
    its upper bound. Its fill carries FIT_WINDOW_ALPHA in an RGBA colour, so the
    outline stays opaque. The axis limits are read first and restored
    afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    curve, fit = calc_offset_yield_polymer.elastic_fit(run)
    fitted = curve["strain"][fit["window"]] - shift
    x0, x1 = fitted.min(), fitted.max()
    y0, y1 = fit["lower"], fit["upper"]

    # Layers: window 1 < curve 2 < offset line 2.2 < spines 2.5.
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                           facecolor=to_rgba(FIT_WINDOW_COLOR, FIT_WINDOW_ALPHA),
                           edgecolor=FIT_WINDOW_EDGE_COLOR,
                           linewidth=FIT_WINDOW_EDGE_WIDTH,
                           zorder=1, label=FIT_WINDOW_LABEL))

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_fit_line(ax, run, shift):
    """Draw the fitted elastic line of one run over its fit window.

    The line is sigma = m * e + b of calc_offset_yield_polymer.elastic_fit(),
    from the smallest to the largest strain of the fitted rows, drawn at
    e - shift on the figure's strain axis. The axis limits are read first and
    restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    curve, fit = calc_offset_yield_polymer.elastic_fit(run)
    fitted = curve["strain"][fit["window"]]
    ends = np.array([fitted.min(), fitted.max()])

    # Layers: window 1 < curve 2 < fitted line 2.2 < spines 2.5.
    ax.plot(ends - shift, fit["m"] * ends + fit["b"], color=FIT_LINE_COLOR,
            linestyle=FIT_LINE_STYLE, linewidth=FIT_LINE_WIDTH, zorder=2.2,
            label=FIT_LEGEND_LABEL)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_fit_text(ax, run):
    """Write the elastic fit results of one run above the axes; return the text.

    Two lines from calc_offset_yield_polymer.elastic_fit(): the modulus E
    (FIT_SYMBOL, the slope with strain as a fraction, in FIT_SLOPE_UNIT) and
    R^2, both to VALUE_SIGFIGS significant figures. Symbols are in mathtext
    italics, the exponent of R^2 upright bold as in axis_label(). The block is
    centred on the axes top, raised by FIT_TEXT_PAD pt, with its lines
    left-aligned, and kept out of tight_layout().
    """
    _, fit = calc_offset_yield_polymer.elastic_fit(run)
    modulus = calc_offset_yield.round_sig_display(fit["E"], VALUE_SIGFIGS)
    r2 = calc_offset_yield.round_sig_display(fit["r2"], VALUE_SIGFIGS)
    lines = [
        f"${FIT_SYMBOL}$ = {modulus} {FIT_SLOPE_UNIT}",
        rf"$R^{{\mathbf{{2}}}}$ = {r2}",
    ]
    raise_by = ScaledTranslation(0, FIT_TEXT_PAD / 72, ax.figure.dpi_scale_trans)
    block = ax.text(0.5, 1, "\n".join(lines), transform=ax.transAxes + raise_by,
                    ha="center", va="bottom", multialignment="left",
                    color="black", fontsize=FIT_FONTSIZE, fontweight="bold")
    block.set_in_layout(False)
    return block


def draw_offset_line(ax, run, shift):
    """Draw the 0.2 % offset line of one run.

    The line is calc_offset_yield.offset_line(), sigma = m * (eps -
    OFFSET_STRAIN) on the strain eps measured from O', with m and e0 from
    calc_offset_yield_polymer.elastic_fit(), drawn at eps + e0 - shift on the
    figure's strain axis, from zero stress up to (1 + OFFSET_LINE_OVERSHOOT) *
    sigma_y, or, when sigma_y is nan, up to the strain of the first maximum. The
    axis limits are read first and restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    curve, fit = calc_offset_yield_polymer.elastic_fit(run)
    if np.isfinite(fit["sigma_y"]):
        top = (1 + OFFSET_LINE_OVERSHOOT) * fit["sigma_y"]
    else:
        eps_fm = curve["strain"][fit["fm_row"]] - fit["e0"]
        top = calc_offset_yield.offset_line(eps_fm, fit["m"])
        print(f"    {run}: 曲线在第一个极大值之前没碰到偏移线，偏移线画到第一个极大值的应变处")

    # Strains from O' where the offset line is at zero stress and at the top of
    # the drawn segment, eps = sigma / m + OFFSET_STRAIN; adding e0 - shift
    # places them on the strain axis of the figure.
    ends_eps = np.array([0.0, top]) / fit["m"] + calc_offset_yield.OFFSET_STRAIN
    ax.plot(ends_eps + fit["e0"] - shift, calc_offset_yield.offset_line(ends_eps, fit["m"]),
            color=OFFSET_LINE_COLOR, linestyle=OFFSET_LINE_STYLE,
            linewidth=OFFSET_LINE_WIDTH, zorder=2.2, label=OFFSET_LINE_LABEL)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_yield_point(ax, run, shift):
    """Mark the ASTM D638 yield point of one run with an open marker.

    The row is calc_yield_point_polymer.yield_point() on the run's curve, drawn
    at its strain - shift on the figure's strain axis. Nothing is drawn when the
    curve has no yield point. The axis limits are read first and restored
    afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    curve, _ = calc_offset_yield_polymer.elastic_fit(run)
    row, _ = calc_yield_point_polymer.yield_point(curve["strain"], curve["stress"])
    if row is None:
        print(f"    {run}: 没有屈服点，图上不画")
    else:
        # Layers: curve 2 < yield point 2.4 < spines 2.5.
        ax.plot(curve["strain"][row] - shift, curve["stress"][row], linestyle="none",
                marker=YIELD_MARKER, markersize=YIELD_MARKER_SIZE, markerfacecolor="none",
                markeredgecolor=YIELD_COLOR, markeredgewidth=YIELD_MARKER_EDGE_WIDTH,
                zorder=2.4, label=YIELD_LABEL)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_strengths(ax, run, shift):
    """Mark the yield strength sigma_s and the tensile strength UTS of one run.

    The rows are the yield point and the maximum stress of
    calc_yield_point_polymer.strength_properties(), drawn at their strain -
    shift on the figure's strain axis as open markers whose legend entries give
    the symbol and the value to VALUE_SIGFIGS significant figures. When the
    maximum is the yield point (tensile strength at yield), one marker carries
    STRENGTH_BOTH_LABEL. The axis limits are read first and restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    curve, _ = calc_offset_yield_polymer.elastic_fit(run)
    strength = calc_yield_point_polymer.strength_properties(run)
    at_yield = strength["designation"] == "yield"
    marks = []
    if strength["yield_row"] is not None:
        value = calc_offset_yield.round_sig_display(strength["yield_stress"], VALUE_SIGFIGS)
        label = STRENGTH_BOTH_LABEL if at_yield else STRENGTH_YIELD_LABEL
        marks.append((strength["yield_row"], YIELD_MARKER, label.format(value=value)))
    if not at_yield:
        value = calc_offset_yield.round_sig_display(strength["tensile"], VALUE_SIGFIGS)
        marks.append((strength["max_row"], UTS_MARKER, STRENGTH_UTS_LABEL.format(value=value)))

    # Layers: curve 2 < markers 2.4 < spines 2.5.
    for row, marker, label in marks:
        ax.plot(curve["strain"][row] - shift, curve["stress"][row], linestyle="none",
                marker=marker, markersize=YIELD_MARKER_SIZE, markerfacecolor="none",
                markeredgecolor=YIELD_COLOR, markeredgewidth=YIELD_MARKER_EDGE_WIDTH,
                zorder=2.4, label=label)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_fracture(ax, run, shift):
    """Mark the fracture point of one run with a cross and give its strain in the legend.

    The row is process_polymer.fracture_index(), where the load is back to
    zero; its strain is that of process_polymer.corrected_strain(), so a
    saturated displacement is carried forward at the crosshead speed. The cross
    is drawn at that strain - shift on the figure's strain axis and at the
    stress of the row; the legend entry gives the strain at fracture from O' to
    VALUE_SIGFIGS significant figures. The axis limits are read first and
    restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    curve, fit = calc_offset_yield_polymer.elastic_fit(run)
    strain, _ = process_polymer.corrected_strain(curve)
    row = process_polymer.fracture_index(curve["stress"])
    eps_f = strain[row] - fit["e0"]
    label = FRACTURE_LABEL.format(value=calc_offset_yield.round_sig_display(eps_f, VALUE_SIGFIGS))

    # Layers: curve 2 < fracture marker 2.4 < spines 2.5.
    ax.plot(strain[row] - shift, curve["stress"][row], linestyle="none", marker=FRACTURE_MARKER,
            markersize=FRACTURE_MARKER_SIZE, markeredgecolor=FRACTURE_COLOR,
            markeredgewidth=FRACTURE_MARKER_EDGE_WIDTH, zorder=2.4, label=label)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def draw_corrected_zero(ax, run, shift, color):
    """Mark O' of one run and extrapolate its elastic line down to it, as one artist.

    From calc_offset_yield_polymer.elastic_fit(): the line sigma = m * e + b
    runs from O' (e0, zero stress) up to the smallest strain of the fitted rows,
    where draw_fit_line() starts, drawn at e - shift on the figure's strain
    axis, dashed in color; O' carries the open marker (markevery=[0]). Without
    SHOW_EXTRAPOLATION only the marker is drawn. The axis limits are read first
    and restored afterwards.
    """
    x_lo, x_hi = ax.get_xlim()
    y_lo, y_hi = ax.get_ylim()
    curve, fit = calc_offset_yield_polymer.elastic_fit(run)
    if SHOW_EXTRAPOLATION:
        x = np.array([fit["e0"], curve["strain"][fit["window"]].min()])
        style = EXTRAPOLATION_STYLE
    else:
        x = np.array([fit["e0"]])
        style = "none"

    # Layers: curve 2 < offset line 2.2 < O' and extrapolation 2.3 < spines 2.5.
    ax.plot(x - shift, fit["m"] * x + fit["b"], color=color, linestyle=style,
            linewidth=EXTRAPOLATION_WIDTH, marker=ORIGIN_MARKER, markevery=[0],
            markersize=ORIGIN_MARKER_SIZE, markerfacecolor="none",
            markeredgecolor=ORIGIN_COLOR, markeredgewidth=ORIGIN_MARKER_EDGE_WIDTH,
            zorder=2.3, label=ORIGIN_LABEL)

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)


def make_plot(curves, output_file, t_min=None, t_max=None):
    """Draw every curve in curves on one axes and save it as SVG and PDF.

    curves : list of curve dicts (see CURVES at the top). With a single curve,
             its "title", "legend_loc", "xlim" and "ylim" replace TITLE,
             LEGEND_LOC and the automatic limits.
    t_min  : global x lower limit; when set, each curve keeps only x >= t_min.
    t_max  : global x upper limit; when set, each curve keeps only x <= t_max.
    """
    own = curves[0] if len(curves) == 1 else {}
    title = own.get("title", TITLE)
    legend_loc = own.get("legend_loc", LEGEND_LOC)
    # The strain axis of a single-curve figure of a run starts at that run's O'
    # when SHIFT_TO_CORRECTED_ZERO is on: every strain drawn is e - shift.
    run = own.get("run")
    shift = (calc_offset_yield_polymer.elastic_fit(run)[1]["e0"]
             if (SHIFT_TO_CORRECTED_ZERO and run) else 0.0)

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
                    linewidth=curve["width"], marker=curve.get("marker"),
                    markersize=curve.get("size", 8), label=curve["label"])

    # A single curve's own "xlim" / "ylim" replace the automatic limits where
    # they are not None; set before the overlays, which keep whatever limits
    # they find.
    left, right = own.get("xlim", (None, None))
    if left is not None or right is not None:
        ax.set_xlim(left=left, right=right)
    bottom, top = own.get("ylim", (None, None))
    if bottom is not None or top is not None:
        ax.set_ylim(bottom=bottom, top=top)

    # The fit window, the linear fit, the 0.2 % offset line and the yield point go
    # on a single-curve figure whose curve has "overlays", O' with its
    # extrapolation on one whose curve has "corrected_zero", all on the shifted
    # strain axis; the fit results of "overlays" go above the axes. The legend
    # lists them after the curve in this order.
    fit_text = None
    if run and own.get("overlays"):
        if SHOW_FIT_WINDOW:
            draw_fit_window(ax, run, shift)
        if SHOW_FIT_LINE:
            draw_fit_line(ax, run, shift)
        if SHOW_OFFSET_LINE:
            draw_offset_line(ax, run, shift)
        if SHOW_YIELD_POINT:
            draw_yield_point(ax, run, shift)
    if run and own.get("corrected_zero") and SHOW_ORIGIN_MARK:
        draw_corrected_zero(ax, run, shift, own["color"])
    if run and own.get("overlays") and SHOW_FIT_TEXT:
        fit_text = draw_fit_text(ax, run)
    # sigma_s and the UTS go on a single-curve figure whose curve has "strengths",
    # the fracture point on one whose curve has "fracture".
    if run and own.get("strengths") and SHOW_STRENGTHS:
        draw_strengths(ax, run, shift)
    if run and own.get("fracture") and SHOW_FRACTURE:
        draw_fracture(ax, run, shift)

    # labelpad / pad push the names and title away from the plot body. The title
    # is always set here so that tight_layout() leaves room for it; it is cleared
    # after the layout unless SHOW_TITLE is on.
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
