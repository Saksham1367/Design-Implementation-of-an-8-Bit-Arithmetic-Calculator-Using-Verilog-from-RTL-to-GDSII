"""
run_sim.py -- one-command entry point for the cocotb regression.

Usage
-----
    python tb/run_sim.py                  # standard regression (~seconds)
    python tb/run_sim.py --exhaustive     # full 4 x 65536 operand sweep
    python tb/run_sim.py --iterations 5000
    python tb/run_sim.py --waves          # also dump a VCD for GTKWave
    python tb/run_sim.py --netlist        # gate-level sim of the synth netlist

Uses cocotb's Python runner API so no Makefile / MSYS environment is
needed on Windows. Icarus Verilog is located automatically from the
usual install paths if it is not already on PATH.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RTL = REPO / "rtl"
SIM = REPO / "sim"

# Every RTL source, leaves first so the elaboration order is obvious.
SOURCES = [
    RTL / "full_adder.v",
    RTL / "full_subtractor.v",
    RTL / "ripple_carry_adder.v",
    RTL / "ripple_borrow_subtractor.v",
    RTL / "array_multiplier.v",
    RTL / "restoring_divider.v",
    RTL / "calculator_top.v",
]

# Places Icarus commonly lives on Windows, checked only if it is not on PATH.
ICARUS_HINTS = [
    r"C:\iverilog\bin",
    r"C:\oss-cad-suite\bin",
    r"C:\msys64\mingw64\bin",
    r"C:\Program Files\iverilog\bin",
]


def ensure_icarus_on_path():
    if shutil.which("iverilog"):
        return
    for hint in ICARUS_HINTS:
        if (Path(hint) / "iverilog.exe").exists() or (Path(hint) / "iverilog").exists():
            os.environ["PATH"] = hint + os.pathsep + os.environ["PATH"]
            return
    sys.exit(
        "ERROR: iverilog not found on PATH.\n"
        "Install Icarus Verilog or add its bin directory to PATH."
    )


def find_yosys_simcells():
    """Locate Yosys's simcells.v, the behavioural models for its generic cells."""
    candidates = [
        Path(r"C:\oss-cad-suite\share\yosys\simcells.v"),
        Path(r"C:\msys64\mingw64\share\yosys\simcells.v"),
    ]
    yosys = shutil.which("yosys")
    if yosys:
        candidates.insert(0, Path(yosys).parent.parent / "share" / "yosys" / "simcells.v")
    for c in candidates:
        if c.exists():
            return c
    sys.exit("ERROR: yosys simcells.v not found; cannot run gate-level sim.")


def main():
    ap = argparse.ArgumentParser(description="Run the calculator regression.")
    ap.add_argument("--exhaustive", action="store_true",
                    help="run the full 4 x 65536 operand sweep (slow)")
    ap.add_argument("--iterations", type=int, default=1500,
                    help="constrained-random transaction count")
    ap.add_argument("--seed", type=int, default=20260831,
                    help="random seed, for reproducible regressions")
    ap.add_argument("--waves", action="store_true",
                    help="dump a VCD to sim/ for GTKWave")
    ap.add_argument("--test", default=None,
                    help="run only the named test, e.g. test_directed_corners")
    ap.add_argument("--netlist", action="store_true",
                    help="simulate synth/calculator_top_netlist.v instead of "
                         "the RTL (post-synthesis gate-level verification)")
    args = ap.parse_args()

    ensure_icarus_on_path()
    SIM.mkdir(exist_ok=True)

    from cocotb_tools.runner import get_runner

    os.environ["RANDOM_ITERATIONS"] = str(args.iterations)
    os.environ["RANDOM_SEED"] = str(args.seed)
    os.environ["EXHAUSTIVE"] = "1" if args.exhaustive else "0"

    sources = SOURCES
    if args.netlist:
        netlist = REPO / "synth" / "calculator_top_netlist.v"
        if not netlist.exists():
            sys.exit("ERROR: {} not found. Run synth/run_synth.py first.".format(
                netlist))
        # Yosys generic cells ($_AND_, $_SDFFE_*, ...) need its simulation
        # model library to be simulatable by Icarus.
        simcells = find_yosys_simcells()
        sources = [simcells, netlist]
        print("Gate-level mode: simulating {}".format(netlist.name))

    runner = get_runner("icarus")
    runner.build(
        verilog_sources=[str(p) for p in sources],
        hdl_toplevel="calculator_top",
        build_dir=str(SIM / "build"),
        always=True,
        waves=args.waves,
        timescale=("1ns", "1ps"),
    )
    results = runner.test(
        hdl_toplevel="calculator_top",
        test_module="test_calculator",
        test_dir=str(Path(__file__).parent),
        build_dir=str(SIM / "build"),
        results_xml=str(SIM / "results.xml"),
        waves=args.waves,
        testcase=args.test,
    )
    print("\nJUnit results written to: {}".format(results))


if __name__ == "__main__":
    main()
