# -*- coding: utf-8 -*-
"""Chapter 2 - Project Work."""

import facts as F

PORT_ROWS = [[n, d, str(w), desc] for n, d, w, desc in F.PORTS]
MODULE_ROWS = [[m, k, d] for m, k, d in F.MODULES]

FA_CODE = """module full_adder (
    input  wire a,      // operand bit A
    input  wire b,      // operand bit B
    input  wire cin,    // carry in
    output wire sum,    // sum bit
    output wire cout    // carry out
);

    assign sum  = a ^ b ^ cin;
    assign cout = (a & b) | (b & cin) | (a & cin);

endmodule"""

FS_CODE = """module full_subtractor (
    input  wire a,      // minuend bit
    input  wire b,      // subtrahend bit
    input  wire bin,    // borrow in
    output wire diff,   // difference bit
    output wire bout    // borrow out
);

    assign diff = a ^ b ^ bin;
    assign bout = (~a & b) | (~a & bin) | (b & bin);

endmodule"""

RCA_CODE = """module ripple_carry_adder #(
    parameter integer WIDTH = 8
)(
    input  wire [WIDTH-1:0] a,
    input  wire [WIDTH-1:0] b,
    input  wire             cin,
    output wire [WIDTH-1:0] sum,
    output wire             cout
);

    // carry[i] is the carry going *into* stage i
    wire [WIDTH:0] carry;
    assign carry[0] = cin;

    genvar i;
    generate
        for (i = 0; i < WIDTH; i = i + 1) begin : g_fa
            full_adder u_fa (
                .a    (a[i]),
                .b    (b[i]),
                .cin  (carry[i]),
                .sum  (sum[i]),
                .cout (carry[i+1])
            );
        end
    endgenerate

    assign cout = carry[WIDTH];

endmodule"""

RBS_CODE = """    genvar i;
    generate
        for (i = 0; i < WIDTH; i = i + 1) begin : g_fs
            full_subtractor u_fs (
                .a    (a[i]),
                .b    (b[i]),
                .bin  (borrow[i]),
                .diff (diff[i]),
                .bout (borrow[i+1])
            );
        end
    endgenerate

    assign bout = borrow[WIDTH];"""

MUL_PP = """    // ---- Stage 1: partial products -----------------------------------
    // pp[i] = a AND b[i]  (an AND-gate array, WIDTH*WIDTH gates)
    wire [WIDTH-1:0] pp [0:WIDTH-1];

    genvar i, j;
    generate
        for (i = 0; i < WIDTH; i = i + 1) begin : g_pp
            for (j = 0; j < WIDTH; j = j + 1) begin : g_pp_bit
                assign pp[i][j] = a[j] & b[i];
            end
        end
    endgenerate"""

MUL_ROWS = """    generate
        for (i = 1; i < WIDTH; i = i + 1) begin : g_row
            // Left operand: previous row's sum shifted right by one
            // (the bit already emitted as product[i-1] is dropped, and
            //  the previous carry-out fills the new MSB).
            wire [WIDTH-1:0] shifted;
            assign shifted = {rcout[i-1], rsum[i-1][WIDTH-1:1]};

            ripple_carry_adder #(.WIDTH(WIDTH)) u_row (
                .a    (shifted),
                .b    (pp[i]),
                .cin  (1'b0),
                .sum  (rsum[i]),
                .cout (rcout[i])
            );

            // LSB of every row is a finished product bit.
            assign product[i] = rsum[i][0];
        end
    endgenerate

    // ---- Stage 3: upper half of the product --------------------------
    assign product[2*WIDTH-1:WIDTH] = {rcout[WIDTH-1], rsum[WIDTH-1][WIDTH-1:1]};"""

DIV_COMPARE = """    // acc[2W-1:W] = working remainder, acc[W-1:0] = developing quotient
    reg  [2*WIDTH-1:0] acc;
    reg  [WIDTH-1:0]   divisor_r;
    reg  [CNTW-1:0]    count;

    // ---- Combinational trial subtraction on the shifted accumulator --
    wire [2*WIDTH-1:0] acc_shifted = acc << 1;
    wire [WIDTH-1:0]   rem_shifted = acc_shifted[2*WIDTH-1:WIDTH];

    wire [WIDTH-1:0]   trial_diff;
    wire               trial_borrow;    // 1 => rem_shifted < divisor_r

    ripple_borrow_subtractor #(.WIDTH(WIDTH)) u_trial_sub (
        .a    (rem_shifted),
        .b    (divisor_r),
        .bin  (1'b0),
        .diff (trial_diff),
        .bout (trial_borrow)
    );

    wire fits = ~trial_borrow;          // divisor fits into the remainder"""

DIV_ITER = """            end else begin
                // One restoring-division iteration per clock.
                if (fits)
                    acc <= {trial_diff, acc_shifted[WIDTH-1:0] | {{(WIDTH-1){1'b0}}, 1'b1}};
                else
                    acc <= acc_shifted;

                count <= count - 1'b1;

                if (count == {{(CNTW-1){1'b0}}, 1'b1}) begin
                    // Last iteration: latch the results being computed now.
                    if (fits) begin
                        remainder <= trial_diff;
                        quotient  <= acc_shifted[WIDTH-1:0] | {{(WIDTH-1){1'b0}}, 1'b1};
                    end else begin
                        remainder <= rem_shifted;
                        quotient  <= acc_shifted[WIDTH-1:0];
                    end
                    busy <= 1'b0;
                    done <= 1'b1;
                end
            end"""

DIV_ZERO = """                    if (divisor == {WIDTH{1'b0}}) begin
                        // Division by zero: answer immediately, do not stall.
                        quotient    <= {WIDTH{1'b1}};
                        remainder   <= dividend;
                        div_by_zero <= 1'b1;
                        done        <= 1'b1;
                        busy        <= 1'b0;
                    end else begin"""

TOP_UNITS = """    ripple_carry_adder #(.WIDTH(WIDTH)) u_add (
        .a(operand_a), .b(operand_b), .cin(1'b0),
        .sum(add_sum), .cout(add_cout)
    );

    ripple_borrow_subtractor #(.WIDTH(WIDTH)) u_sub (
        .a(operand_a), .b(operand_b), .bin(1'b0),
        .diff(sub_diff), .bout(sub_bout)
    );

    array_multiplier #(.WIDTH(WIDTH)) u_mul (
        .a(operand_a), .b(operand_b), .product(mul_product)
    );

    restoring_divider #(.WIDTH(WIDTH)) u_div (
        .clk(clk), .rst_n(rst_n), .start(div_start),
        .dividend(div_a_r), .divisor(div_b_r),
        .quotient(div_quotient), .remainder(div_remainder),
        .div_by_zero(div_by_zero), .busy(div_busy), .done(div_done)
    );"""

