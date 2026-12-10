"""Convert the metal tensile-test exports in metal/ into ASCII .dat files.

Each source .txt is one run written by the load frame's data logger: a header
of run name, column names, scale factors and specimen geometry that ends at an
"END OF HEADER**" line, then tab-separated rows of iteration, clock time, load
and displacement. Output goes to processed_data/metal/, one file per run, with
a "#" provenance header, the recorded channels, and the engineering strain and
stress derived from them.
"""

import re
from pathlib import Path

import numpy as np

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================
# Paths are anchored on this file, not the working directory, so the script
# runs from anywhere.

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "metal"
OUTPUT_DIR = BASE_DIR / "processed_data" / "metal"
OUTPUT_NAME_FMT = "sample_{run}.dat"
MATERIAL_LIST = DATA_DIR / "sample_list.txt"

SOURCE_ENCODING = "ascii"
OUTPUT_ENCODING = "ascii"      # see write_dat(): Python rejects non-ASCII at write time

# Header lines are located by these substrings; the first two numeric fields of
# each tagged line are read.
HEADER_END = "END OF HEADER"
SCALE_TAG = "scale factors"            # load (kN/V), displacement (mm/V)
GEOMETRY_TAG = "cross-sectional area"  # A0 (mm^2), gage length L0 (mm)

# Source columns: iteration, clock time (h:mm:ss.sss), load (kN), displacement (mm).
SRC_ITER, SRC_CLOCK, SRC_LOAD, SRC_DISP = 0, 1, 2, 3
SRC_NUM_FIELDS = 4
# Required start of the source column names at SRC_LOAD and SRC_DISP.
SRC_LOAD_NAME, SRC_DISP_NAME = "Load (kN)", "Displacement (mm)"

# Output columns, in order. Columns 0-2 are the recorded channels.
COL_TIME, COL_LOAD, COL_DISP, COL_STRAIN, COL_STRESS = 0, 1, 2, 3, 4
OUTPUT_LABELS = [
    "Time (s)",
    "Load (kN)",
    "Displacement (mm)",
    "Engineering Strain (%)",
    "Engineering Stress (MPa)",
]

# =====================================================================
#                             FINE TUNING
# =====================================================================

# Subtract the first-row load from every row before computing stress. The
# displacement is always taken relative to the first row.
ZERO_LOAD = True

# Drop the rows after fracture, following ASTM E8/E8M-21 7.11.3.3: the curve
# ends at the last row before the sudden load drop. A sudden drop is a one-row
# decrease of the zeroed load larger than FRACTURE_DROP_FRAC times the maximum
# load, searched from the maximum on. Without one, 7.11.3.4 applies: the curve
# ends at the last row before the load falls below FRACTURE_FORCE_FRAC times the
# maximum. A run with neither (the <n>-1 runs) keeps every row. The rows before
# loading are always kept.
TRIM_AFTER_FRACTURE = True
FRACTURE_DROP_FRAC = 0.05
FRACTURE_FORCE_FRAC = 0.10

# Number format: 9 significant digits hold the 6-decimal source values below 1000.
FLOAT_FMT = "%14.9g"
COLUMN_SEP = " "

# =====================================================================
#                              RUN LIST
# =====================================================================
# Run name -> source file under DATA_DIR. Run <n>-1 stops at about 8 kN and
# holds; run <n>-2 runs to fracture. Both runs of a sample carry the same A0
# and L0 in their headers. The sample number before the hyphen picks the
# material from MATERIAL_LIST.

RUNS = {
    "1-1": "sample_1-1.txt",
    "1-2": "sample_1-2.txt",
    "2-1": "sample_2-1.txt",
    "2-2": "sample_2-2.txt",
    "3-1": "sample_3-1.txt",
    "3-2": "sample_3-2.txt",
}

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def read_material_list(path):
    """Return {sample number: material description} from lines "sample <n>: <description>"."""
    materials = {}
    for line in path.read_text(encoding=SOURCE_ENCODING).splitlines():
        match = re.match(r"\s*sample\s+(\d+)\s*:\s*(.+?)\s*$", line, re.IGNORECASE)
        if match:
            materials[int(match.group(1))] = match.group(2)
    return materials


def numeric_fields(line):
    """Return the tab-separated fields of a header line that parse as floats."""
    values = []
    for field in line.split("\t"):
        try:
            values.append(float(field))
        except ValueError:
            continue
    return values


def tagged_values(header, tag, path):
    """Return the first two numbers on the header line that contains tag."""
    for line in header:
        if tag in line:
            values = numeric_fields(line)
            if len(values) >= 2:
                return values[0], values[1]
    raise ValueError(f"{path.name} 的头部里没找到含“{tag}”且带两个数值的行")


def clock_to_seconds(text):
    """Convert an "h:mm:ss.sss" or "mm:ss.sss" clock reading to seconds."""
    seconds = 0.0
    for part in text.split(":"):
        seconds = seconds * 60 + float(part)
    return seconds


