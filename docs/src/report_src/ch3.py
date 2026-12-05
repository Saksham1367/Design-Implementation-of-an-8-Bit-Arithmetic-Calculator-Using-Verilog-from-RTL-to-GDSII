# -*- coding: utf-8 -*-
"""Chapter 3 - Results and Discussion."""

import facts as F

XSIM_LOG = """======================================================
  8-BIT ARITHMETIC CALCULATOR - TESTBENCH
======================================================

------------------------------------------------------
 PHASE 1 : DEMONSTRATION
------------------------------------------------------
 ADDITION
  t=60 ns  |   25  +   17  =     42      | carry=0 zero=0
  t=110 ns |  200  +  100  =    300      | carry=1 zero=0
 SUBTRACTION
  t=160 ns |   90  -   35  =     55      | borrow=0 zero=0
  t=210 ns |   20  -   50  =    226      | borrow=1 zero=0
 MULTIPLICATION
  t=260 ns |   12  x   12  =    144      | zero=0
  t=310 ns |  255  x  255  =  65025      | zero=0
 DIVISION
  t=460 ns |  144  /   12  =   12 rem   0    | div_zero=0
  t=610 ns |  100  /    7  =   14 rem   2    | div_zero=0
  t=680 ns |   50  /    0  =  DIVIDE BY ZERO  | div_zero=1

------------------------------------------------------
 PHASE 2 : SELF-CHECKING REGRESSION
------------------------------------------------------
 Directed corner cases complete : 28 passed, 0 failed
 Randomised stimulus complete.

======================================================
  RESULTS : 230 passed, 0 failed, 230 total
  OVERALL : ***** ALL TESTS PASSED *****
======================================================"""

UTIL_ROWS = [[n, "{:,}".format(u), "{:,}".format(a), "%.2f %%" % p]
             for n, u, a, p in F.UTIL]
UTIL_ROWS.append(["BUFG", str(F.BUFG_USED), str(F.BUFG_AVAIL), "3.13 %"])
UTIL_ROWS.append(["DSP", str(F.DSP_USED), "90", "0.00 %"])
UTIL_ROWS.append(["Block RAM", str(F.BRAM_USED), "50", "0.00 %"])

TIMING_ROWS = [
    ["Worst Negative Slack (WNS)", "+%.3f ns" % F.WNS, "Setup met with margin"],
    ["Total Negative Slack (TNS)", "%.3f ns" % F.TNS, "No path fails setup"],
    ["Failing endpoints (setup)", "%d of %d" % (F.FAILING_ENDPOINTS, F.SETUP_ENDPOINTS), "—"],
    ["Worst Hold Slack (WHS)", "+%.3f ns" % F.WHS, "Hold met"],
    ["Total Hold Slack (THS)", "%.3f ns" % F.THS, "No path fails hold"],
    ["Failing endpoints (hold)", "%d of %d" % (F.FAILING_ENDPOINTS, F.HOLD_ENDPOINTS), "—"],
    ["Worst Pulse Width Slack (WPWS)", "+%.3f ns" % F.WPWS, "Clock pulses legal"],
    ["Failing endpoints (pulse width)", "%d of %d" % (F.FAILING_ENDPOINTS, F.PW_ENDPOINTS), "—"],
]

CP_ROWS = [
    ["Source register", "`%s`" % F.CP_SOURCE],
    ["Destination register", "`%s`" % F.CP_DEST],
    ["Path group", "`%s`" % F.CP_GROUP],
    ["Path type", F.CP_TYPE],
    ["Requirement", "%.3f ns" % F.CP_REQUIREMENT],
    ["Data path delay", "%.3f ns" % F.CP_DATA_DELAY],
    ["   of which logic", "%.3f ns (%.1f %%)" % (F.CP_LOGIC_DELAY, F.CP_LOGIC_PCT)],
    ["   of which routing", "%.3f ns (%.1f %%)" % (F.CP_NET_DELAY, F.CP_NET_PCT)],
    ["Logic levels", "%d (%s)" % (F.CP_LEVELS, F.CP_LEVEL_MIX)],
    ["Clock path skew", "%.3f ns" % F.CP_SKEW],
    ["Clock uncertainty", "%.3f ns" % F.CP_UNCERTAINTY],
    ["Arrival time", "%.3f ns" % F.CP_ARRIVAL],
    ["Required time", "%.3f ns" % F.CP_REQUIRED],
    ["**Slack**", "**+%.3f ns**" % F.WNS],
]

POWER_ROWS = [[n, "%.3f W" % w, "%d %%" % p] for n, w, p in F.POWER_SPLIT]

YOSYS_ROWS = [[n, "{:,}".format(c)] for n, c in F.YOSYS_MIX]

COMPARE_ROWS = [
    ["Technology", "28 nm FPGA fabric (Artix-7)", "130 nm standard cells (SKY130)"],
    ["Implementation", "%d LUTs, %d flip-flops" % (F.UTIL[0][1], F.UTIL[1][1]),
     "%d standard cells" % F.OL_CELL_COUNT],
    ["Target clock", "%d MHz" % F.CLOCK_MHZ, "%d MHz" % F.OL_CLOCK_MHZ],
    ["Worst slack", "+%.3f ns" % F.WNS, "+%.2f ns" % (F.OL_CLOCK_PERIOD_NS - F.OL_CRIT_PATH_NS)],
    ["Critical path", "%.3f ns" % F.CP_DATA_DELAY, "%.2f ns" % F.OL_CRIT_PATH_NS],
    ["Area", "Not meaningful (fixed die)", "%.4f mm²" % F.DIE_AREA_MM2],
    ["Total power", "%.3f W" % F.POWER_TOTAL_W, "%.3f mW" % F.OL_POWER_TOTAL_MW],
    ["Static share", "%d %%" % F.POWER_STATIC_PCT, "Negligible"],
]

OL_RESULT_ROWS = [
    ["Flow status", "flow completed"],
    ["Steps executed", str(F.OL_STEPS)],
    ["Total runtime", F.OL_RUNTIME],
    ["   of which routing", F.OL_ROUTED_RUNTIME],
    ["Peak memory", "%.0f MB" % F.OL_PEAK_MEM_MB],
    ["Standard cell count", "{:,}".format(F.OL_CELL_COUNT)],
    ["Die area", "%.6f mm²" % F.DIE_AREA_MM2],
    ["Core area", "%s µm²" % "{:,.0f}".format(F.CORE_AREA_UM2)],
    ["Core utilisation", "%.2f %%" % F.OL_UTIL_PCT],
    ["Cell density", "%s cells/mm²" % "{:,.0f}".format(F.OL_CELLS_PER_MM2)],
    ["Routed wirelength", "%s µm" % "{:,}".format(F.WIRE_LENGTH_UM)],
    ["Vias", "{:,}".format(F.VIA_COUNT)],
    ["GDSII file size", "%s bytes" % "{:,}".format(F.GDS_BYTES)],
]

