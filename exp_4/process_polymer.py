"""Convert the polymer tensile-test exports in polymer/ into ASCII .dat files.

The source files have the format of the metal runs; process_metal.read_run()
reads them and process_metal.write_dat() writes the output. Each output .dat
holds the recorded channels and the engineering strain and stress of one run,
from the first row to the fracture point:
    strain (%)   = (D - D0) / L0 * 100     D0: displacement of the first row
    stress (MPa) = (F - Fz) / A0 * 1000    Fz: load zero (LOAD_ZERO)

Load zero. Fz is the load the cell reads after the specimen has broken: the
median of the rows after the final break, leaving out the first ZERO_SKIP_ROWS.
The first-row load F0 and the stress it gives, (F0 - Fz) / A0, go into the
header. LOAD_ZERO = "first_row" subtracts F0 instead, as process_metal does.

Fracture point. With the load zeroed at Fz, the broken state is the final
stretch of rows below FRACTURE_FORCE_FRAC times the maximum load. The last
loaded row is the row before that stretch, moved back over each one-row drop
larger than FRACTURE_DROP_REL times the load the drop starts from; its stress
is the stress at break. The fracture point is the first row after it whose
load is back to zero, at or below ZERO_RETURN_FRAC times the maximum load; the
output ends there, and its strain is the strain at fracture.

Displacement. The channel stops at its upper limit of about 10 V.
saturation_start() finds the rows at that limit before the fracture point;
their strain is a lower bound, and the header names them.
"""

import re
from pathlib import Path

import numpy as np

import process_metal

# =====================================================================
#                           GLOBAL SETTINGS
# =====================================================================
# Paths are anchored on this file, not the working directory, so the script
# runs from anywhere.

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "polymer"
OUTPUT_DIR = BASE_DIR / "processed_data" / "polymer"
OUTPUT_NAME_FMT = "{run}.dat"
FILE_ENCODING = process_metal.OUTPUT_ENCODING

# Output columns, the same as process_metal's.
COL_TIME, COL_LOAD, COL_DISP, COL_STRAIN, COL_STRESS = (
    process_metal.COL_TIME, process_metal.COL_LOAD, process_metal.COL_DISP,
    process_metal.COL_STRAIN, process_metal.COL_STRESS)

# =====================================================================
#                             FINE TUNING
# =====================================================================

# Load zero: "after_fracture" (median of the rows after the final break) or
# "first_row" (the first row). The fracture point is found with the
# after-fracture zero in both cases.
LOAD_ZERO = "after_fracture"
ZERO_SKIP_ROWS = 2        # rows right after the break left out of the median
ZERO_MIN_ROWS = 10        # fewest rows the median may use

# Fracture: the broken state is the final stretch of rows below
# FRACTURE_FORCE_FRAC * maximum load; the last loaded row is the row before it,
# moved back over one-row drops larger than FRACTURE_DROP_REL of the load they
# start from; the fracture point is the first row after the last loaded row at
# or below ZERO_RETURN_FRAC * maximum load. TRIM_AFTER_FRACTURE drops the rows
# after the fracture point.
TRIM_AFTER_FRACTURE = True
FRACTURE_FORCE_FRAC = 0.10
FRACTURE_DROP_REL = 0.30
ZERO_RETURN_FRAC = 0.01

# Saturation: the final rows of the kept record whose displacement stays within
# DISP_NOISE (mm) of the last value, when that value is at or above DISP_LIMIT_V
# volts on the displacement scale.
DISP_LIMIT_V = 9.9
DISP_NOISE = 0.01

# Rows whose displacement differs from D0 by more than MOVE_THRESHOLD (mm) are
# moving; crosshead_speed() fits them.
MOVE_THRESHOLD = 0.05

# =====================================================================
#                              RUN LIST
# =====================================================================
# Run -> source file under DATA_DIR, material and nominal crosshead speed in
# mm/min (from the file name; LDPE_Quenched.txt names none, 50 is its measured
# speed). The run names are the sample labels of exp_4_Data.xlsx; the A0 and L0
# in each DAQ header match that row (calc_elongation_polymer.py checks them).

RUNS = {
    "LDPE-1": {"source": "LDPE_1_50mmps.txt", "material": "LDPE, not quenched", "speed": 50},
    "LDPE-2": {"source": "LDPE_Quenched.txt", "material": "LDPE, quenched", "speed": 50},
    "HDPE-1": {"source": "HDPE_1_50mmps.txt", "material": "HDPE, not quenched", "speed": 50},
    "HDPE-2": {"source": "HDPE_2_5mmps.txt", "material": "HDPE, not quenched", "speed": 5},
    "HDPE-3": {"source": "HDPE_3_500mmps.txt", "material": "HDPE, not quenched", "speed": 500},
    "HDPE-4": {"source": "HDPE_Quenched_50mmps.txt", "material": "HDPE, quenched", "speed": 50},
}