def read_run(path):
    """Read one source .txt and return its header fields and data as a dict.

    Keys: name (first header line), load_scale, disp_scale, area (A0), gage
    (L0), iteration, clock_start, clock_end, and data, an (N, 3) array of time
    (s from the first row), load (kN) and displacement (mm). Checks that the
    load and displacement columns sit where SRC_LOAD and SRC_DISP expect them.
    """
    lines = path.read_text(encoding=SOURCE_ENCODING).splitlines()
    end = next((i for i, line in enumerate(lines) if line.startswith(HEADER_END)), None)
    if end is None:
        raise ValueError(f"{path.name} 里没找到“{HEADER_END}”行")
    header = lines[:end]

    names = header[1].split("\t")
    if not (len(names) == SRC_NUM_FIELDS
            and names[SRC_LOAD].startswith(SRC_LOAD_NAME)
            and names[SRC_DISP].startswith(SRC_DISP_NAME)):
        raise ValueError(f"{path.name} 的列名是 {names}，与预期的列顺序不符")
    load_scale, disp_scale = tagged_values(header, SCALE_TAG, path)
    area, gage = tagged_values(header, GEOMETRY_TAG, path)

    rows = [line.split("\t") for line in lines[end + 1:] if line.strip()]
    bad = [i for i, row in enumerate(rows) if len(row) != SRC_NUM_FIELDS]
    if bad:
        raise ValueError(f"{path.name} 数据区第 {bad[0] + 1} 行不是 {SRC_NUM_FIELDS} 列")
    clock = np.array([clock_to_seconds(row[SRC_CLOCK]) for row in rows])
    data = np.column_stack([
        clock - clock[0],
        [float(row[SRC_LOAD]) for row in rows],
        [float(row[SRC_DISP]) for row in rows],
    ])
    return {"name": header[0].strip(),
            "load_scale": load_scale, "disp_scale": disp_scale,
            "area": area, "gage": gage,
            "iteration": np.array([int(row[SRC_ITER]) for row in rows]),
            "clock_start": rows[0][SRC_CLOCK], "clock_end": rows[-1][SRC_CLOCK],
            "data": data}


def derive(run):
    """Return (strain, stress, load zero, displacement zero) for one run.

    Strain (%) = (D - D0) / L0 * 100 and stress (MPa) = (F - F0) / A0 * 1000,
    with D0 and F0 the first-row readings; F0 is 0 when ZERO_LOAD is off.
    """
    load, disp = run["data"][:, COL_LOAD], run["data"][:, COL_DISP]
    disp_zero = disp[0]
    load_zero = load[0] if ZERO_LOAD else 0.0
    strain = (disp - disp_zero) / run["gage"] * 100
    stress = (load - load_zero) / run["area"] * 1000
    return strain, stress, load_zero, disp_zero


def fracture_row(load):
    """Return (last row before fracture, E8 clause), or (None, None) without a fracture.

    load is the zeroed load. Searching from the maximum load on, the first
    one-row decrease larger than FRACTURE_DROP_FRAC * maximum is the sudden drop
    of 7.11.3.3, and the row before it is returned. Failing that, the row before
    the first one below FRACTURE_FORCE_FRAC * maximum is returned (7.11.3.4).
    """
    peak = int(np.argmax(load))
    drops = np.flatnonzero(-np.diff(load[peak:]) > FRACTURE_DROP_FRAC * load[peak])
    if len(drops):
        return peak + int(drops[0]), "7.11.3.3"
    low = np.flatnonzero(load[peak:] < FRACTURE_FORCE_FRAC * load[peak])
    if len(low):
        return peak + int(low[0]) - 1, "7.11.3.4"
    return None, None


def fracture_index(load):
    """Return the row of the fracture point of a run to fracture.

    load is the zeroed load or the stress. Returns the row fracture_row() finds,
    or the last row when the record has no drop left, as in a .dat file that
    this script already ended at the fracture point.
    """
    last, _ = fracture_row(load)
    return len(load) - 1 if last is None else last


def fracture_lines(run, load_zero, last, clause):
    """Return the header lines that describe the post-fracture trimming of one run.

    For a trimmed run they name the clause, the last kept row and the number of
    dropped rows, and give the mean recorded load of the dropped rows whose
    zeroed load is below FRACTURE_FORCE_FRAC * maximum (the specimen is broken
    there) next to the zero F0, as a check of the load zero.
    """
    if not TRIM_AFTER_FRACTURE:
        return ["Fracture: not trimmed (TRIM_AFTER_FRACTURE = False); all rows kept"]
    if last is None:
        return ["Fracture: none (no sudden load drop, load never below "
                f"{FRACTURE_FORCE_FRAC:g} * max); all rows kept"]
    load = run["data"][:, COL_LOAD]
    dropped = len(load) - last - 1
    broken = load[last + 1:]
    broken = broken[broken - load_zero < FRACTURE_FORCE_FRAC * (load.max() - load_zero)]
    return [
        f"Fracture: ASTM E8/E8M-21 {clause}; kept up to Itteration {run['iteration'][last]}, "
        f"{dropped} later rows dropped",
        f"  (sudden drop = one-row load decrease > {FRACTURE_DROP_FRAC:g} * max load; "
        f"else load < {FRACTURE_FORCE_FRAC:g} * max load)",
        f"  Zero check: {len(broken)} dropped rows after the break read {broken.mean():.6f} kN "
        f"on average; F0 = {load_zero:.6f} kN",
    ]


