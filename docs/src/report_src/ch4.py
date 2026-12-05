# -*- coding: utf-8 -*-
"""Chapter 4 - Conclusions and Future Scope."""

import facts as F

OBJ_ROWS = [
    ["1. Specify the block with a clean handshake and full flag set",
     "Met", "Section 2.1; divide-by-zero and invalid opcode both defined and tested"],
    ["2. Describe all four units structurally from gate-level cells",
     "Met", "Section 2.3 to 2.7; DSP usage is 0, confirming no operator inference"],
    ["3. Self-checking simulation in an industry tool",
     "Met", "%d of %d checks passed in the Vivado Simulator" % (F.XSIM_PASSED, F.XSIM_TOTAL)],
    ["4. Independent Python verification environment",
     "Met", "cocotb on Icarus Verilog with a separate reference model"],
    ["5. Exhaustive verification with coverage",
     "Met", "%s operations, 0 mismatches; %d of %d coverage bins hit"
     % ("{:,}".format(F.EXHAUSTIVE_OPS), F.COVERAGE_BINS_HIT, F.COVERAGE_BINS_TOTAL)],
    ["6. FPGA synthesis, timing and power, plus an independent cross-check",
     "Met", "WNS +%.3f ns at %d MHz; Yosys agrees on %d flip-flops"
     % (F.WNS, F.CLOCK_MHZ, F.YOSYS_FF)],
    ["7. Re-run the regression on the gate-level netlist",
     "Met", "Full regression passed on the Yosys netlist"],
    ["8. Complete physical implementation on an open PDK",
     "Met", "%.4f mm² die; DRC %d, LVS %d" % (F.DIE_AREA_MM2, F.DRC_VIOLATIONS, F.LVS_ERRORS)],
]