# =====================================================================
#                              FUNCTIONS
# =====================================================================


def final_stretch_start(flags):
    """Return the first row of the run of True values that ends flags, or len(flags) without one."""
    k = len(flags)
    while k > 0 and flags[k - 1]:
        k -= 1
    return k


def zero_rows(load):
    """Return the slice of rows after the final break that sets the load zero.

    The final break is located on the raw load with a provisional zero, the
    median of the last ZERO_MIN_ROWS rows: the rows at the end of the record
    whose load is less than FRACTURE_FORCE_FRAC of the way from that zero to
    the maximum. The slice leaves out the first ZERO_SKIP_ROWS of them.
    """
    provisional = np.median(load[-ZERO_MIN_ROWS:])
    below = load - provisional < FRACTURE_FORCE_FRAC * (load.max() - provisional)
    start = final_stretch_start(below) + ZERO_SKIP_ROWS
    if len(load) - start < ZERO_MIN_ROWS:
        raise ValueError(f"断裂后只有 {len(load) - start} 行可用来定载荷零点，"
                         f"少于 ZERO_MIN_ROWS = {ZERO_MIN_ROWS}；可改用 LOAD_ZERO = \"first_row\"")
    return slice(start, len(load))


def last_loaded_row(load):
    """Return the last loaded row, the row before the load drops at the final break, or None without a break.

    load is the load zeroed after fracture, or the stress. The broken state is
    the final stretch of rows below FRACTURE_FORCE_FRAC * maximum; the row
    before it is moved back over each one-row drop larger than
    FRACTURE_DROP_REL times the load the drop starts from.
    """
    k = final_stretch_start(load < FRACTURE_FORCE_FRAC * load.max())
    if k in (0, len(load)):
        return None
    last = k - 1
    while last > 0 and load[last - 1] - load[last] > FRACTURE_DROP_REL * load[last - 1]:
        last -= 1
    return last


def fracture_row(load):
    """Return the fracture point, the first row after the last loaded row whose load is back to zero, or None.

    load is the load zeroed after fracture, or the stress. Back to zero is at or
    below ZERO_RETURN_FRAC * maximum.
    """
    last = last_loaded_row(load)
    if last is None:
        return None
    back = np.flatnonzero(load[last + 1:] <= ZERO_RETURN_FRAC * load.max())
    return last + 1 + int(back[0]) if len(back) else None


def fracture_index(load):
    """Return the fracture point of a run, or its last row when none is found.

    A .dat file written by this script ends at its fracture point, so this
    returns its last row.
    """
    row = fracture_row(load)
    return len(load) - 1 if row is None else row


def last_loaded_index(stress):
    """Return the last loaded row of a .dat file written by this script, or its last row when none is found.

    The stress is taken relative to that of the last row, the fracture point,
    where the load is back to zero.
    """
    row = last_loaded_row(stress - stress[-1])
    return len(stress) - 1 if row is None else row


def saturation_start(disp, disp_scale):
    """Return the first row of the saturated displacement at the end of disp, or None.

    The saturated rows are the final stretch that stays within DISP_NOISE of
    the last value, when that value is at or above DISP_LIMIT_V volts.
    """
    if disp[-1] / disp_scale < DISP_LIMIT_V:
        return None
    return final_stretch_start(np.abs(disp - disp[-1]) <= DISP_NOISE)


def corrected_strain(curve):
    """Return (strain, first saturated row or None) of a curve read by read_dat().

    The rows from saturation_start() on get the strain of the last unsaturated
    row plus the crosshead speed (crosshead_speed() over the rows before them)
    times the time since that row, divided by L0. Without saturation the strain
    is returned unchanged.
    """
    strain = curve["strain"].copy()
    sat = saturation_start(curve["disp"], curve["disp_scale"])
    if sat is not None:
        speed, _ = crosshead_speed(curve["time"], curve["disp"], sat)
        ref = sat - 1
        strain[sat:] = (strain[ref]
                        + speed * (curve["time"][sat:] - curve["time"][ref]) / curve["gage"] * 100)
    return strain, sat


