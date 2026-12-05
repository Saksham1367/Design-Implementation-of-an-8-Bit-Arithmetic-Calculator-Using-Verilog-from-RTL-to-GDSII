# -*- coding: utf-8 -*-
"""The twelve slides. Imported and run by build_ppt.py's __main__."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "report_src"))
sys.path.insert(0, HERE)

import facts as F                                            # noqa: E402
from build_ppt import (Deck, GREEN, MARGIN, NAVY, RED, W, notes)  # noqa: E402


def build():
    d = Deck()

    # ------------------------------------------------------- 1. title -----
    s = d.title_slide()
    notes(s, "[0:00-0:30] Good morning. We are Saksham and Reet. Our minor "
             "project takes an 8-bit arithmetic calculator written in "
             "Verilog all the way from RTL description to a manufacturable "
             "GDSII layout. In the next ten minutes we will cover the "
             "design, how we verified it, and the results on both an FPGA "
             "and a 130 nm ASIC process.")

    # -------------------------------------------- 2. problem & objectives -
    s = d.slide("Problem Statement and Objectives",
                "What we set out to do, and why it is worth doing")
    d.bullets(s, [
        "Most student designs stop at simulation. The design is never "
        "carried to a layout that could actually be manufactured.",
        "Writing `a + b` hides the hardware: the synthesis tool decides "
        "what gets built, and the student never sees it.",
        "**Objective 1 — Build every operation from gate-level cells.** "
        "No Verilog arithmetic operator anywhere in the design.",
        "**Objective 2 — Verify it properly.** Two independent "
        "environments, not one testbench.",
        "**Objective 3 — Complete the full RTL-to-GDSII flow** on an "
        "open 130 nm process, using free tools on a laptop.",
    ], w=7.3, size=16, gap=15)
    d.kv_panel(s, [
        ("Operations", "ADD  SUB  MUL  DIV"),
        ("Operand width", "%d bits" % F.WIDTH),
        ("Result width", "%d bits" % (2 * F.WIDTH)),
        ("Status flags", "5"),
        ("Verilog modules", "%d" % len(F.MODULES)),
    ], l=8.25, t=1.75, w=4.45, title="The block we built")
    notes(s, "[0:30-1:30] Two problems motivated this. First, most projects "
             "stop at a waveform, so the student never sees silicon. "
             "Second, if you write a plus sign, the tool builds the adder "
             "and you learn nothing about the hardware. So we set three "
             "objectives: build the arithmetic from gate-level cells with "
             "no arithmetic operators at all, verify it in two independent "
             "environments, and complete the whole flow to GDSII on open "
             "tools.")

    # ----------------------------------------------------- 3. architecture -
    s = d.slide("Design Architecture",
                "Seven modules, built upwards from two single-bit cells")
    d.picture(s, "A2_sources_hierarchy.png", MARGIN, 1.62, 6.5, 4.6,
              "Elaborated hierarchy in Vivado")
    d.table(s, ["Module", "Type", "Built from"], [
        ["full_adder", "Comb.", "2 Boolean equations"],
        ["full_subtractor", "Comb.", "2 Boolean equations"],
        ["ripple_carry_adder", "Comb.", "8 full adders"],
        ["ripple_borrow_subtractor", "Comb.", "8 full subtractors"],
        ["array_multiplier", "Comb.", "%d AND + %d adders"
         % (F.WIDTH * F.WIDTH, F.FULL_ADDERS_IN_MUL)],
        ["restoring_divider", "Seq.", "%d cycles, reuses subtractor"
         % F.WIDTH],
        ["calculator_top", "Seq.", "mux + 2-state FSM + flags"],
    ], l=7.45, t=1.9, w=5.25, col_w=[2.1, 0.8, 2.3], size=12)
    notes(s, "[1:30-2:45] The design is seven modules. At the bottom are "
             "two single-bit cells, a full adder and a full subtractor. "
             "Everything above is built from those. Eight full adders make "
             "the ripple-carry adder. The multiplier is 64 AND gates and 56 "
             "full adders in 7 rows. The divider is sequential, 8 cycles, "
             "and the top level is an operand multiplexer with a two-state "
             "state machine.")

    # --------------------------------------------- 4. the structural idea --
    s = d.slide("The Core Idea: No Arithmetic Operators",
                "The hardware is written in the source, not inferred by the tool")
    d.code(s, [
        "// full_adder.v  -- the only primitive in the whole design",
        "assign sum  = a ^ b ^ cin;",
        "assign cout = (a & b) | (b & cin) | (a & cin);",
    ], MARGIN, 1.72, 7.1, size=14)
    d.bullets(s, [
        "Every operation is composed from this cell by explicit "
        "instantiation — the structure is fixed by us, not chosen by "
        "the tool.",
        "**Result: %d DSP blocks inferred.** A design written with `*` "
        "would have been mapped onto the FPGA's hard multipliers."
        % F.DSP_USED,
        "The divider needs no comparator: the subtractor's borrow output is "
        "already '1' exactly when the remainder is smaller than the divisor.",
    ], l=MARGIN, t=3.25, w=7.1, size=15, gap=13)
    d.picture(s, "B3_schematic_adder.png", 8.1, 1.78, 4.6, 3.6,
              "8 full adders and the carry chain — visible, countable")
    notes(s, "[2:45-3:45] This is the heart of the project. The full adder "
             "is two Boolean equations. Everything is built from it by "
             "explicit instantiation. One concrete consequence: we use zero "
             "DSP blocks, because the tool never recognises a multiply. And "
             "we found a reuse ourselves: the divider needs no magnitude "
             "comparator, because the subtractor's borrow bit already tells "
             "us the answer.")

    # ------------------------------------------------- 5. verification -----
    s = d.slide("Verification Strategy",
                "Two independent environments — different languages, "
                "different simulators")
    d.table(s, ["", "Environment 1", "Environment 2"], [
        ["Language", "Verilog", "Python 3.13"],
        ["Framework", "hand-written", "cocotb %s" % F.TOOLS[3][1]],
        ["Simulator", "Vivado XSim", "Icarus Verilog"],
        ["Stimulus", "directed + random", "exhaustive sweep"],
        ["Checks", "%d" % F.XSIM_TOTAL, "{:,}".format(F.EXHAUSTIVE_OPS)],
        ["Result", "**%d / %d passed**" % (F.XSIM_PASSED, F.XSIM_TOTAL),
         "**%d / %d tests passed**" % (F.COCOTB_PASS, F.COCOTB_TESTS)],
    ], l=MARGIN, t=1.75, w=7.0, col_w=[1.5, 1.9, 2.1], size=13)
    d.bullets(s, [
        "The Python reference model is written **using the operators the "
        "design is forbidden to use** — so the two sides share no "
        "implementation and no mistake.",
        "All %s operand pairs applied to each of the four operations: "
        "**%s checked operations, zero mismatches.**"
        % ("{:,}".format(F.OPERAND_PAIRS),
           "{:,}".format(F.EXHAUSTIVE_OPS)),
        "The same regression was re-run on the **gate-level netlist** after "
        "synthesis and passed unchanged.",
    ], l=MARGIN, t=4.55, w=7.0, size=14, gap=10)
    d.kv_panel(s, [
        ("XSim checks", "%d / %d" % (F.XSIM_PASSED, F.XSIM_TOTAL), GREEN),
        ("Exhaustive ops", "{:,}".format(F.EXHAUSTIVE_OPS), GREEN),
        ("Mismatches", "0", GREEN),
        ("Coverage bins", "%d / %d" % (F.COVERAGE_BINS_HIT,
                                       F.COVERAGE_BINS_TOTAL), GREEN),
        ("Gate-level re-run", "passed", GREEN),
    ], l=7.95, t=1.95, w=4.75, title="Verification scoreboard")
    notes(s, "[3:45-5:00] We verified it twice, in environments that share "
             "no code, no language and no simulator. The Verilog testbench "
             "gives 230 of 230 checks passing. The Python environment "
             "compares against a reference model written with the very "
             "operators our design is not allowed to use, so the two sides "
             "cannot share a mistake. Because the operands are only 8 bits "
             "we could sweep the entire input space: 262,144 checked "
             "operations, no mismatches. And we re-ran all of it on the "
             "gate-level netlist after synthesis.")

    # --------------------------------------------- 6. functional results ---
    s = d.slide("Functional Results", "Simulation and exhaustive regression")
    d.picture(s, "W4_wave_mul_full.png", MARGIN, 1.68, 6.3, 2.45,
              "Multiplication: handshake, done pulse and flags")
    d.picture(s, "C9_exhaustive_262144.png", MARGIN, 4.45, 6.3, 2.35,
              "The exhaustive regression completing")
    d.picture(s, "C7_functional_coverage.png", 7.3, 1.68, 5.4, 3.0,
              "Functional coverage: %d of %d bins hit"
              % (F.COVERAGE_BINS_HIT, F.COVERAGE_BINS_TOTAL))
    d.kv_panel(s, [
        ("Simulated time", "%s ns" % "{:,}".format(
            int(F.XSIM_FINISH_PS / 1000))),
        ("Exhaustive runtime", "%.0f s" % F.COCOTB_CASES[5][2]),
        ("Gate-level re-run", "%.0f s" % F.GATELEVEL_EXHAUSTIVE_S),
        ("Failures", "0", GREEN),
    ], l=7.3, t=5.05, w=5.4, title="At a glance")
    notes(s, "[5:00-5:50] Here is the evidence. Top left, a multiplication "
             "at signal level with the handshake and the flags. Below it, "
             "the exhaustive regression completing. On the right, the "
             "coverage report, 22 of 22 bins hit, which tells us the "
             "interesting behaviours were reached and not just the inputs. "
             "The whole exhaustive sweep takes about four minutes.")

    # ----------------------------------------------- 7. FPGA results -------
    s = d.slide("FPGA Implementation",
                "Xilinx Artix-7 %s, synthesised in Vivado %s"
                % (F.FPGA_PART, F.VIVADO_VERSION))
    d.table(s, ["Resource", "Used", "Available", "%"], [
        ["Lookup tables", "%d" % F.UTIL[0][1],
         "{:,}".format(F.UTIL[0][2]), "%.2f" % F.UTIL[0][3]],
        ["Flip-flops", "%d" % F.UTIL[1][1],
         "{:,}".format(F.UTIL[1][2]), "%.2f" % F.UTIL[1][3]],
        ["Bonded I/O", "%d" % F.UTIL[2][1], "%d" % F.UTIL[2][2],
         "%.1f" % F.UTIL[2][3]],
        ["DSP blocks", "**%d**" % F.DSP_USED, "90", "0.00"],
        ["Inferred latches", "**%d**" % F.LATCHES, "—", "—"],
    ], l=MARGIN, t=1.75, w=6.6, col_w=[2.0, 1.0, 1.3, 0.8], size=13)
    d.kv_panel(s, [
        ("Clock constraint", "%d ns  (%d MHz)"
         % (int(F.CLOCK_PERIOD_NS), F.CLOCK_MHZ)),
        ("Worst negative slack", "+%.3f ns" % F.WNS, GREEN),
        ("Worst hold slack", "+%.3f ns" % F.WHS, GREEN),
        ("Failing endpoints", "%d" % F.FAILING_ENDPOINTS, GREEN),
        ("Estimated maximum", "%.0f MHz" % F.FMAX_MHZ),
        ("Total power", "%.3f W" % F.POWER_TOTAL_W),
    ], l=MARGIN, t=4.05, w=6.6, title="Timing and power")
    d.picture(s, "D10_device_view.png", 7.55, 1.78, 5.2, 4.3,
              "The placed design on the Artix-7 die")
    notes(s, "[5:50-6:55] On the FPGA the design takes 193 lookup tables "
             "and 86 flip-flops, under one percent of the smallest Artix-7. "
             "Note the two zeros: no DSP blocks and no inferred latches. "
             "The zero DSPs is the direct result of writing the multiplier "
             "structurally. Timing closes at 100 megahertz with 5.276 "
             "nanoseconds of slack and no failing endpoints.")

    # --------------------------------------- 8. the critical path finding --
    s = d.slide("A Result That Contradicted Our Prediction",
                "Where the critical path actually was, and why")
    d.bullets(s, [
        "**We predicted the multiplier.** It is %d rows of ripple-carry "
        "adder in series — plainly the longest chain of logic in the "
        "design. We wrote that in a source comment." % (F.WIDTH - 1),
        "**The tool said the divider.** Source `div_b_r_reg[4]`, "
        "destination `u_div/acc_reg[10]`, %.3f ns. Every cell on the path "
        "is inside the divider." % F.CP_DATA_DELAY,
        "**Why:** timing analysis only examines paths it is told about. We "
        "wrote no `set_input_delay`, so every path from a primary input "
        "— which is all of the adder, subtractor and multiplier — "
        "was never timed at all.",
        "**Both statements are true.** The longest *combinational chain* is "
        "in the multiplier; the *critical path* is in the divider. A timing "
        "report answers the question the constraints asked.",
    ], l=MARGIN, t=1.7, w=7.3, size=14, gap=13)
    d.picture(s, "D6b_critical_path_datapath.png", 8.1, 1.95, 4.6, 3.5,
              "The reported path, cell by cell")
    d.kv_panel(s, [
        ("Logic delay", "%.3f ns  (%.0f%%)"
         % (F.CP_LOGIC_DELAY, 100 - F.CP_NET_PCT)),
        ("Routing delay", "%.3f ns  (%.0f%%)"
         % (F.CP_NET_DELAY, F.CP_NET_PCT), RED),
    ], l=8.1, t=5.55, w=4.75, title="Interconnect dominates")
    notes(s, "[6:55-8:05] This is the most instructive result we got, "
             "because we were wrong. We predicted the critical path would "
             "be in the multiplier and wrote that in a comment. The tool "
             "named the divider instead. The reason is in our constraints: "
             "we never wrote a set_input_delay, so every path starting at a "
             "primary input was unconstrained and simply not analysed. The "
             "adder, subtractor and multiplier are all fed from primary "
             "inputs. They are not slow, they were not timed. Both "
             "statements are true at once, and the lesson is that a timing "
             "report answers the question your constraints asked.")

    # ----------------------------------------------- 9. ASIC flow ----------
    s = d.slide("Physical Design: RTL to GDSII",
                "OpenLane %s  ·  SkyWater SKY130  ·  %s standard "
                "cells" % (F.OL_VERSION, F.STDCELL))
    d.bullets(s, [
        "All **%d flow steps** completed: synthesis, floorplanning, power "
        "distribution, placement, clock-tree synthesis, routing, parasitic "
        "extraction, STA, DRC, LVS and GDSII stream-out." % F.OL_STEPS,
        "Runtime **%s** with a peak memory of %.0f MB — on a laptop, "
        "with no commercial licence." % (F.OL_RUNTIME, F.OL_PEAK_MEM_MB),
    ], l=MARGIN, t=1.68, w=7.1, size=15, gap=11)
    d.kv_panel(s, [
        ("Die area", "%.6f mm²" % F.DIE_AREA_MM2),
        ("Die size", "%.1f × %.1f µm"
         % (F.DIE_SIDE_UM, F.DIE_HEIGHT_UM)),
        ("Core size", "%.1f × %.1f µm"
         % (F.CORE_WIDTH_UM, F.CORE_HEIGHT_UM)),
        ("Standard cells (logic)", "%d" % F.OL_CELL_COUNT),
        ("All cell instances", "{:,}".format(F.OL_TOTAL_CELLS)),
        ("Core utilisation", "%.2f %%" % F.OL_UTIL_PCT),
        ("Routed wire length", "%s µm"
         % "{:,}".format(F.WIRE_LENGTH_UM)),
    ], l=MARGIN, t=3.1, w=4.55, title="Physical result")
    d.kv_panel(s, [
        ("DRC violations", "%d" % F.DRC_VIOLATIONS, GREEN),
        ("LVS errors", "%d" % F.LVS_ERRORS, GREEN),
        ("Routing violations", "%d" % F.ROUTE_VIOLATIONS, GREEN),
        ("Signed-off WNS", "%.1f ns" % F.OL_WNS, GREEN),
        ("Total power", "%.3f mW" % F.OL_POWER_TOTAL_MW),
        ("GDSII produced", "yes", GREEN),
    ], l=5.42, t=3.1, w=4.3, title="Sign-off")
    d.picture(s, "E9_die_full_metal.jpg", 9.95, 1.75, 2.8, 4.9,
              "The finished layout")
    notes(s, "[8:05-9:05] For the ASIC side we used OpenLane on the "
             "SkyWater 130 nanometre open process. All 41 steps completed "
             "in seven and a half minutes on this laptop with no commercial "
             "licence. The die is 0.0259 square millimetres holding 822 "
             "standard cells. The important column is the right one: zero "
             "DRC violations, zero LVS errors, zero routing violations. "
             "That layout could in principle be sent for fabrication.")

    # ------------------------------------------- 10. both targets ----------
    s = d.slide("The Same RTL on Two Targets",
                "One unmodified source, two technologies")
    d.table(s, ["Measurement", "FPGA  (Artix-7, 28 nm)",
                "ASIC  (SKY130, 130 nm)"], [
        ["Logic", "%d lookup tables" % F.UTIL[0][1],
         "%d standard cells" % F.OL_CELL_COUNT],
        ["Flip-flops", "**%d**" % F.UTIL[1][1], "**%d**" % F.YOSYS_FF],
        ["Clock target", "%d MHz" % F.CLOCK_MHZ, "%d MHz" % F.OL_CLOCK_MHZ],
        ["Timing met", "**yes  (+%.3f ns)**" % F.WNS,
         "**yes  (%.1f ns)**" % F.OL_WNS],
        ["Power", "%.3f W" % F.POWER_TOTAL_W,
         "%.3f mW" % F.OL_POWER_TOTAL_MW],
        ["Area", "—", "%.6f mm²" % F.DIE_AREA_MM2],
        ["Tool licence", "commercial", "**open source**"],
    ], l=MARGIN, t=1.8, w=8.4, col_w=[1.7, 2.1, 2.1], size=14)
    d.bullets(s, [
        "The flip-flop count is the one strictly comparable row — and "
        "Vivado and Yosys independently inferred the **same %d** from the "
        "same source." % F.UTIL[1][1],
        "Both tool chains met their timing from identical RTL, with no "
        "target-specific edits.",
    ], l=MARGIN, t=5.25, w=8.4, size=14, gap=11)
    d.picture(s, "E10_die_zoom_metal.jpg", 9.35, 1.95, 3.4, 3.4,
              "Metal layers, zoomed")
    notes(s, "[9:05-9:35] Finally, both targets side by side from one "
             "unmodified source. Most rows are not directly comparable, "
             "since 28 and 130 nanometres are five generations apart. The "
             "row that is comparable is the flip-flop count: two "
             "independent tools inferred the same 86 from our source, which "
             "tells us both read the design the same way.")

    # ------------------------------------------- 11. conclusion ------------
    s = d.slide("Conclusion and Future Scope")
    d.bullets(s, [
        "**All three objectives met.** Every operation built from "
        "gate-level cells, verified exhaustively in two independent "
        "environments, and carried to a clean GDSII layout.",
        "**%s checked operations, zero mismatches**, and the same "
        "regression passed again on the gate-level netlist."
        % "{:,}".format(F.EXHAUSTIVE_OPS),
        "**Clean sign-off:** %d DRC violations, %d LVS errors, on a "
        "%.6f mm² die — produced entirely with free tools."
        % (F.DRC_VIOLATIONS, F.LVS_ERRORS, F.DIE_AREA_MM2),
    ], l=MARGIN, t=1.72, w=12.1, size=16, gap=13)
    _y = 4.15
    s.shapes.add_textbox(0, 0, 0, 0)
    d.bullets(s, [
        "Faster structures: carry-lookahead adder, Wallace-tree multiplier, "
        "higher-radix division — re-run the exhaustive regression after "
        "each to prove equivalence.",
        "Write `set_input_delay` / `set_output_delay` and re-time the "
        "combinational paths, to test the prediction from slide 08.",
        "Signed arithmetic, a pipelined datapath, and scan insertion for "
        "testability.",
        "The layout is small enough to be a candidate for a shared "
        "multi-project wafer shuttle.",
    ], l=MARGIN, t=4.35, w=12.1, size=14, gap=9)
    from build_ppt import _tb, _p
    tf = _tb(s, MARGIN, 3.95, 12.1, 0.3)
    _p(tf, "FUTURE SCOPE", 12, True, NAVY, 0, True)
    notes(s, "[9:35-10:00] To conclude: all three objectives were met. The "
             "arithmetic is built from gate-level cells, it is verified "
             "exhaustively across the whole input space in two independent "
             "environments, and it reaches a design-rule-clean and "
             "LVS-clean GDSII layout using entirely free tools. Future work "
             "would be faster adder and multiplier structures, proper I/O "
             "constraints to time the combinational paths, and signed "
             "arithmetic. Thank you — we are happy to take questions.")

    # ------------------------------------------- 12. closing ---------------
    s = d.closing_slide()
    notes(s, "Back-up material to have ready: the Vivado project is open "
             "with the simulation cached; five terminal tabs are pre-typed "
             "with the cocotb run, the exhaustive sweep, Yosys, the DRC "
             "report and docker images; Explorer is open on the screenshots "
             "and the die images.")

    return d


if __name__ == "__main__":
    deck = build()
    out = deck.save()
    print("saved %s  (%d slides, %.2f MB)"
          % (out, len(deck.prs.slides.__iter__.__self__._sldIdLst),
             os.path.getsize(out) / 1048576.0))