def blocks():
    return [
        ("chapter", 4, "Conclusions and Future Scope"),

        ("h2", "4.1  Conclusions"),
        ("p",
         "This project set out to design an 8-bit arithmetic calculator in "
         "Verilog, to build its arithmetic from gate-level cells rather than "
         "from language operators, and to carry the result through the "
         "complete RTL-to-GDSII flow so that its behaviour, speed, area and "
         "power could be measured rather than assumed. All of that was "
         "achieved."),
        ("p",
         "The design is functionally correct over its entire input space. "
         "This is a stronger statement than most verification efforts can "
         "make, and it is worth being precise about what it means: every one "
         "of the %s possible operand pairs was applied to each of the four "
         "operations, a total of %s operations, and in every case the "
         "hardware agreed with an independently written reference model. "
         "There is no untested input. The same regression was then re-run "
         "against the synthesised gate-level netlist and passed unchanged, "
         "so the equivalence of the RTL and the gates is established over "
         "the same complete space."
         % ("{:,}".format(F.OPERAND_PAIRS), "{:,}".format(F.EXHAUSTIVE_OPS))),
        ("p",
         "The design is implementable on both of the targets attempted. On "
         "an Artix-7 FPGA it occupies %d lookup tables and %d flip-flops, "
         "infers no latches and no DSP blocks, meets timing at %d MHz with "
         "%.3f ns of slack, and could run at roughly %.0f MHz. On the "
         "SKY130 130 nm process it becomes a die of %.4f mm² holding %s "
         "standard cells at %.2f percent utilisation, consuming %.3f mW, "
         "with zero design rule violations and zero layout-versus-schematic "
         "errors. The layout is, in principle, manufacturable."
         % (F.UTIL[0][1], F.UTIL[1][1], F.CLOCK_MHZ, F.WNS, F.FMAX_MHZ,
            F.DIE_AREA_MM2, "{:,}".format(F.OL_CELL_COUNT), F.OL_UTIL_PCT,
            F.OL_POWER_TOTAL_MW)),
        ("p",
         "The structural approach was vindicated by the results in a "
         "concrete way. The zero in the DSP column of the utilisation report "
         "is proof that the multiplier written as an AND array and seven "
         "adder rows was implemented as such, rather than being recognised "
         "and replaced by a hard macro. Had the design been written with "
         "`a * b`, the numbers in Chapter 3 would have described a circuit "
         "nobody in the team had designed."),
        ("tbl", "obj", "Objectives from Section 1.5 and the outcome of each",
         ["Objective", "Status", "Evidence"],
         OBJ_ROWS, [2.6, 0.7, 2.6]),

        ("h2", "4.2  What we learned"),
        ("p",
         "The measurable outcomes are in Chapter 3. The things we learned "
         "that are not in a table are set out here, because they are the "
         "part of the project that will stay with us."),
        ("h3", "4.2.1  A tool answers the question you actually asked"),
        ("p",
         "The most valuable single lesson came from being wrong. We had "
         "written in the source code, in two separate files, that the "
         "ripple-carry chain would be the critical path. The timing report "
         "named the divider instead. Our first instinct was that the tool "
         "had made a mistake; it had not. Static timing analysis reports the "
         "worst path **among the paths it has been asked to analyse**, and "
         "our constraints file declared a clock but no input delays, so "
         "every path starting at a primary input, which includes every path "
         "through the adder, the subtractor and the multiplier, was outside "
         "the analysis altogether."),
        ("p",
         "Both facts were true simultaneously: the longest combinational "
         "chain really is in the multiplier, and the critical path really is "
         "in the divider. Reconciling them required understanding what a "
         "timing start point and end point are, and that understanding is "
         "worth more than the number would have been if it had matched our "
         "expectation. We have left the original comments in the source "
         "files and explained the discrepancy in Section 3.6.2 rather than "
         "quietly editing them, because the discrepancy is the useful part."),
        ("h3", "4.2.2  Verification is the larger half of the work"),
        ("p",
         "The seven design files total a few hundred lines. The verification "
         "code is comparable in size, and verification consumed considerably "
         "more of the project's time than design did. This surprised us at "
         "the start and matches what practising engineers describe. Writing "
         "a module that works for the cases you thought of is quick; "
         "establishing that it works for the cases you did not think of is "
         "the real task. The last quotient bit of the divider, mentioned in "
         "Section 2.7.3, was correct for every directed vector we wrote by "
         "hand and wrong in a narrow set of cases that only the exhaustive "
         "sweep found."),
        ("h3", "4.2.3  Constraints are part of the design"),
        ("p",
         "Before this project we thought of a constraints file as "
         "boilerplate. It is not. Running synthesis without one produced a "
         "report in which every timing number was `NA` and the power "
         "estimate was a meaningless 5.024 W, and the tool was not at fault: "
         "with no clock defined, there is nothing to measure against. The "
         "constraints file is where the designer states the conditions the "
         "circuit must satisfy, and the quality of the answer is limited by "
         "the quality of that statement."),
        ("h3", "4.2.4  A manufacturable layout is more than logic"),
        ("p",
         "The finished die carries %s cells, of which only %s are the logic "
         "of the design. The remaining %s are decoupling capacitors, well "
         "taps and fillers inserted by the flow to satisfy electrical and "
         "manufacturing requirements that have no representation at RTL at "
         "all. Seeing that ratio made concrete something that is easy to "
         "read past in a textbook: physical design is not a mechanical "
         "translation of a netlist, it is a separate engineering problem."
         % ("{:,}".format(F.OL_TOTAL_CELLS), "{:,}".format(F.OL_CELL_COUNT),
            "{:,}".format(F.OL_TOTAL_CELLS - F.OL_CELL_COUNT))),
        ("h3", "4.2.5  Two tools are better than one"),
        ("p",
         "Running both a commercial and an open-source flow was more work "
         "and repeatedly worth it. Vivado and Yosys agreeing exactly on %d "
         "flip-flops is a much stronger statement than either tool's number "
         "alone, because the agreement cannot be an artefact of a shared "
         "implementation. The same reasoning applies to the two "
         "verification environments."
         % F.YOSYS_FF),

        ("h2", "4.3  Limitations"),
        ("p",
         "The limitations of the work should be stated as plainly as the "
         "results."),
        ("bul", [
            "**No hardware demonstration.** No FPGA board was available, so "
            "the design is verified in simulation and implemented through "
            "synthesis and place-and-route, but has never run on a physical "
            "device. The timing and area figures come from the "
            "implementation tools and are reliable as such, but they are "
            "not a measurement of a running circuit.",
            "**Unsigned arithmetic only.** Signed operands are not "
            "supported.",
            "**The design is not optimised.** All four units compute on "
            "every operation, whether their result is used or not. This "
            "wastes dynamic power and area. It was a deliberate choice to "
            "keep the control logic simple, but it is not what a "
            "power-conscious design would do.",
            "**Ripple structures throughout.** The adder, the subtractor "
            "and every row of the multiplier are ripple structures, which "
            "are the simplest and the slowest of the available options.",
            "**One antenna violation remains** in the physical "
            "implementation, as discussed in Section 3.10.3. It is a "
            "manufacturing-margin issue rather than a functional error, but "
            "it is not zero.",
            "**No formal verification.** Equivalence is established by "
            "exhaustive simulation, which is complete for this design but "
            "would not scale to a wider datapath.",
        ]),

        ("h2", "4.4  Future scope"),
        ("p",
         "The work suggests a number of extensions, roughly in order of "
         "increasing effort."),
        ("h3", "4.4.1  Faster adder structures"),
        ("p",
         "The ripple-carry adder has a delay proportional to the operand "
         "width, because each stage waits for the previous carry. A "
         "**carry-lookahead adder** computes generate and propagate terms in "
         "parallel and produces all carries in logarithmic depth, at the "
         "cost of more gates and higher fan-out. A **carry-select adder** "
         "computes each block's sum twice, once for each possible incoming "
         "carry, and selects between them when the real carry arrives, "
         "trading roughly double the area for close to half the delay. "
         "Substituting either one would be a drop-in replacement for the "
         "`ripple_carry_adder` module, since the port list would not change, "
         "and the existing exhaustive regression would verify the "
         "replacement immediately. That last point is the practical value of "
         "having built the verification environment first."),
        ("h3", "4.4.2  Faster multiplier structures"),
        ("p",
         "The array multiplier adds its partial products in a linear chain "
         "of rows, so its delay grows with the operand width. A "
         "**carry-save adder** tree keeps sum and carry separate through the "
         "intermediate stages and resolves them only once at the end, "
         "eliminating all but one carry propagation. A **Wallace tree** or "
         "**Dadda tree** arranges those carry-save stages to reduce the "
         "partial product matrix in logarithmic depth. **Booth encoding** "
         "attacks the problem from the other side by halving the number of "
         "partial products. For an 8-bit multiplier these techniques are "
         "largely academic, but at 32 or 64 bits they are the difference "
         "between a usable and an unusable design."),
        ("h3", "4.4.3  Pipelining"),
        ("p",
         "The present design retires an addition in one clock cycle, which "
         "means the clock period must accommodate the entire combinational "
         "path. Inserting pipeline registers would break those paths into "
         "shorter stages, allowing a much higher clock frequency at the cost "
         "of latency and additional registers. For the multiplier, a natural "
         "split would place a register between groups of accumulation rows. "
         "A pipelined design would also need the handshake extended to "
         "handle several operations in flight at once, which is a useful "
         "exercise in its own right."),
        ("h3", "4.4.4  Higher-radix and SRT division"),
        ("p",
         "The restoring divider produces one quotient bit per clock, so an "
         "8-bit division takes eight cycles and a 32-bit division would take "
         "thirty-two. **Non-restoring division** avoids the restore step and "
         "is slightly cheaper. **Radix-4 or radix-8 SRT division** produces "
         "two or three quotient bits per cycle by using a redundant quotient "
         "digit set and a small lookup table to choose the digit, which is "
         "how division is implemented in commercial processors. Since the "
         "divider is the only multi-cycle block, it sets the worst-case "
         "latency of the whole calculator, so this is where latency "
         "improvement would be most visible."),
        ("h3", "4.4.5  Signed arithmetic"),
        ("p",
         "Extending to two's-complement operands would require sign "
         "extension on the inputs, overflow detection in place of the simple "
         "carry and borrow flags, Booth encoding or sign correction in the "
         "multiplier, and sign handling around the divider, which would "
         "most simply be done by taking magnitudes and fixing the signs "
         "afterwards. The verification environment would need its reference "
         "model updated, but its structure would be unchanged."),
        ("h3", "4.4.6  Power optimisation"),
        ("p",
         "Two straightforward measures would reduce dynamic power "
         "substantially. **Operand isolation** places AND gates on the "
         "inputs of the unused arithmetic units so that their internal nodes "
         "do not toggle when their result is not selected; given that the "
         "multiplier is the largest block and is used for one opcode in "
         "four, this alone would remove a large fraction of the switching. "
         "**Clock gating** would stop the clock to the divider's registers "
         "except during a division. Both are standard techniques and both "
         "would be visible in a re-run of the power analysis, making this an "
         "attractive follow-on experiment."),
        ("h3", "4.4.7  Design for testability"),
        ("p",
         "Nothing in the present design supports manufacturing test. A real "
         "chip would stitch all %d flip-flops into one or more **scan "
         "chains** so that arbitrary state can be shifted in and observed "
         "after a capture cycle, and would include **built-in self-test** "
         "logic to generate patterns on-chip. Automatic test pattern "
         "generation would then be run to produce a pattern set and measure "
         "fault coverage. Adding scan insertion to the OpenLane flow and "
         "reporting the resulting fault coverage would be a natural "
         "extension and would complete the picture of what it takes to "
         "manufacture a working part."
         % F.UTIL[1][1]),
        ("h3", "4.4.8  Towards an actual tapeout"),
        ("p",
         "The layout produced here passes design rule checking and "
         "layout-versus-schematic. The remaining steps to a physical chip "
         "would be to wrap the core in a pad frame providing electrostatic "
         "discharge protection and bond pads, to resolve the outstanding "
         "antenna violation, to add the test structures described above, and "
         "to submit the design to a multi-project wafer shuttle such as the "
         "Efabless chipIgnite programme, which exists precisely to make "
         "SKY130 fabrication accessible to small projects. The design would "
         "also need to be integrated into a harness such as the Caravel "
         "template, which supplies the management core and the pad ring. "
         "None of these steps is conceptually difficult; they are the "
         "difference between a layout and a chip."),
        ("h3", "4.4.9  Extending the function"),
        ("p",
         "Finally, the calculator itself could be extended: logical "
         "operations, shifts and rotates, comparison operations, modulo "
         "arithmetic, or a small register file and an instruction decoder, "
         "at which point the design would begin to resemble the arithmetic "
         "and logic unit of a simple processor. Since the verification "
         "environment is already structured around an opcode and a reference "
         "model, adding an operation means adding a case to the model and a "
         "coverage bin, which is a small change to a framework that already "
         "works."),

        ("h2", "4.5  Closing remarks"),
        ("p",
         "The circuit designed in this project is not, in itself, "
         "remarkable. An 8-bit calculator is a standard teaching exercise, "
         "and the arithmetic structures used are the ones in every textbook "
         "on computer arithmetic."),
        ("p",
         "What the project attempted was different: to take that ordinary "
         "circuit through the entire professional design flow, and to insist "
         "at every stage on evidence rather than assertion. The result is "
         "that every claim in this report is backed by a tool report "
         "reproduced beside it, that the functional claim is not a sample "
         "but the complete input space, that two independent tool chains "
         "agree on the synthesis result, and that the design ends not as a "
         "waveform but as a layout which a foundry could accept."),
        ("p",
         "Along the way we were wrong about where the critical path would "
         "be, and finding out why taught us more about static timing "
         "analysis than agreeing with ourselves would have. That, more than "
         "any number in Chapter 3, is what we take away from the work."),
    ]