def crosshead_speed(time, disp, stop):
    """Return (speed in mm/s, first moving row): least-squares slope of displacement on time.

    The fit runs from the first row whose displacement differs from the first
    row's by more than MOVE_THRESHOLD up to, not including, row stop.
    """
    start = int(np.argmax(np.abs(disp - disp[0]) > MOVE_THRESHOLD))
    return np.polyfit(time[start:stop], disp[start:stop], 1)[0], start


def process_run(run):
    """Return a dict with the zeroed, trimmed table of one run and the values its header records.

    run is the dict from process_metal.read_run(). Keys: table (rows 0..last,
    columns as in process_metal.OUTPUT_LABELS), last (fracture point, None when
    nothing is trimmed), fracture (fracture point or None), last_loaded (last
    loaded row or None), zero_slice, load_zero, load_zero_sd, first_load,
    disp_zero, saturation (first saturated row or None), speed (mm/min),
    moving_start.
    """
    if LOAD_ZERO not in ("after_fracture", "first_row"):
        raise ValueError(f"LOAD_ZERO 只能是 \"after_fracture\" 或 \"first_row\"，现在是 {LOAD_ZERO!r}")
    time, load, disp = run["data"].T
    zs = zero_rows(load)
    after = np.median(load[zs])
    loaded = last_loaded_row(load - after)
    fracture = fracture_row(load - after)
    last = fracture if TRIM_AFTER_FRACTURE else None
    load_zero = after if LOAD_ZERO == "after_fracture" else load[0]

    strain = (disp - disp[0]) / run["gage"] * 100
    stress = (load - load_zero) / run["area"] * 1000
    table = np.column_stack([run["data"], strain, stress])
    end = len(table) if last is None else last + 1
    table = table[:end]

    sat = saturation_start(table[:, COL_DISP], run["disp_scale"])
    stop = sat if sat is not None else end
    speed, moving = crosshead_speed(table[:, COL_TIME], table[:, COL_DISP], stop)
    return {"table": table, "last": last, "fracture": fracture, "last_loaded": loaded, "zero_slice": zs,
            "load_zero": load_zero, "after_zero": after, "after_zero_sd": np.std(load[zs]),
            "first_load": load[0], "disp_zero": disp[0], "saturation": sat,
            "speed": speed * 60, "moving_start": moving, "fit_stop": stop}


def build_header(run_name, spec, run, res):
    """Build the ASCII "#" header lines of one .dat file."""
    it = run["iteration"]
    zs, last, sat = res["zero_slice"], res["last"], res["saturation"]
    if LOAD_ZERO == "after_fracture":
        zero_text = (f"load Fz = {res['load_zero']:.6f} kN = median of the {zs.stop - zs.start} rows "
                     f"after the break, Itteration {it[zs.start]}-{it[zs.stop - 1]} "
                     f"(sd {res['after_zero_sd']:.6f} kN)")
    else:
        zero_text = (f"load Fz = first row = {res['load_zero']:.6f} kN (LOAD_ZERO = \"first_row\"); "
                     f"after the break the load reads {res['after_zero']:.6f} kN")
    preload = (res["first_load"] - res["load_zero"]) / run["area"] * 1000
    lines = [
        f"Run {run_name} ({run['name']}), polymer tensile test, MSE 2010 exp_4",
        f"Material: {spec['material']}",
        f"Source: {spec['source']}, clock {run['clock_start']} - {run['clock_end']}, "
        f"{len(run['data'])} source rows",
        f"Scale factors: load {run['load_scale']:g} kN/V, displacement {run['disp_scale']:g} mm/V",
        f"Specimen: A0 = {run['area']:g} mm^2, L0 = {run['gage']:g} mm (gage length)",
        f"Crosshead speed: nominal {spec['speed']:g} mm/min (file name); measured "
        f"{res['speed']:.2f} mm/min (least squares of D on t, Itteration "
        f"{it[res['moving_start']]}-{it[res['fit_stop'] - 1]})",
        f"Zero: displacement D0 = first row = {res['disp_zero']:.6f} mm; {zero_text}",
        f"  First-row load F0 = {res['first_load']:.6f} kN, (F0 - Fz) / A0 = {preload:.3f} MPa",
    ]
    fracture, loaded = res["fracture"], res["last_loaded"]
    if fracture is None:
        lines.append("Fracture point: none found (no break, or the load is not back to zero after it); "
                     "all rows kept")
    else:
        kept = (f"{len(it) - last - 1} later rows dropped" if last is not None
                else "all rows kept (TRIM_AFTER_FRACTURE = False)")
        lines += [
            f"Fracture point: Itteration {it[fracture]}, where the load is back to zero "
            f"(at or below {ZERO_RETURN_FRAC:g} * max load); {kept}",
            f"  Last loaded row: Itteration {it[loaded]}, the row before the load drops at the break; "
            "its stress is the stress at break",
            f"  (load zeroed after the break; broken state = final rows below {FRACTURE_FORCE_FRAC:g} * max "
            "load; the last loaded row is the row before it,",
            f"  moved back over one-row drops > {FRACTURE_DROP_REL:g} of the load they start from)",
        ]
    if sat is None:
        lines.append("Displacement saturation: none")
    else:
        disp = res["table"][:, COL_DISP]
        lines += [
            f"Displacement saturation: from Itteration {it[sat]} to the fracture point the displacement "
            f"stays at {disp[-1]:.3f} mm",
            f"  ({disp[-1] / run['disp_scale']:.3f} V, the upper limit of the channel) while the load keeps "
            "changing; the strain of these rows is a lower bound",
        ]
    notes = {
        COL_TIME: "clock time minus that of the first row",
        COL_LOAD: "as recorded",
        COL_DISP: "as recorded",
        COL_STRAIN: "(Displacement - D0) / L0 * 100",
        COL_STRESS: "(Load - Fz) / A0 * 1000",
    }
    lines.append("")
    lines += [f"col {col}: {label}   - {notes[col]}"
              for col, label in enumerate(process_metal.OUTPUT_LABELS)]
    return lines


