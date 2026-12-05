"""
run_synth.py -- logic synthesis + gate-level equivalence sanity run.

Two things happen here:

 1. Yosys synthesises the RTL down to a generic gate netlist and reports
    the cell counts / register counts that go into the project report.
 2. The netlist is written to synth/calculator_top_netlist.v so it can be
    re-simulated against the same cocotb regression (gate-level sim),
    proving synthesis did not change behaviour.

Usage
-----
    python synth/run_synth.py
    python synth/run_synth.py --liberty <path/to/sky130.lib>   # ASIC mapping
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RTL = REPO / "rtl"
SYNTH = REPO / "synth"

SOURCES = [
    "full_adder.v",
    "full_subtractor.v",
    "ripple_carry_adder.v",
    "ripple_borrow_subtractor.v",
    "array_multiplier.v",
    "restoring_divider.v",
    "calculator_top.v",
]

# oss-cad-suite ships its DLLs in lib/, which must also be on PATH on Windows.
YOSYS_HINTS = [
    (r"C:\oss-cad-suite\bin", r"C:\oss-cad-suite\lib"),
    (r"C:\msys64\mingw64\bin", None),
]


def find_yosys():
    exe = shutil.which("yosys")
    if exe:
        return exe
    for bindir, libdir in YOSYS_HINTS:
        cand = Path(bindir) / "yosys.exe"
        if not cand.exists():
            cand = Path(bindir) / "yosys"
        if cand.exists():
            extra = [bindir] + ([libdir] if libdir else [])
            os.environ["PATH"] = os.pathsep.join(extra) + os.pathsep + os.environ["PATH"]
            return str(cand)
    sys.exit("ERROR: yosys not found. Install oss-cad-suite or add yosys to PATH.")


def build_script(liberty):
    """
    Build a Yosys script using paths relative to the repo root.

    Yosys is invoked with cwd = repo root so that no absolute path (which
    on Windows may contain spaces and parentheses that Yosys's command
    parser mishandles) ever appears in the script.
    """
    lib = Path(liberty).as_posix() if liberty else None

    lines = ["read_verilog rtl/{}".format(s) for s in SOURCES]
    lines += [
        "hierarchy -top calculator_top -check",
        "synth -top calculator_top",
    ]
    if lib:
        lines += [
            "dfflibmap -liberty {}".format(lib),
            "abc -liberty {}".format(lib),
            "opt_clean -purge",
        ]
    lines += [
        "flatten",
        "opt_clean -purge",
        "stat" + (" -liberty {}".format(lib) if lib else ""),
        "write_verilog -noattr synth/calculator_top_netlist.v",
    ]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--liberty", default=None,
                    help="Liberty .lib to map to (e.g. the sky130 HD library)")
    args = ap.parse_args()

    yosys = find_yosys()
    SYNTH.mkdir(exist_ok=True)
    log_path = SYNTH / "synth.log"

    script_path = SYNTH / "synth.ys"
    script_path.write_text(build_script(args.liberty), encoding="utf-8")

    # cwd = repo root so every path in the script stays relative.
    proc = subprocess.run([yosys, "-s", "synth/synth.ys"],
                          cwd=str(REPO), capture_output=True, text=True)
    log_path.write_text(proc.stdout + proc.stderr, encoding="utf-8")

    if proc.returncode != 0:
        print(proc.stdout[-4000:])
        print(proc.stderr[-4000:])
        sys.exit("Synthesis FAILED. Full log: {}".format(log_path))

    # ---- Pull the headline numbers out of the final stat block ----------
    text = proc.stdout
    blocks = text.split("=== calculator_top ===")
    final = blocks[-1] if len(blocks) > 1 else text

    cells = re.search(r"^\s+(\d+)\s+cells\s*$", final, re.M)
    wires = re.search(r"^\s+(\d+)\s+wires\s*$", final, re.M)
    area = re.search(r"Chip area for module .*?:\s*([\d.]+)", final)
    ffs = sum(int(m) for m in re.findall(r"^\s+(\d+)\s+\$?_?[A-Za-z]*[Dd][Ff][Ff]\w*",
                                         final, re.M))

    print("=" * 60)
    print(" SYNTHESIS SUMMARY -- calculator_top (flattened)")
    print("=" * 60)
    if cells:
        print("  Total cells      : {}".format(cells.group(1)))
    if ffs:
        print("  Flip-flops       : {}".format(ffs))
    if wires:
        print("  Wires            : {}".format(wires.group(1)))
    if area:
        print("  Chip area        : {} um^2".format(area.group(1)))
    print("  Netlist          : {}".format(SYNTH / "calculator_top_netlist.v"))
    print("  Full log         : {}".format(log_path))
    print("=" * 60)


if __name__ == "__main__":
    main()