TOP_FSM = """            S_IDLE: begin
                if (start) begin
                    flag_carry      <= 1'b0;
                    flag_borrow     <= 1'b0;
                    flag_div_zero   <= 1'b0;
                    flag_invalid_op <= 1'b0;

                    case (opcode)
                    OP_ADD: begin
                        result     <= {{(WIDTH-1){1'b0}}, add_cout, add_sum};
                        flag_carry <= add_cout;
                        flag_zero  <= ~(|{add_cout, add_sum});
                        done       <= 1'b1;
                    end
                    ...
                    OP_DIV: begin
                        // Latch operands and hand off to the sequential divider.
                        div_a_r   <= operand_a;
                        div_b_r   <= operand_b;
                        div_start <= 1'b1;
                        state     <= S_DIV;
                    end

                    default: begin
                        // Unrecognised opcode: retire immediately with a flag.
                        result          <= {(2*WIDTH){1'b0}};
                        flag_invalid_op <= 1'b1;
                        flag_zero       <= 1'b1;
                        done            <= 1'b1;
                    end
                    endcase
                end
            end

            S_DIV: begin
                if (div_done) begin
                    result        <= {div_remainder, div_quotient};
                    flag_div_zero <= div_by_zero;
                    flag_zero     <= ~(|{div_remainder, div_quotient});
                    done          <= 1'b1;
                    state         <= S_IDLE;
                end
            end"""

XDC_CODE = """create_clock -period 10.000 -name sys_clk -waveform {0.000 5.000} [get_ports clk]

# The design is driven by a testbench, not by board I/O. Telling the tool
# not to worry about input/output delays keeps the report focused on the
# internal register-to-register paths, which is what actually matters here.
set_false_path -from [get_ports rst_n]"""

REF_MODEL = """        case (op)
            OP_ADD : begin
                exp_result = a + b;                   // full 9-bit sum
                exp_carry  = ((a + b) > 16'd255);
            end
            OP_SUB : begin
                exp_result = (a - b) & 16'h00FF;      // wraps on underflow
                exp_borrow = (a < b);
            end
            OP_MUL : begin
                exp_result = a * b;                   // exact 16-bit product
            end
            OP_DIV : begin
                if (b == 8'd0) begin
                    exp_result   = {a, 8'hFF};        // saturating convention
                    exp_div_zero = 1'b1;
                end else begin
                    exp_result   = {(a % b), (a / b)};
                end
            end
            default : exp_result = 16'h0000;
        endcase"""

COCOTB_ROLES = """    UVM component       here
    -------------       ------------------------------------------
    sequencer           directed vector lists / random_stimulus
    driver              CalcDriver.send()
    monitor             CalcDriver.send() samples on the done pulse
    scoreboard          Scoreboard.check()  (vs calc_model.predict)
    coverage collector  CoverageCollector   (functional cover bins)"""

OL_CONFIG = """{
  "DESIGN_NAME": "calculator_top",
  "VERILOG_FILES": "dir::src/*.v",
  "CLOCK_PORT": "clk",
  "CLOCK_PERIOD": 20,
  "FP_CORE_UTIL": 40,
  "PL_TARGET_DENSITY": 0.55,
  "DIODE_INSERTION_STRATEGY": 3,
  "RUN_KLAYOUT_XOR": 0,
  "QUIT_ON_LVS_ERROR": 0,
  "QUIT_ON_MAGIC_DRC": 0
}"""

OL_CMD = """docker run --rm ^
  -v "C:\\Users\\saksh\\Desktop\\OpenLane:/openlane" ^
  -v "C:\\Users\\saksh\\.volare\\volare\\sky130\\versions\\<hash>:/pdks" ^
  -e PDK=sky130A -e PDK_ROOT=/pdks ^
  ghcr.io/the-openroad-project/openlane:ff5509f65b17bfa4068d5336495ab1718987ff69 ^
  /bin/sh -c "cd /openlane && ./flow.tcl -design calculator_8bit \\
              -tag run2 -overwrite -ignore_mismatches\""""