SIGNOFF_ROWS = [
    ["Magic design rule check", "%d violations" % F.DRC_VIOLATIONS, "Clean"],
    ["Netgen layout-versus-schematic", "%d errors" % F.LVS_ERRORS, "Clean"],
    ["TritonRoute design rules", "%d violations" % F.ROUTE_VIOLATIONS, "Clean"],
    ["Shorts", "%d" % F.SHORT_VIOLATIONS, "Clean"],
    ["Setup timing (signed off)", "WNS %.1f ns" % F.OL_WNS, "Met"],
    ["Hold timing (signed off)", "no violations", "Met"],
    ["Antenna rule check", "%d pin, %d net" % (F.ANTENNA_PIN, F.ANTENNA_NET), "See discussion"],
]

FILL_ROWS = [
    ["Logic standard cells", "{:,}".format(F.OL_CELL_COUNT)],
    ["Decoupling capacitor cells", "{:,}".format(F.OL_DECAP)],
    ["Well tap cells", "{:,}".format(F.OL_WELLTAP)],
    ["Filler cells", "{:,}".format(F.OL_FILL)],
    ["**Total cells placed**", "**{:,}**".format(F.OL_TOTAL_CELLS)],
]

LAYER_ROWS = [[n, "%.2f %%" % p] for n, p in F.ROUTING_LAYERS]