def read_dat(run_name):
    """Return a dict with the columns and header values of one .dat file written by this script.

    Keys: time, load, disp, strain, stress (arrays); material; area (A0, mm^2);
    gage (L0, mm); disp_scale (mm/V).
    """
    path = OUTPUT_DIR / OUTPUT_NAME_FMT.format(run=run_name)
    data = np.loadtxt(path, comments="#")
    out = {"time": data[:, COL_TIME], "load": data[:, COL_LOAD], "disp": data[:, COL_DISP],
           "strain": data[:, COL_STRAIN], "stress": data[:, COL_STRESS]}
    patterns = {"material": r"# Material: (.+)$",
                "area": r"A0 = ([0-9.]+) mm\^2",
                "gage": r"L0 = ([0-9.]+) mm",
                "disp_scale": r"displacement ([0-9.]+) mm/V"}
    with open(path, encoding=FILE_ENCODING) as fh:
        header = [line.rstrip("\n") for line in fh if line.startswith("#")]
    for key, pattern in patterns.items():
        match = next((m for m in (re.search(pattern, line) for line in header) if m), None)
        if match is None:
            raise ValueError(f"{path.name} 的头部里没找到 {key}")
        out[key] = match.group(1).strip() if key == "material" else float(match.group(1))
    return out


# =====================================================================
#                             ENTRY POINT
# =====================================================================

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for run_name, spec in RUNS.items():
        run = process_metal.read_run(DATA_DIR / spec["source"])
        res = process_run(run)
        table, last = res["table"], res["last"]
        strain, stress = table[:, COL_STRAIN], table[:, COL_STRESS]
        peak = int(np.argmax(stress))
        print(f"  {run_name} ({spec['material']}, {res['speed']:.1f} mm/min): {len(run['data'])} rows, "
              f"peak {stress[peak]:.2f} MPa at {strain[peak]:.1f} %; zero Fz {res['load_zero']:.4f} kN, "
              f"first row {(res['first_load'] - res['load_zero']) / run['area'] * 1000:+.2f} MPa")
        loaded = res["last_loaded"]
        if loaded is not None:
            print(f"    last loaded row: Itteration {run['iteration'][loaded]} at {strain[loaded]:.2f} %, "
                  f"{stress[loaded]:.2f} MPa (stress at break)")
        if last is not None:
            print(f"    fracture point (load back to zero): kept up to Itteration {run['iteration'][last]} at "
                  f"{strain[-1]:.2f} %, {stress[-1]:.2f} MPa; {len(run['data']) - last - 1} later rows dropped")
        if res["saturation"] is not None:
            print(f"    displacement saturated from Itteration {run['iteration'][res['saturation']]} "
                  f"({table[-1, COL_DISP]:.3f} mm)")
        if not np.array_equal(run["iteration"], np.arange(1, len(run["iteration"]) + 1)):
            print("    警告：Itteration 列不是从 1 起逐行加 1，可能有缺行")
        out_path = OUTPUT_DIR / OUTPUT_NAME_FMT.format(run=run_name)
        process_metal.write_dat(out_path, table, build_header(run_name, spec, run, res))
        print(f"Wrote {out_path.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