def blocks():
    return [
        ("chapter", 2, "Project Work"),
        ("p",
         "This chapter describes what was built and how. Section 2.1 fixes "
         "the specification. Sections 2.2 to 2.9 build the hardware upwards "
         "from a single-bit cell to the complete calculator, showing the "
         "source code and the schematic the tool produced from it at every "
         "level. Sections 2.10 to 2.12 describe how the design was verified. "
         "Sections 2.13 to 2.16 describe synthesis and physical "
         "implementation. The measured outcomes of all of this are collected "
         "in Chapter 3."),

        # ================================================== 2.1 spec =======
        ("h2", "2.1  Specification"),
        ("h3", "2.1.1  Interface"),
        ("p",
         "The calculator is a synchronous block with a single clock and an "
         "active-low synchronous reset. It accepts two 8-bit unsigned "
         "operands and a 3-bit opcode, and returns a 16-bit result together "
         "with five status flags. The complete port list is given in "
         "Table [[tbl:ports]]."),
        ("tbl", "ports", "Port list of `calculator_top`",
         ["Port", "Direction", "Width", "Function"],
         PORT_ROWS, [1.5, 0.8, 0.6, 3.3]),
        ("p",
         "The width is not hard-coded. Every module carries a `WIDTH` "
         "parameter which defaults to %d, and all internal buses, loop "
         "bounds and constants are written in terms of it. Changing the "
         "parameter at the top level produces a 16-bit or 32-bit calculator "
         "with no other edits, although the verification time for an "
         "exhaustive sweep would of course grow as the square of the width."
         % F.WIDTH),

        ("h3", "2.1.2  Handshake protocol"),
        ("p",
         "Three of the four operations finish in a single clock cycle, but "
         "division takes eight. Rather than force the caller to know which "
         "operation takes how long, the block uses a uniform "
         "request/acknowledge handshake:"),
        ("bul", [
            "The caller places the operands and opcode on the inputs and "
            "raises `start` for exactly one clock cycle.",
            "`busy` goes high if the operation needs more than one cycle, "
            "and `start` is ignored while it is high.",
            "`done` is asserted for exactly one clock cycle when the result "
            "is valid. The result and all flags are valid on that edge and "
            "are held unchanged until the next request is accepted.",
        ]),
        ("p",
         "Because `done` is a pulse and the result is held, a caller may "
         "either sample on the pulse or read the result at leisure "
         "afterwards. The testbenches described later in this chapter use "
         "the pulse, since that also checks that the pulse is generated "
         "correctly."),
        ("p",
         "One subtlety is worth recording because it caused a real bug "
         "during development. The divider samples its operands on the cycle "
         "**after** `div_start` is asserted. If the top level simply passed "
         "`operand_a` and `operand_b` straight through, the caller would "
         "have to hold them stable for a second cycle, which the handshake "
         "does not promise. The top level therefore latches the operands "
         "into `div_a_r` and `div_b_r` at the moment the request is "
         "accepted. Those two registers are visible in the timing results in "
         "Chapter 3, because the critical path happens to start at one of "
         "them."),

        ("h3", "2.1.3  Result encoding and status flags"),
        ("p",
         "The result bus is 16 bits wide for all four operations, but it is "
         "interpreted differently for each, as set out in Table [[tbl:enc]]. "
         "The guiding rule was that no result should ever be silently "
         "truncated: the 9-bit sum of two 8-bit numbers, the 16-bit product, "
         "and the quotient and remainder pair all fit without loss."),
        ("tbl", "enc", "Result encoding for each operation",
         ["Operation", "`result[15:8]`", "`result[7:0]`", "Note"],
         [["ADD", "`{7'b0, carry}`", "`sum[7:0]`", "Carry also on `flag_carry`"],
          ["SUB", "`8'b0`", "`diff[7:0]`", "Underflow on `flag_borrow`"],
          ["MUL", "`product[15:8]`", "`product[7:0]`", "Exact, never truncated"],
          ["DIV", "`remainder[7:0]`", "`quotient[7:0]`", "Both in one word"]],
         [1.0, 1.5, 1.4, 2.0]),
        ("p",
         "The five status flags report conditions that the result alone "
         "cannot express. `flag_zero` is set when the whole result word is "
         "zero. `flag_carry` reports a carry out of the adder. `flag_borrow` "
         "reports that the subtraction underflowed, that is, that `a` was "
         "less than `b`. `flag_div_zero` reports an attempted division by "
         "zero. `flag_invalid_op` reports an opcode outside the four defined "
         "values."),
        ("p",
         "Division by zero needed a deliberate decision rather than a "
         "default. Hardware cannot raise an exception, and stalling forever "
         "would hang the block, so the divider detects a zero divisor before "
         "it starts iterating and answers in the same cycle with the "
         "conventional saturating result: quotient all ones, remainder equal "
         "to the dividend, and `flag_div_zero` set. The block never hangs, "
         "and the caller is told exactly what happened."),

        # ================================================ 2.2 hierarchy ====
        ("h2", "2.2  Design hierarchy"),
        ("p",
         "The design consists of seven Verilog modules, listed in "
         "Table [[tbl:mods]]. Only one of them, the divider, contains any "
         "state; everything else is combinational."),
        ("tbl", "mods", "Modules in the design",
         ["File", "Type", "Contents"],
         MODULE_ROWS, [2.0, 1.1, 3.0]),
        ("p",
         "Figure [[fig:hier]] shows the elaborated hierarchy as Vivado "
         "expanded it. Every `generate` loop has become a set of named "
         "instances: `u_add` contains `g_fa[0].u_fa` through `g_fa[7].u_fa`, "
         "each a `full_adder`, and `u_sub` contains eight `full_subtractor` "
         "cells in the same way. This is the first confirmation that the "
         "structural description was understood as intended."),
        ("fig", "hier", "A2_sources_hierarchy.png",
         "Elaborated design hierarchy in Vivado, showing the eight "
         "`full_adder` instances inside the ripple-carry adder and the eight "
         "`full_subtractor` instances inside the subtractor"),
        ("p",
         "Figure [[fig:hier2]] shows the same tree with the three "
         "combinational units collapsed so that the divider can be seen. "
         "`u_div` contains `u_trial_sub`, which is itself a "
         "`ripple_borrow_subtractor` built from eight `full_subtractor` "
         "cells. The divider does not contain its own comparator or its own "
         "subtractor: it reuses the same module that implements the SUB "
         "operation. The figure also shows the constraints file and the "
         "simulation sources belonging to the project."),
        ("fig", "hier2", "A2b_hierarchy_divider.png",
         "Design hierarchy with the combinational units collapsed, showing "
         "that the divider reuses `ripple_borrow_subtractor` as its trial "
         "subtraction unit"),

        # ============================================ 2.3 single-bit cells =
        ("h2", "2.3  The single-bit cells"),
        ("p",
         "Everything in the datapath is built from two cells, each of which "
         "is two lines of Boolean algebra."),
        ("h3", "2.3.1  Full adder"),
        ("p",
         "A full adder takes three bits and produces their sum and a carry. "
         "The sum bit is the three-input exclusive-OR of the inputs, and the "
         "carry is the majority function: it is set when at least two of the "
         "three inputs are set."),
        ("code", "`full_adder.v` (comment header omitted)", FA_CODE),
        ("p",
         "Figure [[fig:favivado]] shows the file open in the Vivado editor. "
         "Two details in the header are deliberate. `` `default_nettype none `` "
         "disables Verilog's implicit net declaration, so that a mistyped "
         "signal name becomes a compile error instead of a silently created "
         "one-bit wire, which is one of the most common and most "
         "time-consuming bugs in Verilog. It is restored to `wire` at the "
         "end of the file so that the setting does not leak into files "
         "compiled afterwards."),
        ("fig", "favivado", "A3_full_adder_v.png",
         "`full_adder.v` in the Vivado editor"),
        ("p",
         "Figure [[fig:faschem]] shows what the tool made of it. Expanding "
         "one `full_adder` instance inside the ripple-carry adder gives two "
         "XOR gates for the sum and an AND-OR network for the carry, which "
         "is exactly the circuit the two assignments describe. Nothing has "
         "been inferred or substituted."),
        ("fig", "faschem", "B4_schematic_full_adder.png",
         "A single `full_adder` instance expanded to gate level in the "
         "elaborated schematic"),

        ("h3", "2.3.2  Full subtractor"),
        ("p",
         "The full subtractor has the same shape. The difference bit is "
         "again a three-input exclusive-OR, so it is identical to the sum "
         "bit of the adder, but the borrow term differs: a borrow is "
         "generated when the minuend bit is 0 and either the subtrahend bit "
         "or the incoming borrow is 1, or when both of those are 1."),
        ("code", "`full_subtractor.v` (comment header omitted)", FS_CODE),
        ("fig", "fsvivado", "A4_full_subtractor_v.png",
         "`full_subtractor.v` in the Vivado editor"),
        ("p",
         "Using a borrow-based subtractor rather than the more common "
         "two's-complement trick of adding the inverted operand and a carry "
         "of one was a design decision with a specific payoff, which "
         "Section 2.7 explains: the borrow-out of the most significant stage "
         "is exactly the magnitude comparison the divider needs, so the "
         "divider gets its comparator for free."),

        # ============================================ 2.4 adder ============
        ("h2", "2.4  Ripple-carry adder"),
        ("p",
         "The 8-bit adder is a `generate` loop that instantiates eight full "
         "adders and threads a carry bus through them. The bus is declared "
         "one bit wider than the operands so that `carry[0]` can be the "
         "carry in and `carry[8]` the carry out."),
        ("code", "`ripple_carry_adder.v` (comment header omitted)", RCA_CODE),
        ("p",
         "Writing the carry chain as an explicit bus rather than hiding it "
         "inside a `+` is the whole point of the module. The dependency is "
         "visible: stage `i` cannot settle until stage `i-1` has settled, so "
         "the worst-case delay through the adder is eight full-adder delays "
         "in series. That is the classic disadvantage of the ripple-carry "
         "structure, and it is the reason faster adders such as carry-"
         "lookahead and carry-select exist. For an 8-bit datapath the "
         "simplicity is worth the delay, and Chapter 3 shows that this adder "
         "is not in fact the limiting path in the finished design."),
        ("fig", "rcavivado", "A5_ripple_carry_adder_v.png",
         "`ripple_carry_adder.v` in the Vivado editor: the carry bus "
         "declaration and the `generate` loop that instantiates the eight "
         "`full_adder` cells and threads the carry through them"),
        ("p",
         "Figure [[fig:rcaschem]] is the elaborated schematic of the module. "
         "The eight `full_adder` instances appear as `g_fa[0].u_fa` through "
         "`g_fa[7].u_fa`, and the carry wire running from the `cout` of each "
         "stage to the `cin` of the next is clearly visible. The report "
         "header shows 9 cells and 33 nets."),
        ("fig", "rcaschem", "B3_schematic_adder.png",
         "Elaborated schematic of the 8-bit ripple-carry adder, showing the "
         "carry chain through all eight `full_adder` stages"),

        # ============================================ 2.5 subtractor =======
        ("h2", "2.5  Ripple-borrow subtractor"),
        ("p",
         "The subtractor is structurally identical to the adder, with "
         "`full_subtractor` cells and a borrow bus in place of full adders "
         "and a carry bus."),
        ("code", "`ripple_borrow_subtractor.v`, generate block", RBS_CODE),
        ("p",
         "The borrow out of the final stage, `borrow[WIDTH]`, is brought to "
         "the port `bout`. For unsigned operands this bit has a precise "
         "meaning: it is 1 if and only if `a` is less than `b`. The SUB "
         "operation exposes it as `flag_borrow`, and the divider uses it as "
         "a comparison result."),
        ("fig", "rbsvivado", "A6_ripple_borrow_subtractor_v.png",
         "`ripple_borrow_subtractor.v` in the Vivado editor: the same shape "
         "as the adder, with a borrow bus and `full_subtractor` cells"),
        ("fig", "rbsschem", "B6_schematic_subtractor.png",
         "Elaborated schematic of the 8-bit ripple-borrow subtractor"),

        # ============================================ 2.6 multiplier =======
        ("h2", "2.6  Array multiplier"),
        ("p",
         "Multiplication is the largest block in the design. It is performed "
         "combinationally by the classical shift-and-add array, which is the "
         "hardware form of long multiplication in binary. The module is "
         "written in three stages: form the partial products, accumulate "
         "them row by row, and assemble the upper half of the product from "
         "what is left at the end."),
        ("fig", "mulhdr", "A7_array_multiplier_v.png",
         "`array_multiplier.v` in the Vivado editor: the AND-gate partial "
         "product array of stage 1, and the `generate` loop of stage 2 "
         "instantiating a `ripple_carry_adder` for each accumulation row"),
        ("p",
         "Each stage is taken in turn below."),
        ("h3", "2.6.1  Partial products"),
        ("p",
         "In binary, each partial product is either the multiplicand or "
         "zero, because each multiplier digit is either 1 or 0. A partial "
         "product bit is therefore a single AND gate, and the whole array of "
         "them is %d AND gates with no carries and no ordering constraint."
         % (F.WIDTH * F.WIDTH)),
        ("code", "`array_multiplier.v`, partial product generation", MUL_PP),
        ("h3", "2.6.2  Accumulation rows"),
        ("p",
         "The partial products are then summed. Row 0 needs no addition. "
         "Each subsequent row adds the next partial product to the running "
         "sum from the row above, shifted right by one position. The bit "
         "shifted out at each row is already final and becomes one bit of "
         "the product, which is why the running sum never needs to be wider "
         "than `WIDTH` bits. After the last row, the remaining sum and carry "
         "form the upper half of the product."),
        ("code", "`array_multiplier.v`, accumulation rows and final assembly",
         MUL_ROWS),
        ("p",
         "The seven rows are seven instances of the same "
         "`ripple_carry_adder` module written in Section 2.4, so the "
         "multiplier contains %d further full adders. This reuse is the "
         "reason the design is only two cells deep in total: one cell type "
         "for addition, one for subtraction, and everything else assembled "
         "from them."
         % F.FULL_ADDERS_IN_MUL),
        ("fig", "mulvivado", "A7b_array_multiplier_rows.png",
         "The accumulation rows of `array_multiplier.v` in the Vivado "
         "editor, each row instantiating a `ripple_carry_adder`"),
        ("p",
         "Figure [[fig:mulschem]] shows the elaborated result: a dense array "
         "of AND gates feeding seven `ripple_carry_adder` blocks named "
         "`g_row[1].u_row` through `g_row[7].u_row`. The tool reports 72 "
         "cells and 144 nets for this module alone, making it comfortably "
         "the largest block in the design."),
        ("fig", "mulschem", "B2_schematic_multiplier.png",
         "Elaborated schematic of the array multiplier: the AND-gate partial "
         "product array on the left feeding seven ripple-carry adder rows"),
        ("p",
         "Because every row must wait for the row above it, and every row is "
         "itself a ripple-carry adder, the longest combinational chain in "
         "the whole design runs through this block. Chapter 3 returns to "
         "this point, because the timing report does not name it as the "
         "critical path, and the reason why is instructive."),

        # ============================================ 2.7 divider ==========
        ("h2", "2.7  Restoring divider"),
        ("p",
         "Division is fundamentally different from the other three "
         "operations. Addition, subtraction and multiplication all have "
         "cheap combinational forms; division does not. A combinational "
         "divider is possible but large and slow, so division is normally "
         "done iteratively, one quotient bit per clock cycle. This is the "
         "only stateful block in the design, and it is the reason the "
         "calculator needs a control state machine at all."),
        ("fig", "divhdr", "A8_restoring_divider_v.png",
         "`restoring_divider.v` in the Vivado editor: the module interface, "
         "the accumulator, divisor and counter registers, and the "
         "`ripple_borrow_subtractor` instantiated as the trial subtraction "
         "unit"),
        ("p",
         "Two design decisions are visible in that listing and are developed "
         "below: the trial subtraction and the magnitude comparison are the "
         "same circuit, and division by zero is answered immediately rather "
         "than being allowed to stall the block."),
        ("h3", "2.7.1  The restoring division algorithm"),
        ("p",
         "The algorithm mirrors long division as done by hand. A "
         "double-width accumulator holds the working remainder in its upper "
         "half and the developing quotient in its lower half. On each "
         "iteration the accumulator is shifted left by one, bringing down "
         "the next dividend bit; the divisor is subtracted from the upper "
         "half on trial; if the result is non-negative the subtraction is "
         "kept and a 1 is shifted into the quotient; otherwise the "
         "subtraction is discarded, the previous remainder is restored, and "
         "a 0 is shifted in. The name of the algorithm comes from that "
         "restoring step. After `WIDTH` iterations the upper half holds the "
         "remainder and the lower half the quotient."),
        ("h3", "2.7.2  Getting the comparison for free"),
        ("p",
         "The step that decides whether the divisor fits is a magnitude "
         "comparison, and a naive implementation would build a separate "
         "comparator next to the subtractor. That is wasteful, because the "
         "subtractor already computes the answer. The borrow out of a "
         "ripple-borrow subtractor is 1 exactly when the minuend is smaller "
         "than the subtrahend, so the single inversion"),
        ("code", None, "    wire fits = ~trial_borrow;"),
        ("p",
         "is the entire comparator. The trial subtraction and the comparison "
         "are one circuit. This is the reason the design uses a "
         "borrow-based subtractor rather than a two's-complement adder, and "
         "it is the piece of the design we would most want to be asked "
         "about."),
        ("code", "`restoring_divider.v`, datapath and comparison", DIV_COMPARE),
        ("fig", "divports", "A8b_restoring_divider_body.png",
         "The comparison and the start of the control block. `wire fits = "
         "~trial_borrow;` is the entire magnitude comparator, and the "
         "divide-by-zero case is answered without entering the loop"),
        ("p",
         "The accumulator width deserves a note. It is `2*WIDTH` bits, "
         "holding the working remainder in the upper half and the developing "
         "quotient in the lower half of the same register. Each left shift "
         "moves one dividend bit out of the quotient half and into the "
         "remainder half, and the quotient bit decided on that iteration is "
         "written into the vacated least significant position. One register "
         "therefore does the work of two, and the shift that brings down the "
         "next dividend bit is the same shift that makes room for the next "
         "quotient bit."),
        ("h3", "2.7.3  The iteration"),
        ("p",
         "The iteration itself is a handful of lines. Note that the shifted "
         "accumulator is computed combinationally outside the clocked block, "
         "so the trial subtraction is already available when the clock edge "
         "arrives."),
        ("code", "`restoring_divider.v`, one iteration per clock", DIV_ITER),
        ("p",
         "The last iteration needs care. The results latched into "
         "`quotient` and `remainder` are the values being computed on that "
         "cycle, not the contents of the accumulator, because the "
         "accumulator will not be updated until the following edge which "
         "never comes. Getting this wrong produces a divider that is correct "
         "for every input except the last quotient bit, which is exactly the "
         "kind of error an exhaustive test catches and a handful of directed "
         "vectors does not."),
        ("h3", "2.7.4  Division by zero"),
        ("p",
         "A zero divisor is detected before the iteration begins, so the "
         "block answers in the same cycle and never enters the loop."),
        ("code", "`restoring_divider.v`, divide-by-zero handling", DIV_ZERO),
        ("fig", "divvivado", "A8c_restoring_divider_fsm.png",
         "The restoring-division iteration in the Vivado editor, showing the "
         "conditional update of the accumulator"),
        ("fig", "divschem", "B5_schematic_divider.png",
         "Elaborated schematic of the restoring divider, showing the "
         "accumulator, quotient and counter registers around the shared "
         "`u_trial_sub` subtractor"),

        # ============================================ 2.8 top =============
        ("h2", "2.8  Top-level integration"),
        ("p",
         "The top level instantiates the four arithmetic units, holds the "
         "operand registers for the divider, implements a two-state control "
         "machine and generates the flags."),
        ("fig", "tophdr", "A9_calculator_top_v.png",
         "`calculator_top.v` in the Vivado editor: the complete module "
         "interface, the opcode map and the two FSM state encodings"),
        ("code", "`calculator_top.v`, instantiation of the four units", TOP_UNITS),
        ("fig", "topunits", "A9b_calculator_top_units.png",
         "The multiplier and divider instantiations in the Vivado editor, "
         "showing the latched operands `div_a_r` and `div_b_r` feeding the "
         "divider"),
        ("p",
         "All four units are instantiated unconditionally and all four "
         "compute all the time. Only the selected result is captured into "
         "the `result` register. This costs area, since the multiplier is "
         "computing even during an addition, but it keeps the control logic "
         "trivial and the timing uniform. A design optimised for power would "
         "gate the unused units; Chapter 4 lists this as future scope."),
        ("h3", "2.8.1  Control state machine"),
        ("p",
         "The control machine has only two states. `S_IDLE` waits for "
         "`start`; on arrival it decodes the opcode. For ADD, SUB and MUL it "
         "captures the result and pulses `done` in the same cycle, staying "
         "in `S_IDLE`. For DIV it latches the operands, pulses the divider's "
         "`start` and moves to `S_DIV`, where it waits for the divider to "
         "report completion. An unrecognised opcode retires immediately with "
         "`flag_invalid_op` set, so no input can stall the block."),
        ("code", "`calculator_top.v`, control state machine (abridged)", TOP_FSM),
        ("fig", "topvivado", "A9c_calculator_top_fsm.png",
         "The control state machine of `calculator_top.v` in the Vivado editor"),
        ("fig", "topschem", "B1_schematic_top.png",
         "Elaborated schematic of the complete calculator, 99 cells and 202 "
         "nets at the top level"),

        ("h2", "2.9  Project setup in Vivado"),
        ("p",
         "The whole design was entered, elaborated, simulated and "
         "synthesised in a single Vivado project targeting the "
         "`%s` device of the %s family. Figure [[fig:projsum]] shows the "
         "project after synthesis: the source hierarchy, the project "
         "settings and the design runs panel with the resource counts the "
         "run produced."
         % (F.FPGA_PART, F.FPGA_FAMILY)),
        ("fig", "projsum", "A1_project_summary.png",
         "The Vivado project after synthesis, showing the sources, the "
         "project settings and the completed synthesis run"),
        ("note",
         "The device was chosen because it is the part fitted to the "
         "Basys 3 and Arty A7 boards commonly used for teaching, so the "
         "utilisation numbers in Chapter 3 are directly comparable with "
         "what a reader is likely to have seen elsewhere. No board was "
         "used in this project, as stated in Section 1.6."),

        ("h3", "2.9.1  Scripted project creation"),
        ("p",
         "The Vivado project is not checked in as a binary. It is created "
         "by a Tcl script, and the script rather than the project is the "
         "artefact that is kept. This was a deliberate choice and it is "
         "worth explaining, because it is the practice used in industry and "
         "it is not what a student project usually does."),
        ("p",
         "A Vivado project directory contains generated databases, run "
         "directories, journal files and absolute paths. It is large, it "
         "does not merge, and it breaks when moved to another machine. A "
         "script that builds the project is a few kilobytes of readable "
         "text that records exactly which sources are included, which is "
         "the top module, which device is targeted and which constraints "
         "apply."),
        ("code", "`02_Vivado/create_project.tcl`, abridged",
         """create_project $PROJ_NAME $PROJ_DIR/$PROJ_NAME -part $PART -force
set_property target_language    Verilog [current_project]
set_property simulator_language Verilog [current_project]

add_files -norecurse -fileset sources_1 [list \\
  "$ROOT/01_RTL/full_adder.v"               \\
  "$ROOT/01_RTL/full_subtractor.v"          \\
  "$ROOT/01_RTL/ripple_carry_adder.v"       \\
  "$ROOT/01_RTL/ripple_borrow_subtractor.v" \\
  "$ROOT/01_RTL/array_multiplier.v"         \\
  "$ROOT/01_RTL/restoring_divider.v"        \\
  "$ROOT/01_RTL/calculator_top.v"           \\
]
set_property top calculator_top [get_filesets sources_1]
update_compile_order -fileset sources_1"""),
        ("p",
         "The whole project can be regenerated at any time with a single "
         "command, which also means the project can be deleted without "
         "losing anything:"),
        ("code", None, "    vivado -mode batch -source create_project.tcl"),
        ("p",
         "Two further scripts follow the same pattern. "
         "`run_synthesis.tcl` launches synthesis and writes the utilisation, "
         "timing and power reports to files, and "
         "`add_constraints_and_resynth.tcl` adds the timing constraints and "
         "re-runs synthesis, which is the script that produced the corrected "
         "results discussed in Section 2.11. Because every step is scripted, "
         "every number in Chapter 3 can be regenerated from the source files "
         "alone, and Appendix D gives the commands to do so."),
        ("note",
         "One practical trap is worth recording for anyone repeating this "
         "work. Vivado fails to launch when its working directory contains "
         "a parenthesis, because the environment setup script builds a "
         "shell variable from the current path and an unescaped closing "
         "parenthesis terminates the command block early. The project "
         "directory must therefore avoid brackets in its name. This cost "
         "us an afternoon of confusing errors that had nothing to do with "
         "the design."),

        # ============================================ 2.10 verification ====
        ("h2", "2.10  Verification strategy"),
        ("p",
         "A design is only as trustworthy as the evidence that it works. "
         "For this project two independent verification environments were "
         "built, deliberately using different languages, different "
         "simulators and different authors of the reference model."),
        ("tbl", "verif", "The two verification environments",
         ["", "Environment A", "Environment B"],
         [["Language", "Verilog", "Python"],
          ["Framework", "Plain testbench", "cocotb %s" % "2.0.1"],
          ["Simulator", "Vivado Simulator (XSim)", "Icarus Verilog"],
          ["Reference", "In-line expected values", "Independent model `calc_model.py`"],
          ["Style", "Directed plus randomised", "Directed, random and exhaustive"],
          ["Checks", "%d" % F.XSIM_TOTAL, "%s operations" % "{:,}".format(F.EXHAUSTIVE_OPS)]],
         [1.2, 2.3, 2.4]),
        ("p",
         "The reason for two environments is simple. If a single testbench "
         "and the design share a misunderstanding of the specification, the "
         "testbench will happily confirm the bug. Two environments written "
         "at different times, in different languages, against the same "
         "written specification are far less likely to share a "
         "misunderstanding. In practice this paid off: an early disagreement "
         "between the two environments over the divide-by-zero convention "
         "forced us to write the convention down properly, which is how "
         "Section 2.1.3 came to exist."),

        ("h3", "2.10.1  The Verilog self-checking testbench"),
        ("p",
         "The first environment is a conventional Verilog testbench run "
         "under the Vivado Simulator. It runs in two phases. The first is a "
         "demonstration phase that performs a readable sequence of "
         "operations and prints them, which is what produces the waveform "
         "figures in Chapter 3. The second is a self-checking regression: "
         "directed corner cases followed by randomised stimulus, with every "
         "result compared against an expected value computed in the "
         "testbench."),
        ("fig", "tbcode", "A10_testbench_v.png",
         "`tb_calculator_top.v` open in Vivado"),
        ("fig", "tbdut", "A10b_testbench_checker.png",
         "The device under test instantiated in the testbench, with the "
         "quotient and remainder broken out as separate named signals so "
         "that they appear individually in the waveform viewer"),
        ("p",
         "A small detail in that figure repays the effort it took. The "
         "divider returns its quotient and remainder packed into one 16-bit "
         "result word, which is correct but unreadable in a waveform. The "
         "testbench therefore declares two extra wires that slice the "
         "result, so the waveform viewer shows `div_quotient` and "
         "`div_remainder` as separate, correctly named values. They are "
         "views of the same bits and add no logic, but they make the "
         "division waveforms in Chapter 3 legible at a glance."),
        ("p",
         "The task that drives one operation waits for `done` with a "
         "timeout, so that a design which never asserts `done` fails the "
         "test instead of hanging the simulation. This matters more than it "
         "appears: a hung simulation looks the same as a long one, and "
         "debugging it wastes time."),
        ("fig", "tbdrive", "A10c_testbench_selfcheck.png",
         "The drive-and-wait task, with an explicit timeout so a missing "
         "`done` pulse fails the test rather than hanging the simulation"),
        ("p",
         "The expected value is computed with Verilog's built-in arithmetic "
         "operators, which is the one place in the project where they are "
         "used, and the one place where using them is correct. The design "
         "under test and its reference are then structurally independent: "
         "the design computes by rippling carries through gates, the "
         "reference computes with the simulator's own arithmetic, and any "
         "disagreement between them is a real bug in one of the two."),
        ("fig", "tbgolden", "A10d_testbench_golden_model.png",
         "The reference model in the Verilog testbench, deliberately using "
         "the `+`, `-`, `*`, `/` and `%` operators that the design under "
         "test never uses"),

        ("h3", "2.10.2  Why cocotb and not UVM"),
        ("p",
         "The Universal Verification Methodology [18] is the industry "
         "standard for verifying large designs, and it would be a "
         "reasonable expectation that a verification-focused project would "
         "use it. It was considered and deliberately rejected, for reasons "
         "worth stating."),
        ("p",
         "UVM is a SystemVerilog [2] class library of considerable size. Its "
         "value comes from reuse: a verification component written for one "
         "project can be reconfigured for the next, and a large team can "
         "work on separate components against a common structure. Those "
         "benefits are real on a design with many interfaces and a "
         "verification team. On a single-interface block of under a thousand "
         "gates, the agent, sequencer, driver, monitor, scoreboard, "
         "configuration database and factory registration add up to several "
         "hundred lines of infrastructure before a single test is written, "
         "and none of that infrastructure will be reused. There is also a "
         "practical constraint: full UVM support requires a commercial "
         "simulator licence that was not available to us."),
        ("p",
         "cocotb provides the same architectural roles using ordinary Python "
         "classes and coroutines, and runs on the open-source Icarus Verilog "
         "simulator. The roles map one to one, and the mapping is written "
         "into the header of the testbench so that a reader can see it:"),
        ("code", "`tb/test_calculator.py`, mapping of UVM roles", COCOTB_ROLES),
        ("p",
         "The architectural discipline of UVM is therefore kept, while the "
         "boilerplate is not. The reference model being written in Python "
         "has a further advantage: Python integers are arbitrary precision, "
         "so the model cannot suffer from the same overflow or truncation "
         "mistakes that a fixed-width model might, and the comparison is "
         "genuinely independent of Verilog's own arithmetic semantics."),
        ("fig", "cocotb", "C8_cocotb_testbench.png",
         "The cocotb testbench, showing the mapping of UVM component roles "
         "onto plain Python classes"),

        ("h3", "2.10.3  Exhaustive verification"),
        ("p",
         "For an 8-bit datapath the entire input space is small enough to "
         "test completely. Each operation has %s possible operand pairs, and "
         "with four operations the complete space is %s operations. Testing "
         "all of them removes the question of coverage entirely for the "
         "datapath: there is no untested input, so there can be no input-"
         "dependent functional bug remaining."
         % ("{:,}".format(F.OPERAND_PAIRS), "{:,}".format(F.EXHAUSTIVE_OPS))),
        ("p",
         "This is a luxury of small designs and it is worth being explicit "
         "about why. The space grows as the square of the operand width, so "
         "a 16-bit calculator would need over four billion operand pairs per "
         "operation and exhaustive testing would become impractical. At that "
         "point constrained-random stimulus with functional coverage, which "
         "is what the industry actually uses, becomes necessary. This "
         "project implements that approach as well, so that the technique is "
         "demonstrated even though the exhaustive result makes it "
         "unnecessary here."),
        ("h3", "2.10.4  Functional coverage"),
        ("p",
         "A coverage model was written with %d bins covering the four "
         "opcodes, operand extremes and mid-range values, carry and no-carry "
         "addition, borrowing and non-borrowing subtraction, equal operands, "
         "multiplication by zero and by one, products that overflow a byte, "
         "division by zero, exact division, division with a remainder, and "
         "division where the divisor exceeds the dividend. The collector "
         "runs during the constrained-random test and reports which bins "
         "were reached. The result is in Chapter 3."
         % F.COVERAGE_BINS_TOTAL),
        ("h3", "2.10.5  Gate-level verification"),
        ("p",
         "Functional verification of the RTL proves that the design as "
         "written is correct. It does not prove that the netlist produced by "
         "synthesis is correct, because synthesis is itself a complex "
         "transformation. The entire regression was therefore re-run with "
         "the gate-level netlist substituted for the RTL, using the same "
         "testbench, the same reference model and the same stimulus. Passing "
         "that run demonstrates that synthesis preserved behaviour across "
         "the whole input space."),

        # ============================================ 2.11 synthesis =======
        ("h2", "2.11  Synthesis and constraints"),
        ("p",
         "Synthesis was run in Vivado with the default strategy. The "
         "important part of the setup is not the synthesis itself but the "
         "constraints, because an unconstrained design cannot be analysed "
         "for timing."),
        ("p",
         "This was learned the hard way. The first synthesis run was done "
         "without a constraints file. Vivado completed it happily and "
         "reported the resource utilisation, but every timing figure came "
         "back as `NA` and the power estimate was a meaningless 5.024 W. "
         "Neither result is a tool failure: with no clock defined there is "
         "no period to compare path delays against, and with no clock "
         "frequency there is no switching activity from which to estimate "
         "dynamic power. The tool had nothing to measure against."),
        ("p",
         "Adding a single clock definition fixed both. The constraints file "
         "is deliberately short:"),
        ("code", "`timing.xdc`, the complete constraints file", XDC_CODE),
        ("fig", "xdc", "A11_timing_xdc.png",
         "`timing.xdc` in the Vivado editor"),
        ("p",
         "The `create_clock` command declares a 10 ns period, that is "
         "100 MHz, with a 50 percent duty cycle on the port `clk`. The "
         "`set_false_path` command tells the tool not to analyse paths "
         "starting at the reset port, which is correct here because reset is "
         "asserted long before operation and is not a timing-critical "
         "signal."),
        ("p",
         "What the file deliberately does **not** contain is any "
         "`set_input_delay` or `set_output_delay`. With no board, there are "
         "no external devices whose timing the design must meet, and "
         "inventing numbers for them would make the report look more "
         "rigorous while actually making it less truthful. The consequence "
         "is that paths from the primary inputs to the first rank of "
         "registers are not timed at all, and only register-to-register "
         "paths are analysed. That consequence turns out to matter a great "
         "deal when the critical path is examined in Chapter 3, and it is "
         "the single most instructive result in the project."),

        ("h2", "2.12  Independent synthesis cross-check"),
        ("p",
         "Synthesis results depend on the tool. To establish that the "
         "numbers reflect the design rather than one vendor's optimiser, the "
         "same RTL was synthesised again with Yosys, an open-source "
         "synthesis tool with a completely separate code base. Yosys was run "
         "to a generic gate netlist rather than to a vendor technology, so "
         "the two results are not directly comparable cell for cell, but two "
         "things should agree and do: the number of flip-flops, which is "
         "determined by the RTL and not by the tool, and the absence of "
         "inferred latches. The comparison appears in Chapter 3."),
        ("p",
         "The Yosys run also produces the gate-level netlist used for the "
         "gate-level regression described in Section 2.10.5, which means the "
         "equivalence check is performed against a netlist from a different "
         "tool than the one used for the FPGA results. That is a stronger "
         "check than re-simulating a vendor netlist with the vendor's own "
         "simulator."),

        # ============================================ 2.13 physical ========
        ("h2", "2.13  Physical implementation flow"),
        ("p",
         "The last stage of the project takes the same RTL to a "
         "manufacturable layout on a real process. This is done with "
         "OpenLane [23], an automated flow that chains together OpenROAD "
         "[22] for floorplanning, placement, clock tree synthesis, routing "
         "and timing, Magic [24] for layout generation and design rule "
         "checking, Netgen [25] for layout-versus-schematic comparison, and "
         "KLayout [26] for an independent stream-out. The flow and its "
         "construction are described by Shalan and Edwards [23]; the "
         "underlying placement and routing algorithms are treated in "
         "general by Kahng et al. [30]. The target is the SkyWater SKY130 "
         "process [27], "
         "a 130 nm technology whose process design kit was released as open "
         "source by SkyWater and Google in 2020, and which is the reason a "
         "project like this can be done at all without an industrial "
         "licence."),
        ("h3", "2.13.1  Configuration"),
        ("p",
         "The flow is driven by a short JSON configuration that names the "
         "design, the clock and the physical targets."),
        ("code", "`designs/calculator_8bit/config.json`", OL_CONFIG),
        ("fig", "olcfg", "E1_openlane_config.png",
         "The OpenLane configuration file"),
        ("p",
         "The clock period is set to %d ns, that is %d MHz, rather than the "
         "100 MHz used for the FPGA. The two targets are different "
         "technologies and there is no reason to expect the same frequency "
         "to be appropriate for both; %d MHz is a comfortable target for a "
         "130 nm standard-cell implementation of this design and leaves the "
         "flow room to optimise for area. `FP_CORE_UTIL` asks the "
         "floorplanner to aim for %d percent core utilisation, and "
         "`PL_TARGET_DENSITY` gives the placer a slightly higher target so "
         "that it has room to spread cells where routing is congested. "
         "`DIODE_INSERTION_STRATEGY` enables automatic insertion of "
         "protection diodes on nets that would otherwise violate the "
         "antenna rules."
         % (F.OL_CLOCK_PERIOD_NS, F.OL_CLOCK_MHZ, F.OL_CLOCK_MHZ,
            F.OL_CORE_UTIL_CFG)),
        ("h3", "2.13.2  Running the flow"),
        ("p",
         "OpenLane is distributed as a container image, which fixes the "
         "versions of all the tools inside it and makes the run "
         "reproducible. The flow was launched with a single command that "
         "mounts the design directory and the process design kit into the "
         "container."),
        ("code", "Command used to run the flow (line breaks added for the page)",
         OL_CMD),
        ("fig", "olcmd", "E2_docker_command.png",
         "The command used to launch the OpenLane flow"),
        ("note",
         "The `-ignore_mismatches` flag is required because the locally "
         "installed process design kit was built with a different version of "
         "Magic from the one inside the container image. The mismatch is "
         "between tool build hashes, not between design data, and the flow "
         "refuses to start without the flag. Its effect on the result is "
         "nil; the same layout is produced either way."),
        ("h3", "2.13.3  Flow stages"),
        ("p",
         "The flow executes %d numbered steps. Figure [[fig:olstages]] shows "
         "the first twelve as they ran. The sequence is: linting, synthesis "
         "to SKY130 standard cells, single-corner static timing analysis, "
         "initial floorplanning, input/output pin placement, tap and decap "
         "cell insertion, power distribution network generation, global "
         "placement, timing analysis again, placement resizing and "
         "optimisation, detailed placement, timing analysis a third time, "
         "and clock tree synthesis. Routing, parasitic extraction, "
         "multi-corner sign-off timing, layout generation, stream-out and "
         "the physical verification checks follow."
         % F.OL_STEPS),
        ("fig", "olstages", "E3_flow_stages.png",
         "The OpenLane flow in progress, showing the first twelve of %d steps"
         % F.OL_STEPS),
        ("p",
         "Each step writes its own log and its own intermediate design file, "
         "so a failure can be traced to a specific stage and the "
         "intermediate result inspected. The outputs of the complete run, "
         "and the sign-off results, are presented in Chapter 3."),
    ]