def blocks():
    return [
        ("chapter", 3, "Results and Discussion"),
        ("p",
         "This chapter presents what was measured. The order follows the "
         "flow: functional simulation first, then the exhaustive regression "
         "and coverage, then synthesis, timing and power, then the physical "
         "implementation and its sign-off checks. Every figure in this "
         "chapter is a capture of the tool that produced the result, and "
         "every number quoted in the text appears in one of those figures."),

        # =============================================== 3.1 simulation ====
        ("h2", "3.1  Functional simulation"),
        ("p",
         "The Verilog testbench runs in two phases. The demonstration phase "
         "performs a readable sequence of operations and prints each one; "
         "the self-checking phase then runs directed corner cases followed "
         "by randomised stimulus and compares every result against the "
         "reference. The complete console transcript is reproduced below."),
        ("fig", "xsimcon", "C0_xsim_console.png",
         "The Vivado Simulator console at the end of the run. Both phases "
         "and the verdict are visible, ending with `$finish called at time : "
         "10470 ns`"),
        ("p",
         "The same transcript is reproduced below as text so that the "
         "individual results can be read and checked."),
        ("code", "Vivado Simulator console output", XSIM_LOG),
        ("p",
         "Several things in the transcript are worth pointing out. The "
         "addition `200 + 100 = 300` returns a value larger than eight bits "
         "with `carry=1`, confirming that the ninth bit of the sum is "
         "carried through rather than discarded. The subtraction "
         "`20 - 50 = 226` with `borrow=1` shows the wrapping behaviour "
         "together with the borrow flag that reports it: 226 is the correct "
         "eight-bit result of the underflow, and the flag tells the caller "
         "that it happened. The multiplication `255 x 255 = 65025` is the "
         "largest product the design can produce and requires all sixteen "
         "result bits. The division `100 / 7 = 14 rem 2` returns quotient "
         "and remainder together, and `50 / 0` returns the saturating "
         "convention with `div_zero=1` rather than hanging."),
        ("p",
         "Note also the timestamps. The three single-cycle operations retire "
         "50 ns apart at a 10 ns clock, that is, five clock cycles apart "
         "including the testbench's own handshake overhead. The divisions "
         "are 150 ns apart, reflecting the eight iteration cycles the "
         "divider needs, while the divide-by-zero case at `t=680 ns` comes "
         "only 70 ns after the previous one because it is answered "
         "immediately without entering the loop. The timing behaviour of the "
         "handshake is visible in the transcript alone."),
        ("p",
         "The regression phase reports **%d directed corner cases passed** "
         "and a total of **%d checks passed with %d failures**."
         % (F.XSIM_DIRECTED, F.XSIM_PASSED, F.XSIM_FAILED)),

        ("h3", "3.1.1  Waveforms"),
        ("p",
         "The waveforms below were captured in the Vivado Simulator. They "
         "show the same operations as the transcript, viewed as signals "
         "rather than as text, which makes the handshake and the multi-cycle "
         "behaviour of the divider directly visible."),
        ("fig", "wv1", "W1_wave_reset_add.png",
         "Reset release and the first operation. `rst_n` rises, `start` "
         "pulses for a single cycle, `done` returns in the same cycle and "
         "`result` shows 42 for `25 + 17`"),
        ("fig", "wv2", "W2_wave_add_carry.png",
         "Addition with a carry out: `200 + 100` gives `result` = 300 with "
         "`flag_carry` asserted, so the ninth bit of the sum is carried "
         "rather than discarded"),
        ("fig", "wv3", "W3_wave_sub_borrow.png",
         "Subtraction with a borrow: `20 - 50` wraps to 226 with "
         "`flag_borrow` asserted, followed by the first multiplication"),
        ("fig", "wv4", "W4_wave_mul_full.png",
         "The complete demonstration sequence. All four operations are "
         "visible, including `255 x 255` = 65025, which needs all sixteen "
         "bits of `result`"),
        ("fig", "wv5", "W5_wave_div_multicycle.png",
         "Division is the only multi-cycle operation: `busy` stays high "
         "while the restoring loop iterates and `done` pulses only once the "
         "quotient and remainder are ready"),
        ("fig", "wv6", "W6_wave_div_zero.png",
         "Division by zero is answered immediately with `flag_div_zero` "
         "asserted and the saturating result, without entering the loop. "
         "The rapid `start` pulses that follow are the self-checking "
         "regression beginning"),
        ("p",
         "Figure [[fig:wv5]] is the one to look at most carefully, because "
         "it shows the only place in the design where behaviour spans "
         "multiple clock cycles. `busy` rises on the cycle the request is "
         "accepted and falls on the cycle `done` is asserted, which matches "
         "the %d iterations the algorithm requires for %d-bit operands. For "
         "the three single-cycle operations `busy` never rises at all, and "
         "`done` returns on the same edge the request was accepted."
         % (F.WIDTH, F.WIDTH)),
        ("p",
         "The waveforms also confirm the result encoding of Section 2.1.3 "
         "directly. In Figure [[fig:wv5]] the `div_quotient` and "
         "`div_remainder` signals, which the testbench slices out of "
         "`result` purely for readability, carry the two halves of the "
         "division answer side by side, exactly as Table [[tbl:enc]] "
         "specifies."),

        # ============================================ 3.2 exhaustive =======
        ("h2", "3.2  Exhaustive verification"),
        ("p",
         "The Python regression was run with the exhaustive sweep enabled. "
         "It executes six tests: reset behaviour, directed corner cases, "
         "invalid opcode handling, back-to-back operation issue, "
         "constrained-random stimulus, and the full operand sweep. The "
         "result is shown in Figure [[fig:exh]]."),
        ("fig", "exh", "C9_exhaustive_262144.png",
         "The complete cocotb regression: all four operations sweep every "
         "one of the %s operand pairs, %s operations in total, with "
         "`TESTS=%d PASS=%d FAIL=%d`"
         % ("{:,}".format(F.OPERAND_PAIRS), "{:,}".format(F.EXHAUSTIVE_OPS),
            F.COCOTB_TESTS, F.COCOTB_PASS, F.COCOTB_FAIL)),
        ("p",
         "Each operation reports `all %s operand pairs passed` and the sweep "
         "concludes with `EXHAUSTIVE PASS -- %s operations checked`. The "
         "summary line reads `TESTS=%d PASS=%d FAIL=%d SKIP=%d`."
         % ("{:,}".format(F.OPERAND_PAIRS).replace(",", ""),
            "{:,}".format(F.EXHAUSTIVE_OPS).replace(",", ""),
            F.COCOTB_TESTS, F.COCOTB_PASS, F.COCOTB_FAIL, F.COCOTB_SKIP)),
        ("tbl", "cocotb", "cocotb regression results",
         ["Test", "Simulated time (ns)", "Wall-clock time (s)"],
         [[n, "{:,.0f}".format(s), "%.2f" % r] for n, s, r in F.COCOTB_CASES],
         [2.6, 1.7, 1.6]),
        ("p",
         "The exhaustive test accounts for almost all of the %.0f seconds of "
         "wall-clock time, simulating %s nanoseconds of circuit operation. "
         "This is the central functional result of the project: there is no "
         "operand pair, for any of the four operations, for which the "
         "hardware disagrees with the reference model. For an 8-bit "
         "datapath that is not a sample, it is the entire input space."
         % (F.COCOTB_REAL_S, "{:,.0f}".format(F.COCOTB_SIM_NS))),

        ("h2", "3.3  Functional coverage"),
        ("p",
         "Although the exhaustive sweep makes coverage redundant for this "
         "design, the coverage model was implemented and measured, because "
         "it is the technique that would be used on a design too large to "
         "sweep. The constrained-random test reached **%d of %d bins, "
         "100 percent**."
         % (F.COVERAGE_BINS_HIT, F.COVERAGE_BINS_TOTAL)),
        ("fig", "cov", "C7_functional_coverage.png",
         "Functional coverage report: %d of %d bins hit by the "
         "constrained-random test"
         % (F.COVERAGE_BINS_HIT, F.COVERAGE_BINS_TOTAL)),
        ("p",
         "The hit counts are as interesting as the coverage figure itself. "
         "The four opcode bins are hit between 357 and 394 times each, which "
         "is the even distribution a uniform random opcode should produce. "
         "The operand bins are very uneven: `a_mid` is hit 1406 times while "
         "`a_zero` is hit 39 times and `a_max` 55 times. That is exactly "
         "what uniform random stimulus does, since only one value out of 256 "
         "is zero and only one is 255. The rarest bins are `sub_equal` at 3 "
         "hits, `div_by_zero` at 14 and `mul_by_zero` at 24."),
        ("p",
         "This illustrates why constrained-random verification needs a "
         "coverage model rather than just a large number of random cycles. "
         "Corner cases that a human would test first are the ones random "
         "stimulus reaches last. Without the coverage report there would be "
         "no way to know that `sub_equal` had been exercised only three "
         "times, and on a shorter run it might not have been exercised at "
         "all. In a design where exhaustive testing was not possible, those "
         "bins would need directed tests or biased constraints."),
        ("tbl", "cov", "Functional coverage bins and hit counts",
         ["Bin", "Hits", "Bin", "Hits"],
         [[F.COVERAGE[i][0], F.COVERAGE[i][1],
           F.COVERAGE[i + 11][0] if i + 11 < len(F.COVERAGE) else "",
           F.COVERAGE[i + 11][1] if i + 11 < len(F.COVERAGE) else ""]
          for i in range(11)],
         [1.8, 0.8, 1.8, 0.8]),

        ("h2", "3.4  Gate-level equivalence"),
        ("p",
         "The same regression was re-run with the Yosys gate-level netlist "
         "substituted for the RTL. All six tests passed again, including the "
         "exhaustive sweep, which completed in %.1f seconds. Since the "
         "stimulus covers the entire input space, passing it on the netlist "
         "is a complete behavioural equivalence check between the RTL and "
         "the synthesised gates for this design, achieved without a formal "
         "equivalence-checking tool."
         % F.GATELEVEL_EXHAUSTIVE_S),

        # ============================================ 3.5 synthesis ========
        ("h2", "3.5  Synthesis results"),
        ("h3", "3.5.1  Resource utilisation"),
        ("p",
         "Synthesis for the %s device completed with one warning and no "
         "errors. The utilisation is given in Table [[tbl:util]] and shown "
         "in Figure [[fig:util]]."
         % F.FPGA_PART),
        ("fig", "util", "D3_utilization_report.png",
         "Post-synthesis resource utilisation reported by Vivado"),
        ("tbl", "util", "Post-synthesis resource utilisation",
         ["Resource", "Used", "Available", "Utilisation"],
         UTIL_ROWS, [1.8, 1.2, 1.4, 1.5]),
        ("p",
         "Three observations follow from this table. First, the design is "
         "very small in logic terms, occupying under one percent of the "
         "lookup tables and flip-flops on an entry-level device. Second, "
         "**no DSP blocks were used**. The multiplier was built from AND "
         "gates and full adders and was implemented as such; had it been "
         "written as `a * b`, Vivado would almost certainly have inferred a "
         "DSP48 hard macro and the LUT count would have collapsed. The zero "
         "in the DSP row is direct evidence that the structural description "
         "was respected. Third, the input/output utilisation of %.2f percent "
         "is far higher than the logic utilisation, because the design has "
         "%d ports and the package has only %d pins. A design of this shape "
         "is pad-limited rather than logic-limited, which is a common "
         "situation for small blocks."
         % (F.UTIL[2][3], F.UTIL[2][1], F.UTIL[2][2])),
        ("p",
         "Vivado also reports **%d inferred latches**. That is the result "
         "the design intends: every `always` block is clocked and every "
         "branch of every `case` statement assigns to every signal it "
         "controls, so no storage is accidentally created. An inferred latch "
         "in a synchronous design is almost always a coding mistake, and "
         "checking for it is a routine part of reviewing a synthesis report."
         % F.LATCHES),
        ("fig", "runs", "D1_design_runs.png",
         "The Vivado design runs panel after synthesis, showing %d LUTs, "
         "%d flip-flops and no DSP or block RAM usage"
         % (F.UTIL[0][1], F.UTIL[1][1])),
        ("fig", "dash", "D4_utilization_dashboard.png",
         "The post-synthesis utilisation dashboard, showing how unevenly "
         "the design loads the different resource types"),
        ("p",
         "The dashboard in Figure [[fig:dash]] makes the shape of the "
         "design obvious at a glance. Lookup tables and flip-flops sit at "
         "one percent, the global clock buffer at three percent, and "
         "input/output at %.0f percent. A bar chart of a well-balanced "
         "design would be roughly level; this one is not, and the reason is "
         "structural rather than accidental. The calculator has a very wide "
         "interface relative to the amount of logic behind it: %d ports "
         "serving under a thousand gates. If this block were to be used in "
         "practice it would almost certainly be embedded inside a larger "
         "design, where its operands would come from internal registers "
         "rather than from pins, and the input/output cost would disappear "
         "entirely."
         % (F.UTIL[2][3], F.UTIL[2][1])),
        ("h3", "3.5.2  The synthesised netlist"),
        ("p",
         "Querying the synthesised design directly gives a more detailed "
         "picture than the utilisation summary. The netlist contains %d "
         "primitives in total: %d lookup-table cells before packing, %d "
         "flip-flops, %d input/output buffers, one global clock buffer and "
         "%d others."
         % (F.PRIM_TOTAL, F.PRIM_COUNTS[0][1], F.PRIM_COUNTS[1][1],
            F.PRIM_COUNTS[2][1], F.PRIM_COUNTS[4][1])),
        ("note",
         "The %d lookup-table cells here and the %d in the utilisation "
         "report are both correct and describe different things. The "
         "utilisation report counts **slice LUTs** after the tool has packed "
         "pairs of small functions into single physical LUT6 sites; the "
         "netlist query counts **LUT cells** before that packing. The "
         "difference, %d cells, is the saving that LUT combining achieved."
         % (F.PRIM_COUNTS[0][1], F.UTIL[0][1],
            F.PRIM_COUNTS[0][1] - F.UTIL[0][1])),
        ("fig", "postsynth", "D2_post_synth_schematic.png",
         "Post-synthesis netlist schematic: %d cells, %d I/O ports and %d "
         "nets at the top level"
         % (F.TOP_LEAF_CELLS, F.UTIL[2][1], F.TOP_NETS)),

        # ==================================== 3.5.3 on the device ==========
        ("h3", "3.5.3  The design on the device"),
        ("p",
         "Utilisation tables and netlist schematics describe the design in "
         "the abstract. The device view in Figure [[fig:devview]] shows "
         "where it actually ends up. The %s part is divided into six clock "
         "regions, labelled X0Y0 to X1Y2 in the figure, and the whole "
         "calculator occupies a small part of one of them: the bright marks "
         "low on the left-hand side are the placed logic, and the rest of "
         "the array is empty."
         % F.FPGA_PART),
        ("fig", "devview", "D10_device_view.png",
         "Implemented design on the %s device, showing the six clock regions "
         "and the placed logic occupying a small part of region X0Y0"
         % F.FPGA_PART),
        ("p",
         "This picture is worth keeping in proportion. At %d lookup tables "
         "against the %s available on this part, the calculator uses %.2f%% "
         "of the device's logic. The design is not large enough to stress an "
         "FPGA of this size; the point of targeting one was to obtain "
         "trustworthy timing and utilisation numbers from an industrial "
         "tool, not to fill the silicon."
         % (F.UTIL[0][1], "{:,}".format(F.UTIL[0][2]), F.UTIL[0][3])),
        ("p",
         "Zooming into that occupied corner, in Figure [[fig:devzoom]], "
         "shows what the placement actually consists of. Each labelled "
         "rectangle is one configurable logic block site, named by its "
         "column and row, and the shaded squares inside them are the "
         "individual slices the tool has filled. The empty columns on the "
         "right are block RAM and DSP sites, which this design never asks "
         "for because every arithmetic operation in it is built from logic "
         "cells rather than from a hard multiplier. The blue blocks down the "
         "left edge are the input/output tiles, labelled with the package "
         "pins the ports were assigned to."),
        ("fig", "devzoom", "D12_device_zoom.png",
         "Device view zoomed into the occupied region: individual slices "
         "in use inside the labelled configurable logic blocks, with the "
         "unused block RAM and DSP columns to their right"),
        ("p",
         "Zooming all the way in, to Figure [[fig:devblock]], reaches the "
         "level at which the tool stops drawing abstractions and shows the "
         "actual contents of one logic block. The tile is CLBLM_R_X3Y13 and "
         "it holds two slices, SLICE_X2Y13 and SLICE_X3Y13. Inside each one "
         "are four six-input lookup tables, drawn with their A1 to A6 inputs "
         "and their O5 and O6 outputs; eight storage elements, drawn with "
         "their data, clock, clock-enable and set-reset pins; the wide "
         "multiplexers that let two lookup tables be combined into one larger "
         "function; and the dedicated carry chain running up the middle of "
         "the slice, with its carry-in, the four sum inputs S0 to S3 and the "
         "four carry outputs CO0 to CO3."),
        ("p",
         "What makes this figure worth printing is that the occupied sites "
         "carry our own signal names. The shaded lookup tables are labelled "
         "**u_div/quotient[3]_i_1**, **u_div/flag_zero_i_2**, "
         "**u_div/result[9]_i_1** and so on, and the shaded flip-flops are "
         "**u_div/quotient_reg[1]** to **[4]**, **u_div/remainder_reg[0]** "
         "and **result_reg[5]** and **[14]**. These are the registers "
         "declared in the restoring divider in Section 2.7 and in the "
         "top-level module in Section 2.8. The chain from a line of Verilog, "
         "through the netlist, to a named physical site on a real device is "
         "complete and visible here in a single picture."),
        # Printed at the full text width rather than the usual figure width:
        # the whole value of this one is that the cell names on the occupied
        # sites can be read, and at 4.85 inches they cannot.
        ("fig", "devblock", "D13_device_block.png",
         "Block-level view of tile CLBLM_R_X3Y13: the lookup tables, "
         "flip-flops and carry chain inside SLICE_X2Y13 and SLICE_X3Y13, "
         "with the occupied sites shaded and labelled with the divider and "
         "top-level signal names from the design", 5.9),
        ("p",
         "The same design seen from the package side is shown in "
         "Figure [[fig:pkg]]. The %s package is a %d-ball grid, and the "
         "%d ports of the calculator -- %d opcode bits, two 8-bit operands, "
         "the 16-bit result and the %d scalar control and flag signals -- are "
         "all assigned to pins in bank 14 at the default LVCMOS18 standard. "
         "No pin constraints were written by hand, because the design was "
         "never intended for a particular board; the tool placed the ports "
         "itself, which is why they appear grouped along one side."
         % ("CPG236", 236, F.UTIL[2][1], 3, 10)),
        ("fig", "pkg", "D11_package_pins.png",
         "Package view of the %s with the I/O port table: all %d ports "
         "assigned in bank 14 at LVCMOS18" % (F.FPGA_PART, F.UTIL[2][1])),

        # ============================================ 3.6 timing ===========
        ("h2", "3.6  Static timing analysis"),
        ("p",
         "With the clock constraint in place, Vivado reports the timing "
         "summary shown in Figure [[fig:tsum]] and Table [[tbl:timing]]."),
        ("fig", "tsum", "D5_timing_summary.png",
         "Design timing summary: setup, hold and pulse width all met, with "
         "the message “All user specified timing constraints are met”"),
        ("tbl", "timing", "Static timing analysis summary at %d MHz" % F.CLOCK_MHZ,
         ["Metric", "Value", "Interpretation"],
         TIMING_ROWS, [2.4, 1.3, 2.2]),
        ("p",
         "All three checks pass with no failing endpoints. Worst negative "
         "slack of **+%.3f ns** against a %.0f ns period means the longest "
         "timed path uses only %.3f ns of the available period."
         % (F.WNS, F.CLOCK_PERIOD_NS, F.CRIT_PATH_NS)),
        ("h3", "3.6.1  Maximum operating frequency"),
        ("p",
         "The highest frequency at which the design would still meet setup "
         "timing follows directly from the slack:"),
        ("code", None,
         "    T_min  = T_clk - WNS  = %.3f - %.3f = %.3f ns\n"
         "    f_max  = 1 / T_min    = 1 / %.3f ns   = %.1f MHz"
         % (F.CLOCK_PERIOD_NS, F.WNS, F.CRIT_PATH_NS, F.CRIT_PATH_NS,
            F.FMAX_MHZ)),
        ("p",
         "So the design meets timing comfortably at the %d MHz it was "
         "constrained for and could be clocked at roughly **%.0f MHz** "
         "before the critical path became the limit. This is an estimate "
         "from synthesis; place and route on a real device would reduce it "
         "somewhat, since routing delays grow once cells have fixed "
         "positions."
         % (F.CLOCK_MHZ, F.FMAX_MHZ)),

        ("h3", "3.6.2  The critical path, and why it is not where we expected"),
        ("p",
         "This is the most instructive result in the project, because the "
         "measurement contradicted a prediction we had written down in the "
         "source code itself."),
        ("p",
         "The expectation was straightforward. The multiplier is seven rows "
         "of ripple-carry adders stacked in series, so the longest "
         "combinational chain in the design is plainly inside it, and the "
         "comment at the top of `array_multiplier.v` says as much. We "
         "expected the timing report to name the multiplier, or failing "
         "that the carry chain of the adder. It named neither."),
        ("fig", "cp", "D6_critical_path.png",
         "The critical path report: source `%s`, destination `%s`, data path "
         "delay %.3f ns" % (F.CP_SOURCE, F.CP_DEST, F.CP_DATA_DELAY)),
        ("tbl", "cp", "Critical path as reported by Vivado",
         ["Property", "Value"], CP_ROWS, [2.4, 3.5]),
        ("p",
         "The path runs from a bit of the divider's latched operand register "
         "`div_b_r` through four levels of lookup-table logic to the "
         "divider's accumulator register. Figure [[fig:cpdata]] shows the "
         "cell-by-cell data path, and every cell on it is inside `u_div`."),
        ("fig", "cpdata", "D6b_critical_path_datapath.png",
         "The data path cell by cell. Every element lies inside `u_div`: the "
         "accumulator logic of the restoring divider"),
        ("p",
         "The explanation lies in the constraints, and specifically in what "
         "Section 2.11 deliberately left out. Static timing analysis "
         "analyses paths between **timing start points and end points**. "
         "Register outputs and primary inputs are start points; register "
         "inputs and primary outputs are end points. A path from a primary "
         "input to a register can only be analysed if the tool is told when "
         "that input becomes valid relative to the clock, which is what "
         "`set_input_delay` does. Our constraints file contains no "
         "`set_input_delay`, so every path beginning at a primary input is "
         "unconstrained and is not reported."),
        ("p",
         "Now consider where the adder, subtractor and multiplier actually "
         "sit. All three are combinational and all three are fed directly "
         "from the primary input ports `operand_a` and `operand_b`. Their "
         "outputs are captured by the `result` register. Every path through "
         "them is therefore an input-to-register path, and every one of them "
         "is unconstrained. They are not slow; they are **not timed at "
         "all**."),
        ("p",
         "The divider is different. It does not read the primary inputs "
         "during operation: it reads `div_a_r` and `div_b_r`, the registers "
         "the top level latched when the request was accepted, and it writes "
         "its accumulator register. Its paths run register to register, so "
         "they are the paths the tool can analyse, and the deepest of them "
         "is the accumulator update that is re-evaluated on each of the "
         "eight division cycles. That is the reported critical path."),
        ("p",
         "Both statements are therefore true at the same time, and the "
         "apparent contradiction dissolves once the distinction is made:"),
        ("bul", [
            "The **longest combinational chain** in the design is in the "
            "array multiplier. That is a property of the structure and it is "
            "what the comment in the source file refers to.",
            "The **critical path** is in the restoring divider. That is a "
            "property of the timed paths under this constraint set, and it "
            "is what determines the reported maximum frequency.",
        ]),
        ("p",
         "The practical lesson is that a timing report is an answer to the "
         "question the constraints asked, not an absolute statement about "
         "the circuit. Had this design been targeted at a real board, "
         "`set_input_delay` and `set_output_delay` would have been written "
         "for the external interface, the multiplier path would have been "
         "analysed, and it might well have become the critical path. We left "
         "them out because inventing external delays for a board that does "
         "not exist would have produced numbers that looked more rigorous "
         "while being less true."),
        ("p",
         "One further detail in Table [[tbl:cp]] is worth noting: of the "
         "%.3f ns data path delay, only %.3f ns is logic and %.3f ns, or "
         "%.1f percent, is routing. Interconnect dominates. This is normal "
         "for modern technologies and is the reason physical design matters "
         "as much as logic design; it also explains why the post-synthesis "
         "estimate is optimistic, since these routing delays are estimates "
         "made before placement."
         % (F.CP_DATA_DELAY, F.CP_LOGIC_DELAY, F.CP_NET_DELAY, F.CP_NET_PCT)),

        # ============================================ 3.7 power ============
        ("h2", "3.7  Power analysis"),
        ("p",
         "Vivado's vector-less power estimate for the synthesised design is "
         "shown in Figure [[fig:pwr]]. Total on-chip power is **%.3f W**, of "
         "which **%.3f W (%d percent) is dynamic** and **%.3f W (%d percent) "
         "is device static**."
         % (F.POWER_TOTAL_W, F.POWER_DYNAMIC_W, F.POWER_DYNAMIC_PCT,
            F.POWER_STATIC_W, F.POWER_STATIC_PCT)),
        ("fig", "pwr", "D7_power_report.png",
         "Post-synthesis power estimate: %.3f W total, dominated by device "
         "static power" % F.POWER_TOTAL_W),
        ("tbl", "pwr", "Dynamic power by category",
         ["Category", "Power", "Share of dynamic"],
         POWER_ROWS, [2.0, 1.4, 2.0]),
        ("p",
         "The striking feature is that static power is more than ten times "
         "the dynamic power. This is not a property of the design but of the "
         "situation: static power is leakage across the whole FPGA die, "
         "which is fixed regardless of how little of the device is used, "
         "while dynamic power comes only from the %d LUTs and %d flip-flops "
         "that are actually switching. Putting a very small design on a "
         "large device means paying the full leakage cost for a fraction of "
         "the capability. The junction temperature is estimated at %.1f "
         "°C against a %.1f °C ambient, leaving a thermal margin "
         "of %.1f °C, so the design is nowhere near any thermal limit."
         % (F.UTIL[0][1], F.UTIL[1][1], F.JUNCTION_C, F.AMBIENT_C,
            F.THERMAL_MARGIN_C)),
        ("fig", "pwrhier", "D8_power_hierarchy.png",
         "Dynamic power broken down by hierarchy"),
        ("p",
         "The hierarchical breakdown attributes %.3f W of the %.3f W dynamic "
         "total to the divider. That the only sequential block accounts for "
         "most of the switching activity is expected: it toggles its "
         "accumulator, quotient and counter registers on every one of the "
         "eight cycles of a division, while the combinational units settle "
         "once and then hold."
         % (F.POWER_HIER[1][1], F.POWER_DYNAMIC_W)),

        # ============================================ 3.8 yosys ============
        ("h2", "3.8  Independent synthesis cross-check"),
        ("p",
         "Yosys synthesised the same RTL to a generic gate netlist. The "
         "summary is shown in Figure [[fig:yosys]]."),
        ("fig", "yosys", "D9_yosys_crosscheck.png",
         "Yosys synthesis summary: %s cells, %d flip-flops and %d wires"
         % ("{:,}".format(F.YOSYS_CELLS), F.YOSYS_FF, F.YOSYS_WIRES)),
        ("p",
         "The headline comparison is the flip-flop count. Vivado reports "
         "**%d flip-flops** and Yosys reports **%d**. The two tools share no "
         "code, target different technologies and optimise differently, yet "
         "agree exactly, because the number of state elements is determined "
         "by the RTL and not by the tool. Had the two disagreed it would "
         "have indicated that one of them was inferring storage the design "
         "did not intend, which is precisely the class of bug this check "
         "exists to catch."
         % (F.UTIL[1][1], F.YOSYS_FF)),
        ("p",
         "The cell counts are not directly comparable: Yosys reports **%s "
         "generic gates** while Vivado reports **%d slice LUTs**, because a "
         "single six-input lookup table can absorb a cone of several generic "
         "gates. The ratio of roughly %.1f generic gates per LUT is the "
         "normal packing density for random logic. The generic cell mix is "
         "given in Table [[tbl:yosysmix]]."
         % ("{:,}".format(F.YOSYS_CELLS), F.UTIL[0][1],
            F.YOSYS_CELLS / float(F.UTIL[0][1]))),
        ("tbl", "yosysmix", "Generic cell mix reported by Yosys",
         ["Cell type", "Count"], YOSYS_ROWS, [2.5, 1.2]),
        ("p",
         "The mix is itself a check on the design. NAND, AND and OR gates "
         "dominate, which is what an array of full adders and full "
         "subtractors should produce. The %d multiplexer cells correspond to "
         "the operand and result selection at the top level and the "
         "restore-or-keep choice inside the divider. The %d flip-flops "
         "divide into %d with clock enable and %d without, matching the "
         "registers that are conditionally updated and those that are not."
         % (dict(F.YOSYS_MIX)["$_MUX_"], F.YOSYS_FF,
            dict(F.YOSYS_MIX)["$_SDFFE_PN0P_"], dict(F.YOSYS_MIX)["$_SDFF_PN0_"])),

        # ============================================ 3.9 physical =========
        ("h2", "3.9  Physical implementation"),
        ("p",
         "The OpenLane flow completed all %d steps successfully. "
         "Figure [[fig:olok]] shows the end of the run, with the message "
         "`[SUCCESS]: Flow complete.` preceded by the statements that there "
         "are no hold violations and no setup violations at the typical "
         "corner."
         % F.OL_STEPS),
        ("fig", "olok", "E4_flow_success.png",
         "End of the OpenLane run: routing, parasitic extraction, sign-off "
         "timing, layout generation, LVS, DRC and the antenna check all "
         "complete, ending with `[SUCCESS]: Flow complete.`"),
        ("tbl", "olres", "Physical implementation results on SKY130",
         ["Metric", "Value"], OL_RESULT_ROWS, [2.6, 2.4]),
        ("fig", "olmetrics", "E8_metrics_csv.png",
         "Key figures from the metrics file written by the flow"),
        ("p",
         "The die is **%.4f mm²**, measuring %.2f by %.2f µm, and contains "
         "**%s standard cells** at **%.2f percent core utilisation**. The "
         "core is the smaller rectangle inside it, %.2f by %.2f µm or "
         "%s µm², the difference being the margin the floorplanner leaves "
         "for the input/output ring and the power straps; utilisation is "
         "measured against the core rather than the die. It is close to the "
         "%d percent the configuration requested, which indicates the "
         "floorplanner had no difficulty meeting the target."
         % (F.DIE_AREA_MM2, F.DIE_SIDE_UM, F.DIE_HEIGHT_UM,
            "{:,}".format(F.OL_CELL_COUNT), F.OL_UTIL_PCT,
            F.CORE_WIDTH_UM, F.CORE_HEIGHT_UM,
            "{:,.0f}".format(F.CORE_AREA_UM2), F.OL_CORE_UTIL_CFG)),
        ("h3", "3.9.1  Cells that are not logic"),
        ("p",
         "A point that surprised us is how much of a finished layout is not "
         "logic at all. The flow places **%s cells in total**, of which only "
         "**%s are the logic gates** of the design."
         % ("{:,}".format(F.OL_TOTAL_CELLS), "{:,}".format(F.OL_CELL_COUNT))),
        ("tbl", "fill", "Breakdown of all cells placed on the die",
         ["Cell category", "Count"], FILL_ROWS, [3.0, 1.4]),
        ("p",
         "The %s decoupling capacitor cells stabilise the local supply "
         "voltage when many gates switch at once. The %d well tap cells tie "
         "the substrate and well to ground and supply at regular intervals, "
         "which the process rules require to prevent latch-up. The %s filler "
         "cells occupy the gaps between logic cells so that every row is "
         "continuous and the diffusion density rules are satisfied. None of "
         "them do anything logical, and none of them appear anywhere in the "
         "RTL: they are inserted by the flow because physical manufacture "
         "requires them. This is a part of chip design that simply has no "
         "counterpart at the RTL level."
         % ("{:,}".format(F.OL_DECAP), F.OL_WELLTAP,
            "{:,}".format(F.OL_FILL))),
        ("h3", "3.9.2  Routing"),
        ("p",
         "The router used **%s µm of wire and %s vias** to connect the "
         "design, distributed across the metal layers as shown in "
         "Table [[tbl:layers]]."
         % ("{:,}".format(F.WIRE_LENGTH_UM), "{:,}".format(F.VIA_COUNT))),
        ("tbl", "layers", "Routing resource usage by metal layer",
         ["Layer", "Utilisation"], LAYER_ROWS, [1.6, 1.6]),
        ("p",
         "Metal 2 and metal 3 carry almost all the routing, which is "
         "typical: metal 1 is largely consumed by connections inside the "
         "standard cells themselves, and the upper layers are reserved for "
         "the power distribution network and for long-distance routing that "
         "a design this small does not need. The low utilisation on metal 4 "
         "and metal 5 means there is plenty of routing resource left, "
         "consistent with the modest core utilisation."),
        ("fig", "olfolder", "E5_runs_folder.png",
         "Output directory of the completed run, with the final GDSII file"),

        # ============================================ 3.10 signoff =========
        ("h2", "3.10  Physical verification and sign-off"),
        ("p",
         "A layout is only useful if it can actually be manufactured. Two "
         "checks decide that, and both are clean."),
        ("tbl", "signoff", "Physical verification results",
         ["Check", "Result", "Status"], SIGNOFF_ROWS, [2.4, 1.6, 1.3]),
        ("h3", "3.10.1  Design rule checking"),
        ("p",
         "Magic checks every polygon on every layer against the SKY130 rules "
         "for minimum width, minimum spacing, enclosure and density. The "
         "report is reproduced in Figure [[fig:drc]]; it reads `No errors found.` "
         "with a violation count of zero."),
        ("fig", "drc", "E6_drc_clean.png",
         "Magic design rule check: no errors found, violation count zero"),
        ("h3", "3.10.2  Layout versus schematic"),
        ("p",
         "Netgen extracts a netlist from the layout geometry and compares it "
         "against the netlist that was supposed to be implemented, device by "
         "device and net by net. This catches errors that design rule "
         "checking cannot: a layout can be perfectly legal and still "
         "implement the wrong circuit. The report reads `LVS reports no net, "
         "device, pin, or property mismatches.` with `Total errors = %d`."
         % F.LVS_ERRORS),
        ("fig", "lvs", "E7_lvs_clean.png",
         "Netgen layout-versus-schematic: no mismatches, total errors zero"),
        ("p",
         "Taken together these two results mean the layout is both "
         "manufacturable and correct: it breaks no process rule, and the "
         "circuit it describes is the circuit that was verified in "
         "Chapter 3's earlier sections."),
        ("h3", "3.10.3  The antenna violations"),
        ("p",
         "The flow reports **%d pin antenna violation and %d net antenna "
         "violation**, and it would be dishonest to present the sign-off as "
         "entirely clean without explaining them."
         % (F.ANTENNA_PIN, F.ANTENNA_NET)),
        ("p",
         "An antenna violation is a manufacturing hazard rather than a "
         "functional error. During fabrication, a long metal wire that is "
         "connected to a transistor gate but not yet to any diffusion can "
         "collect charge from the plasma etching process, and that charge "
         "can damage the thin gate oxide. The usual remedies are to insert a "
         "protection diode, which gives the charge somewhere to drain, or to "
         "break the wire across two metal layers. The configuration enables "
         "automatic diode insertion, which resolved all but this one case. A "
         "production flow would either accept it after review, since a "
         "single marginal net on a design this small presents a negligible "
         "yield risk, or fix it by hand. We have left it visible and "
         "explained rather than suppressed."),
        ("h3", "3.10.4  Signed-off timing and power"),
        ("p",
         "After routing, the parasitic resistance and capacitance of the "
         "real wires were extracted and timing re-analysed against them. "
         "This is far more accurate than the pre-route estimate because it "
         "uses the actual geometry. The result is a worst negative slack of "
         "%.1f ns and a total negative slack of %.1f ns, with a critical "
         "path of %.2f ns against the %d ns period. The flow suggests %.0f "
         "MHz as the achievable frequency for this implementation."
         % (F.OL_WNS, F.OL_TNS, F.OL_CRIT_PATH_NS, F.OL_CLOCK_PERIOD_NS,
            F.OL_SUGGESTED_MHZ)),
        ("p",
         "Signed-off power for the extracted design is **%.3f mW**, made up "
         "of %.3f mW internal, %.3f mW switching and a leakage contribution "
         "of %.2g W that is negligible at this size. The contrast with the "
         "FPGA figure of %.3f W is the headline comparison of the whole "
         "project: the same circuit costs roughly %.0f times less power as a "
         "dedicated standard-cell implementation than as a configuration of "
         "a general-purpose FPGA fabric. Almost all of the difference is the "
         "static leakage of an FPGA die that is mostly unused."
         % (F.OL_POWER_TOTAL_MW, F.OL_POWER_INTERNAL_W * 1000,
            F.OL_POWER_SWITCHING_W * 1000, F.OL_POWER_LEAKAGE_W,
            F.POWER_TOTAL_W, F.POWER_TOTAL_W / F.OL_POWER_TOTAL_W)),

        # ============================================ 3.11 layout ==========
        ("h2", "3.11  The finished layout"),
        ("p",
         "Figure [[fig:die]] is the completed die with all metal layers "
         "shown. The regular horizontal bands are the standard cell rows; "
         "the heavier vertical and horizontal lines are the power "
         "distribution network carrying supply and ground; the fine texture "
         "between them is signal routing on metal 2 and metal 3."),
        ("fig", "die", "E9_die_full_metal.jpg",
         "The complete routed die, %.4f mm², all metal layers shown"
         % F.DIE_AREA_MM2, 4.1),
        ("p",
         "Figure [[fig:diezoom]] is a magnified view in which individual "
         "standard cells and the vias connecting metal layers become "
         "visible. Every one of the %s logic cells in this image was placed "
         "and connected automatically from the Verilog written in Chapter 2."
         % "{:,}".format(F.OL_CELL_COUNT)),
        ("fig", "diezoom", "E10_die_zoom_metal.jpg",
         "Magnified view of the routed layout showing individual standard "
         "cells, routing tracks and vias", 4.1),

        # ============================================ 3.12 comparison ======
        ("h2", "3.12  FPGA and ASIC implementations compared"),
        ("p",
         "Implementing the same RTL on two very different targets allows a "
         "direct comparison, summarised in Table [[tbl:cmp]]."),
        ("tbl", "cmp", "The same design on an FPGA and on an ASIC process",
         ["Aspect", "Artix-7 FPGA", "SKY130 ASIC"],
         COMPARE_ROWS, [1.6, 2.2, 2.2]),
        ("p",
         "The comparison should be read with care, because the two columns "
         "are not competing. An FPGA implementation is reconfigurable, "
         "available in minutes and costs nothing per design iteration. An "
         "ASIC implementation is fixed at manufacture, takes weeks and costs "
         "a great deal in mask charges, but is far smaller and far more "
         "power-efficient for the same function. The %dx power difference "
         "shown here is the fundamental reason high-volume products are "
         "eventually moved from FPGA prototypes to dedicated silicon."
         % round(F.POWER_TOTAL_W / F.OL_POWER_TOTAL_W)),
        ("p",
         "It is also worth noting that the two flows disagree about the "
         "critical path, and for the same reason discussed in Section 3.6.2. "
         "The OpenLane flow constrains the design with a generated SDC that "
         "treats the whole design uniformly, so the combinational paths "
         "through the multiplier are analysed there, and the signed-off "
         "critical path of %.2f ns reflects a different set of timed paths "
         "than the Vivado result."
         % F.OL_CRIT_PATH_NS),

        # ============================================ 3.13 summary =========
        ("h2", "3.13  Summary of results"),
        ("p",
         "Table [[tbl:summary]] collects the principal results of the "
         "project against the objectives stated in Section 1.5."),
        ("tbl", "summary", "Principal results",
         ["Objective", "Result"],
         [["Structural design, no arithmetic operators in the datapath",
           "7 modules, %d full adders and %d full subtractors; DSP usage 0"
           % (F.WIDTH + F.FULL_ADDERS_IN_MUL, F.WIDTH * 2)],
          ["Self-checking simulation",
           "%d of %d checks passed in the Vivado Simulator"
           % (F.XSIM_PASSED, F.XSIM_TOTAL)],
          ["Independent Python verification environment",
           "cocotb on Icarus Verilog, %d of %d tests passed"
           % (F.COCOTB_PASS, F.COCOTB_TESTS)],
          ["Exhaustive functional verification",
           "%s operations checked, 0 mismatches"
           % "{:,}".format(F.EXHAUSTIVE_OPS)],
          ["Functional coverage",
           "%d of %d bins hit (100 %%)" % (F.COVERAGE_BINS_HIT, F.COVERAGE_BINS_TOTAL)],
          ["Gate-level equivalence",
           "Full regression re-run on the netlist, all tests passed"],
          ["FPGA synthesis and timing closure",
           "%d LUTs, %d FF, WNS +%.3f ns at %d MHz, f_max ≈ %.0f MHz"
           % (F.UTIL[0][1], F.UTIL[1][1], F.WNS, F.CLOCK_MHZ, F.FMAX_MHZ)],
          ["Independent synthesis cross-check",
           "Yosys: %s cells, %d flip-flops (matches Vivado)"
           % ("{:,}".format(F.YOSYS_CELLS), F.YOSYS_FF)],
          ["Physical implementation",
           "%.4f mm² die, %s cells, %.2f %% utilisation"
           % (F.DIE_AREA_MM2, "{:,}".format(F.OL_CELL_COUNT), F.OL_UTIL_PCT)],
          ["Physical verification",
           "DRC %d violations, LVS %d errors, router %d violations"
           % (F.DRC_VIOLATIONS, F.LVS_ERRORS, F.ROUTE_VIOLATIONS)]],
         [2.3, 3.6]),
        ("p",
         "Every objective set out in Chapter 1 was met. The design is "
         "functionally correct over its entire input space, meets timing on "
         "both targets, and produces a layout that passes the physical "
         "checks a foundry would apply."),
    ]