def sanity_check(run_name, run, strain, stress):
    """Print one summary line for a run and warn about anything suspicious.

    Checks that the iteration numbers count 1, 2, 3, ... and that time increases
    strictly. Warns only; the data is never modified.
    """
    time = run["data"][:, COL_TIME]
    peak = stress.argmax()
    print(f"  {run_name}: {len(time)} rows, {time[-1]:.1f} s, peak {stress[peak]:.1f} MPa "
          f"at {strain[peak]:.3f} %, source ends at {strain[-1]:.3f} %")
    if not np.array_equal(run["iteration"], np.arange(1, len(time) + 1)):
        print("    警告：Itteration 列不是从 1 起逐行加 1，可能有缺行")
    if np.diff(time).min() <= 0:
        print("    警告：时间不是严格递增")


def build_header(run_name, source, run, material, load_zero, disp_zero, trim_lines):
    """Build the ASCII "#" header lines for one .dat file.

    Records the run identity, material, source file, scale factors, specimen
    geometry, zero point and the post-fracture trimming (trim_lines), then one
    line per output column.
    """
    load_zero_text = (f"load {load_zero:.6f} kN" if ZERO_LOAD
                      else "load not zeroed (ZERO_LOAD = False)")
    notes = {
        COL_TIME: "clock time minus that of the first row",
        COL_LOAD: "as recorded",
        COL_DISP: "as recorded",
        COL_STRAIN: "(Displacement - D0) / L0 * 100",
        COL_STRESS: "(Load - F0) / A0 * 1000",
    }
    lines = [
        f"Run {run_name} ({run['name']}), metal tensile test, MSE 2010 exp_4",
        f"Material: {material}  (from {MATERIAL_LIST.name})",
        f"Source: {source}, clock {run['clock_start']} - {run['clock_end']}, "
        f"{len(run['data'])} source rows",
        f"Scale factors: load {run['load_scale']:g} kN/V, "
        f"displacement {run['disp_scale']:g} mm/V",
        f"Specimen: A0 = {run['area']:g} mm^2, L0 = {run['gage']:g} mm (gage length)",
        f"Zero: first row, displacement D0 = {disp_zero:.6f} mm, {load_zero_text}"
        + (" = F0" if ZERO_LOAD else ""),
        *trim_lines,
        "",
    ]
    lines += [f"col {col}: {label}   - {notes[col]}" for col, label in enumerate(OUTPUT_LABELS)]
    return lines


def write_dat(path, data, header_lines):
    """Write one ASCII .dat: "#" header lines, then the data as text.

    Opening with encoding="ascii" makes Python raise on any non-ASCII character
    instead of writing a file np.loadtxt cannot read back under the system
    codepage.
    """
    with open(path, "w", encoding=OUTPUT_ENCODING, newline="\n") as fh:
        for line in header_lines:
            fh.write(f"# {line}\n".replace(" \n", "\n"))
        for row in data:
            fh.write(COLUMN_SEP.join(FLOAT_FMT % value for value in row) + "\n")


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    materials = read_material_list(MATERIAL_LIST)
    for run_name, source in RUNS.items():
        run = read_run(DATA_DIR / source)
        strain, stress, load_zero, disp_zero = derive(run)
        sanity_check(run_name, run, strain, stress)

        # Rows 0..last are written; last is None when every row is kept.
        last, clause = (fracture_row(run["data"][:, COL_LOAD] - load_zero)
                        if TRIM_AFTER_FRACTURE else (None, None))
        table = np.column_stack([run["data"], strain, stress])
        if last is not None:
            table = table[:last + 1]
            print(f"    fracture ({clause}): kept up to Itteration {run['iteration'][last]} "
                  f"at {strain[last]:.3f} %, {stress[last]:.1f} MPa; "
                  f"{len(strain) - last - 1} later rows dropped")

        sample = int(run_name.split("-")[0])
        if sample not in materials:
            print(f"    警告：{MATERIAL_LIST.name} 里没有样品 {sample} 的材料")
        material = materials.get(sample, "?")

        out_path = OUTPUT_DIR / OUTPUT_NAME_FMT.format(run=run_name)
        trim = fracture_lines(run, load_zero, last, clause)
        header = build_header(run_name, source, run, material, load_zero, disp_zero, trim)
        write_dat(out_path, table, header)
        print(f"Wrote {out_path.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
