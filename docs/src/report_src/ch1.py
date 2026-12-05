# -*- coding: utf-8 -*-
"""Chapter 1 - Introduction."""

import facts as F

OPS_ROWS = [[op, enc, meaning, enc_out] for op, enc, meaning, enc_out in F.OPCODES]
TOOL_ROWS = [[n, v, p] for n, v, p in F.TOOLS]


def blocks():
    return [
        ("chapter", 1, "Introduction"),

        ("h2", "1.1  Background"),
        ("p",
         "Every digital system, from a microcontroller in a washing machine to "
         "the processor in a mobile phone, is ultimately a very large "
         "arrangement of transistors switching on and off. No engineer designs "
         "such a system by drawing transistors. Instead the design is "
         "described at a higher level of abstraction and a chain of software "
         "tools translates that description, step by step, down to the "
         "geometry that a semiconductor foundry can actually manufacture. "
         "Learning to work in that chain, and understanding what each step "
         "does to the design, is the central skill of digital VLSI design."),
        ("p",
         "The scale on which this happens is worth pausing over. "
         "Figure [[fig:moore]] plots the transistor count of commercial "
         "integrated circuits from 1970 onwards. The vertical axis is "
         "logarithmic, and the line is close to straight, which is the "
         "observation Gordon Moore made in 1965 and which has held for half "
         "a century: the number of transistors on a chip has roughly doubled "
         "every two years. A design containing billions of devices cannot be "
         "drawn, it can only be described and then compiled, and that is why "
         "the design flow described in this report exists at all."),
        ("fig", "moore", "moores_law.png",
         "Transistor counts of commercial microprocessors, 1970 to 2020, on "
         "a logarithmic scale. Source: Max Roser and Hannah Ritchie, Our "
         "World in Data, via Wikimedia Commons, licensed CC BY 4.0", 4.9),
        ("p",
         "The physical end product of the flow is shown in "
         "Figure [[fig:wafer]]. Designs are manufactured many at a time on "
         "a silicon wafer, then cut into individual dies and packaged. The "
         "cost of the masks and the wafer run is essentially fixed, which "
         "is why a mistake found after manufacture is so expensive and why "
         "so much of the effort in this project goes into verification "
         "before anything is committed."),
        ("fig", "wafer", "silicon_wafers.jpg",
         "Silicon wafers of several diameters, each carrying many copies of "
         "a die. Source: Wikimedia Commons, licensed CC BY-SA 3.0", 3.4),
        ("p",
         "The usual sequence of abstraction levels is: a behavioural or "
         "algorithmic description of what the system should do; a "
         "register-transfer level (RTL) description, which says what data is "
         "stored in registers on each clock edge and what combinational logic "
         "sits between them; a gate-level netlist, which is a list of "
         "primitive logic cells and the wires joining them; and finally a "
         "physical layout, which gives the position and shape of every "
         "polygon on every mask layer. The industry name for the whole "
         "journey, from an RTL description to the layout file that is sent to "
         "the foundry, is the **RTL-to-GDSII flow**, GDSII being the name of "
         "the file format in which layouts are exchanged."),
        ("p",
         "In an undergraduate curriculum, digital design projects most often "
         "stop at the first of these stages. A module is written in Verilog, "
         "a waveform is produced in a simulator, a screenshot of that "
         "waveform is pasted into a report, and the project ends. That is a "
         "legitimate exercise, but it leaves the most interesting half of the "
         "subject untouched. It never answers the questions that make digital "
         "design an engineering discipline rather than a programming one: how "
         "large is this circuit, how fast can it be clocked, how much power "
         "does it burn, and would it actually work if it were built?"),
        ("p",
         "This project was undertaken to answer those questions for a design "
         "small enough to be understood completely. The design is an 8-bit "
         "arithmetic calculator. It is deliberately modest in function, "
         "because the objective was never to build something functionally "
         "impressive. The objective was to take one well-understood circuit "
         "all the way from a text file to a manufacturable layout, and to be "
         "able to justify every number produced along the way."),

        ("h2", "1.2  Why the arithmetic is built from gates"),
        ("p",
         "Verilog provides arithmetic operators. Writing `assign sum = a + b;` "
         "produces a working adder, and a modern synthesis tool will implement "
         "it very efficiently indeed, usually better than a student would. "
         "Given that, it is reasonable to ask why this project builds its "
         "adder out of eight explicitly instantiated full-adder cells instead."),
        ("p",
         "The answer is that the two approaches teach different things. "
         "Writing `a + b` is a statement of **intent**: it tells the tool "
         "what result is wanted and leaves the structure entirely to the "
         "tool. The resulting hardware depends on the vendor, the target "
         "device and the optimisation settings, and the designer has no "
         "direct view of it. Instantiating full adders is a statement of "
         "**structure**: it says exactly which cells exist and exactly how "
         "they are wired. The carry has to ripple from the least significant "
         "stage to the most significant stage because the source code says it "
         "does, and the consequences of that choice, in delay and in area, "
         "are visible and can be measured."),
        ("p",
         "That visibility is what makes the rest of the project meaningful. "
         "When the timing report in Chapter 3 is examined, the delays can be "
         "attributed to structures that are present in the source code by "
         "name. When the layout is inspected, the cell count can be related "
         "back to the number of full adders written down. A design written "
         "with `+`, `-`, `*` and `/` would give better numbers but would not "
         "support that kind of reasoning, because the structure being "
         "measured would not be the structure that was written."),
        ("p",
         "The cell at the bottom of the whole design is the one-bit full "
         "adder of Figure [[fig:fagate]]. It takes two operand bits and a "
         "carry in, and produces a sum bit and a carry out. The sum is the "
         "three-input exclusive-OR of the inputs and the carry out is the "
         "majority function. Two logic equations, five gates; every "
         "arithmetic result in this project is ultimately produced by "
         "arrays of this one cell."),
        ("fig", "fagate", "full_adder_gate.png",
         "Gate-level schematic of a one-bit full adder. Source: Cburnett, "
         "Wikimedia Commons, licensed CC BY-SA 3.0", 4.2),
        ("p",
         "Subtraction uses the companion cell in Figure [[fig:fsgate]]. The "
         "difference bit is formed the same way as the sum bit, but the "
         "borrow term differs: a borrow is produced when the minuend bit is "
         "0 and either the subtrahend bit or the incoming borrow is 1. "
         "Section 2.7 shows that choosing a borrow-based subtractor rather "
         "than the usual two's-complement trick pays for itself inside the "
         "divider."),
        ("fig", "fsgate", "full_sub_gate.png",
         "Gate-level schematic of a one-bit full subtractor. Source: "
         "Tunamir18, Wikimedia Commons, licensed CC BY-SA 3.0", 4.2),
        ("p",
         "Accordingly, the four arithmetic operations in this design are "
         "implemented structurally. Addition uses a ripple-carry adder built "
         "from %d full adders. Subtraction uses a ripple-borrow subtractor "
         "built from %d full subtractors. Multiplication uses a "
         "combinational array multiplier containing a %d-gate AND array and "
         "seven rows of ripple-carry adders, which is %d further full adders. "
         "Division uses a sequential restoring divider that reuses the "
         "ripple-borrow subtractor as both its trial-subtraction unit and its "
         "magnitude comparator. The only arithmetic operator that survives "
         "anywhere in the synthesisable source is a decrement on the "
         "divider's four-bit iteration counter, which is control logic and "
         "not part of the datapath."
         % (F.WIDTH, F.WIDTH, F.WIDTH * F.WIDTH, F.FULL_ADDERS_IN_MUL)),

        ("h2", "1.3  Review of arithmetic hardware structures"),
        ("p",
         "The arithmetic structures used in this project are not new. Each "
         "of them has a standard treatment in the literature on computer "
         "arithmetic, and the choice made at each point in the design was a "
         "choice between known alternatives. This section reviews those "
         "alternatives briefly, both to place the design in context and to "
         "explain why the simplest option was chosen in each case."),

        ("h3", "1.3.1  Addition"),
        ("p",
         "Binary addition is the foundation of the other three operations, "
         "and the trade-off between the speed and the cost of an adder is "
         "one of the oldest subjects in the field. Parhami [5] and Koren [6] "
         "both treat the family of adder structures systematically. The "
         "**ripple-carry adder** chains full adders so that each stage waits "
         "for the carry from the stage below; its cost grows linearly with "
         "the operand width and so does its delay, which makes it the "
         "cheapest and the slowest member of the family. The "
         "**carry-lookahead adder** computes generate and propagate signals "
         "for each bit position and combines them in a tree so that all "
         "carries are available after a delay proportional to the logarithm "
         "of the width, at the cost of considerably more logic and higher "
         "fan-out. Intermediate structures such as the **carry-select** and "
         "**carry-skip** adders trade area for delay in smaller steps."),
        ("fig", "rcagate", "ripple_adder.png",
         "A four-bit ripple-carry adder. The carry out of each stage is the "
         "carry in of the next, so the most significant sum bit is not valid "
         "until the carry has propagated through every stage. Source: "
         "Cburnett, Wikimedia Commons, licensed CC BY-SA 3.0", 5.1),
        ("p",
         "For an 8-bit datapath the absolute difference between these "
         "options is small, and the ripple-carry structure has the "
         "pedagogical advantage that its critical path is visible in the "
         "source code as a chain of named wires. It was chosen for that "
         "reason rather than for its performance, and Section 4.4.1 "
         "identifies the substitution of a faster adder as the most "
         "immediate extension of the work."),

        ("h3", "1.3.2  Multiplication"),
        ("p",
         "Binary multiplication reduces to generating partial products and "
         "summing them. The partial products themselves are trivial, since "
         "each is the multiplicand gated by one bit of the multiplier, so "
         "the entire design question is how the summation is organised [5]."),
        ("p",
         "The **array multiplier** used here sums the partial products in a "
         "linear chain of adder rows. It is regular, easy to lay out and "
         "easy to reason about, but its delay grows linearly with the "
         "operand width because each row waits for the one above. Wallace "
         "[10] showed in 1964 that the partial products can instead be "
         "reduced in a tree of carry-save adders, which keeps sum and carry "
         "separate through the intermediate stages and defers carry "
         "propagation to a single final addition, giving a delay "
         "proportional to the logarithm of the width. Dadda [11] later "
         "refined the scheduling of that reduction to use fewer adder cells "
         "for the same depth. Booth [12] attacked the problem from the other "
         "direction by recoding the multiplier so that runs of ones are "
         "replaced by a single addition and subtraction, roughly halving the "
         "number of partial products for typical operands; modern "
         "implementations generally combine radix-4 Booth recoding with a "
         "Wallace or Dadda reduction tree."),
        ("fig", "wallace", "wallace_tree.png",
         "An 8 by 8 Wallace tree. Each layer compresses the partial product "
         "matrix with carry-save adders, so the depth grows with the "
         "logarithm of the operand width rather than linearly as in the "
         "array multiplier used here. Source: Katariarra, Wikimedia "
         "Commons, licensed CC BY-SA 4.0", 3.6),
        ("p",
         "The array structure was chosen here because it is built from the "
         "same ripple-carry adder already written for the ADD operation, "
         "which keeps the whole datapath reducible to two gate-level cells. "
         "That reuse is visible in the elaborated schematic in Chapter 2 and "
         "is the reason the design contains so few distinct modules."),

        ("h3", "1.3.3  Division"),
        ("p",
         "Division has no cheap combinational form and is normally performed "
         "iteratively. The **restoring** algorithm used in this project is "
         "the direct hardware analogue of long division: shift, subtract on "
         "trial, and restore the previous remainder if the subtraction went "
         "negative. The **non-restoring** variant, which avoids the restore "
         "step by allowing a negative partial remainder and correcting at "
         "the end, was described by Tocher [14] and is slightly cheaper for "
         "the same latency."),
        ("p",
         "Both produce one quotient bit per iteration. Robertson [13] "
         "introduced the class of methods now known as SRT division, in "
         "which a redundant quotient digit set allows the next digit to be "
         "chosen from an approximation of the partial remainder rather than "
         "an exact comparison. This permits higher radices, so that two or "
         "more quotient bits are produced per cycle, and it is the basis of "
         "the dividers used in commercial processors [5], [6]. The cost is a "
         "quotient-digit selection table and a more complex correction step."),
        ("p",
         "The restoring algorithm was chosen for this design because its "
         "iteration maps onto the subtractor that already exists for the SUB "
         "operation, and because the comparison it needs is available for "
         "free as the borrow output of that subtractor. Section 2.7 "
         "describes that reuse in detail. Section 4.4.4 identifies "
         "higher-radix division as the extension that would most reduce the "
         "latency of the calculator."),

        ("h3", "1.3.4  Design and verification practice"),
        ("p",
         "On the language and methodology side, the Verilog constructs used "
         "throughout this project are defined in IEEE Std 1364 [1], and the "
         "structural and behavioural styles are treated at length by "
         "Palnitkar [3] and Ciletti [4]. For verification, the Universal "
         "Verification Methodology [18] is the industry standard for large "
         "designs; Section 2.10.2 explains why a lighter-weight framework "
         "was chosen for a block of this size while keeping the same "
         "component structure."),
        ("p",
         "For the implementation side of the flow, the treatment of static "
         "timing analysis by Bhasker and Chadha [29] and of physical design "
         "by Kahng et al. [30] were the principal references, and Weste and "
         "Harris [7] provided the standard-cell and layout background. The "
         "specific tool behaviour relied on in Chapter 2 is documented in "
         "the Vivado synthesis and constraints user guides [15], [16]."),

        ("h2", "1.4  Problem statement"),
        ("p",
         "To design, verify and physically implement an 8-bit arithmetic "
         "calculator in Verilog HDL, in which addition, subtraction, "
         "multiplication and division are realised structurally from "
         "gate-level full-adder and full-subtractor cells rather than from "
         "built-in arithmetic operators, and to carry that design through the "
         "complete RTL-to-GDSII flow so that the functional, timing, area and "
         "power characteristics of the resulting circuit can be measured and "
         "explained rather than assumed."),

        ("h2", "1.5  Objectives"),
        ("p", "The project set itself eight objectives."),
        ("num", [
            "Specify the calculator as a synchronous block with a clean "
            "request/acknowledge interface, a defined result encoding and a "
            "complete set of status flags, including correct behaviour for "
            "division by zero and for unrecognised opcodes.",
            "Describe all four arithmetic units structurally in Verilog, "
            "building everything above the single-bit cells by parameterised "
            "`generate` constructs so that the width is not hard-coded.",
            "Verify the design functionally in an industry-standard "
            "simulator using a self-checking testbench, so that correctness "
            "is decided by the testbench and not by visual inspection of a "
            "waveform.",
            "Build a second, independent verification environment in Python "
            "with the cocotb framework, driving an open-source simulator and "
            "checking every result against a reference model written with "
            "the operators the design itself refuses to use.",
            "Prove correctness exhaustively rather than by sampling, by "
            "sweeping all %s operand pairs for each of the four operations, "
            "and measure functional coverage to show that the interesting "
            "corner cases were actually exercised."
            % "{:,}".format(F.OPERAND_PAIRS),
            "Synthesise the design for an FPGA target in Xilinx Vivado, "
            "constrain it with a real clock, and obtain resource "
            "utilisation, static timing analysis and power estimation "
            "results; then repeat synthesis in the open-source tool Yosys as "
            "an independent cross-check.",
            "Re-run the complete functional regression against the "
            "post-synthesis gate-level netlist, to demonstrate that "
            "synthesis preserved the behaviour of the RTL.",
            "Carry the design through a full physical implementation flow on "
            "an open process design kit, obtaining a routed layout with a "
            "GDSII stream-out that passes design rule checking and "
            "layout-versus-schematic comparison.",
        ]),

        ("h2", "1.6  Scope and limitations"),
        ("p",
         "The boundaries of the work were fixed at the start, and it is "
         "worth stating them plainly rather than leaving them to be inferred."),
        ("h3", "1.6.1  What is included"),
        ("bul", [
            "Unsigned 8-bit operands for all four operations. The result is "
            "16 bits wide, which is sufficient to hold the exact product and "
            "to carry the quotient and remainder side by side, so no result "
            "is ever truncated.",
            "A complete, self-checking verification flow at RTL and at gate "
            "level, including an exhaustive operand sweep.",
            "FPGA synthesis with timing closure at 100 MHz, including "
            "constraint writing, together with resource, timing and power "
            "reporting.",
            "A complete ASIC physical implementation on the SkyWater SKY130 "
            "130 nm process, through floorplanning, power distribution, "
            "placement, clock tree synthesis, routing, parasitic extraction, "
            "sign-off timing, layout generation and physical verification.",
        ]),
        ("h3", "1.6.2  What is excluded, and why"),
        ("bul", [
            "**No FPGA board demonstration.** No development board was "
            "available to the team and one could not be arranged within the "
            "project period. The design is therefore verified in simulation "
            "and implemented through synthesis, but is not downloaded to "
            "silicon. This does not weaken the timing or area results, which "
            "come from the implementation tools rather than from a board, "
            "but it does mean there is no live hardware demonstration.",
            "**No signed arithmetic.** Two's-complement operands would "
            "roughly double the verification space and would require sign "
            "extension and overflow logic in every unit. The structural "
            "approach is identical, so nothing conceptual is lost, and "
            "signed support is identified in Chapter 4 as the most natural "
            "extension.",
            "**No floating point.** Out of scope for a minor project at this "
            "level.",
            "**No fabrication.** The flow produces a GDSII file that passes "
            "the physical checks a foundry would apply, but submitting a "
            "design to a multi-project wafer shuttle involves cost and lead "
            "times far beyond a one-semester project. What is produced is a "
            "layout that is ready for that step, not a packaged chip.",
            "**No formal equivalence checking.** Equivalence between RTL and "
            "the synthesised netlist is established by re-running the "
            "exhaustive functional regression on the netlist, which for a "
            "design of this size covers the entire input space, rather than "
            "by a formal equivalence-checking tool.",
        ]),

        ("h2", "1.7  The RTL-to-GDSII design flow"),
        ("p",
         "Because the whole project is organised around this flow, it is "
         "described here in outline; each stage is then treated in detail at "
         "the point in Chapter 2 where it was carried out."),
        ("h3", "1.7.1  Design entry and elaboration"),
        ("p",
         "The design is written as Verilog source files. **Elaboration** is "
         "the step in which the tool reads those files, resolves parameters, "
         "expands `generate` loops into concrete instances, connects the "
         "hierarchy and builds an internal representation of the circuit. The "
         "elaborated design is still technology-independent: it contains "
         "generic adders, multiplexers and registers, not cells from any "
         "particular library. Viewing the elaborated schematic is the first "
         "honest check that the structure written in the source is the "
         "structure the tool understood."),
        ("h3", "1.7.2  Functional verification"),
        ("p",
         "Simulation applies stimulus to the design and checks the responses. "
         "The important distinction is between a testbench that merely "
         "produces a waveform for a human to inspect and a **self-checking** "
         "testbench that contains an independent model of the correct answer "
         "and fails automatically on any mismatch. Only the latter scales: no "
         "engineer can inspect %s results by eye. Both verification "
         "environments in this project are self-checking."
         % "{:,}".format(F.EXHAUSTIVE_OPS)),
        ("h3", "1.7.3  Logic synthesis"),
        ("p",
         "Synthesis translates the elaborated RTL into a netlist of cells "
         "drawn from a specific technology library, optimising for area, "
         "speed or a balance of the two. For an FPGA the library consists of "
         "look-up tables, flip-flops, carry chains and block RAMs; for an "
         "ASIC it consists of standard cells such as NAND, NOR, inverter, "
         "multiplexer and flip-flop in a range of drive strengths. The same "
         "RTL produces very different netlists for the two targets, which is "
         "why this project synthesises for both."),
        ("h3", "1.7.4  Static timing analysis"),
        ("p",
         "Static timing analysis computes the delay of every path between "
         "registers and compares it against the clock period, without "
         "requiring any stimulus. Its central output is **slack**: the "
         "difference between the time a signal is required to arrive and the "
         "time it actually arrives. Positive slack means the path meets "
         "timing; negative slack means it fails. The path with the least "
         "slack is the **critical path**, and it alone determines the maximum "
         "clock frequency. Static timing analysis only produces meaningful "
         "numbers if the design is constrained; an unconstrained design "
         "reports no timing at all, as Chapter 2 demonstrates."),
        ("h3", "1.7.5  Floorplanning, placement and routing"),
        ("p",
         "Physical implementation begins by fixing the size and shape of the "
         "die and the position of the input and output pins, then building "
         "the power distribution network that carries supply and ground to "
         "every cell. Placement assigns a legal physical position to each "
         "standard cell, trying to keep connected cells close together. Clock "
         "tree synthesis then builds a buffer tree that delivers the clock to "
         "every flip-flop with as little skew as possible. Routing finally "
         "connects every pin on every cell using the available metal layers, "
         "obeying the spacing and width rules of the process."),
        ("h3", "1.7.6  Sign-off and stream-out"),
        ("p",
         "After routing, the parasitic resistance and capacitance of the real "
         "wires are extracted and timing is re-analysed with those values, "
         "which is far more accurate than the pre-route estimate. Two "
         "physical checks then decide whether the layout is manufacturable. "
         "**Design rule checking** verifies that no geometry violates the "
         "foundry's rules for minimum width, spacing, enclosure and density. "
         "**Layout-versus-schematic** extracts a netlist from the layout "
         "geometry and compares it device by device and net by net against "
         "the netlist that was supposed to be implemented. Only when both are "
         "clean is the layout streamed out to a GDSII file."),

        ("h2", "1.8  Design methodology"),
        ("p",
         "The work was carried out bottom-up for the design and top-down for "
         "the verification. The single-bit full adder and full subtractor "
         "were written and checked first, then the eight-bit adder and "
         "subtractor built from them, then the multiplier and divider, and "
         "finally the top-level control. At each level the block was "
         "simulated before the next level was attempted, so that when a "
         "failure occurred it could only have been caused by the layer just "
         "added. Verification, by contrast, was written against the "
         "top-level specification from the beginning, so the reference model "
         "never had any knowledge of how the arithmetic was implemented "
         "internally."),
        ("p",
         "An explicit rule was adopted for the report: no number is quoted "
         "that is not visible in a tool report or console transcript "
         "reproduced in the same chapter. Where a figure shows a result, the "
         "code or command that produced it is shown with it. This is why the "
         "report contains a large number of screenshots; they are evidence, "
         "not decoration."),

        ("h2", "1.9  Tools used"),
        ("p",
         "The project uses one commercial tool chain and one open-source "
         "tool chain, deliberately. Running both means that every major "
         "result is obtained twice by independent software, which is a much "
         "stronger statement than a single result from a single tool."),
        ("tbl", "tools", "Software tools used in the project and their role",
         ["Tool", "Version", "Role in this project"],
         TOOL_ROWS, [1.5, 1.0, 3.6]),
        ("p",
         "Xilinx Vivado [15], [16] was used for design entry, elaboration, "
         "simulation, synthesis, timing and power analysis against an "
         "Artix-7 FPGA target, whose logic resources are described in [17]. "
         "The open-source chain, driven from a terminal and an editor, "
         "provided the Python verification environment built on cocotb [19] "
         "and Icarus Verilog [20], the independent synthesis cross-check in "
         "Yosys [21], and the entire physical implementation flow. That flow "
         "is OpenLane [23], [28], which orchestrates OpenROAD [22] for "
         "floorplanning, placement, clock tree synthesis, routing and "
         "timing, Magic [24] for layout and design rule checking, Netgen "
         "[25] for layout-versus-schematic comparison and KLayout [26] for "
         "an independent stream-out, all targeting the SkyWater SKY130 "
         "process design kit [27]. General background on standard-cell "
         "implementation is given by Smith [9] and Weste and Harris [7], and "
         "the power model used in Section 3.7 follows the treatment in "
         "Rabaey et al. [8]."),

        ("h2", "1.10  Specification summary"),
        ("p",
         "For reference, the externally visible behaviour of the calculator "
         "is summarised in Table [[tbl:ops]]. The interface and the handshake "
         "protocol are specified fully in Section 2.1."),
        ("tbl", "ops", "Operations supported by the calculator",
         ["Operation", "Opcode", "Computes", "Result encoding"],
         OPS_ROWS, [1.1, 0.9, 1.6, 2.5]),

        ("h2", "1.11  Organisation of the report"),
        ("p",
         "**Chapter 2** describes the implementation: the specification and "
         "interface, the structural design of each arithmetic unit from the "
         "single-bit cells upwards, the two verification environments, and "
         "the synthesis and physical implementation setup. **Chapter 3** "
         "presents and discusses the measured results, with the tool output "
         "that produced each one. **Chapter 4** draws conclusions against the "
         "objectives listed in Section 1.5 and sets out the future scope. "
         "The appendices contain the complete source code, the verification "
         "code, the constraint and configuration files, and the commands "
         "needed to reproduce every result."),
    ]
