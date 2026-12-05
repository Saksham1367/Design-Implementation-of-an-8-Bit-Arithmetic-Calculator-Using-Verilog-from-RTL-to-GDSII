# -*- coding: utf-8 -*-
"""
Single source of truth for every number quoted in the report.

Every value here was read off a tool report or a console transcript in this
project. Nothing is estimated. If a number is not in this file it does not go
in the report.
"""

TITLE = ("Design Implementation of an 8-Bit Arithmetic Calculator "
         "Using Verilog from RTL-to-GDSII")

STUDENTS = [("Saksham Dhingra", "02313202823"),
            ("Reet Anand", "05313202823")]
GUIDE = "Assistant Prof. Varsha Gupta"
DEPT = "Electronics & Communication Engineering"
COLLEGE = ("Guru Tegh Bahadur Institute of Technology, "
           "G-8 Area, Rajouri Garden, New Delhi-110064")
UNIVERSITY = "Guru Gobind Singh Indraprastha University, New Delhi"
SESSION = "2026-27"
PERIOD = "August 2026 to December 2026"

# ----------------------------------------------------------------- design ---
WIDTH = 8
OPCODES = [("ADD", "3'b000", "operand_a + operand_b", "{7'b0, carry, sum[7:0]}"),
           ("SUB", "3'b001", "operand_a - operand_b", "{8'b0, diff[7:0]}"),
           ("MUL", "3'b010", "operand_a x operand_b", "product[15:0]"),
           ("DIV", "3'b011", "operand_a / operand_b", "{remainder[7:0], quotient[7:0]}")]

PORTS = [
    ("clk",             "in",  1,  "System clock"),
    ("rst_n",           "in",  1,  "Active-low synchronous reset"),
    ("start",           "in",  1,  "One-cycle pulse that latches a new request"),
    ("opcode",          "in",  3,  "Operation select"),
    ("operand_a",       "in",  8,  "First operand"),
    ("operand_b",       "in",  8,  "Second operand"),
    ("result",          "out", 16, "Operation result, held until the next request"),
    ("done",            "out", 1,  "One-cycle pulse, result valid on this edge"),
    ("busy",            "out", 1,  "High while an operation is in flight"),
    ("flag_zero",       "out", 1,  "Result is zero"),
    ("flag_carry",      "out", 1,  "ADD produced a carry-out"),
    ("flag_borrow",     "out", 1,  "SUB underflowed (a < b)"),
    ("flag_div_zero",   "out", 1,  "DIV by zero"),
    ("flag_invalid_op", "out", 1,  "Unrecognised opcode"),
]

MODULES = [
    ("full_adder.v",               "Combinational", "1-bit full adder, two assign statements"),
    ("full_subtractor.v",          "Combinational", "1-bit full subtractor, two assign statements"),
    ("ripple_carry_adder.v",       "Combinational", "8 full_adder cells, carry chain exposed"),
    ("ripple_borrow_subtractor.v", "Combinational", "8 full_subtractor cells, borrow chain exposed"),
    ("array_multiplier.v",         "Combinational", "64-gate AND array plus 7 ripple_carry_adder rows"),
    ("restoring_divider.v",        "Sequential",    "8-cycle restoring division, reuses the subtractor"),
    ("calculator_top.v",           "Sequential",    "Operand mux, two-state control FSM, flag logic"),
]

FULL_ADDERS_IN_MUL = 56          # 7 rows x 8 full adders

# ------------------------------------------------------ functional sim ------
XSIM_PASSED, XSIM_FAILED, XSIM_TOTAL = 230, 0, 230
XSIM_DIRECTED = 28
XSIM_FINISH_PS = 10470000        # $finish time reported by XSim

COCOTB_TESTS = 6
COCOTB_PASS = 6
COCOTB_FAIL = 0
COCOTB_SKIP = 0
COCOTB_SIM_NS = 11846550.01
COCOTB_REAL_S = 242.36
EXHAUSTIVE_OPS = 262144          # 4 operations x 65536 operand pairs
OPERAND_PAIRS = 65536

COCOTB_CASES = [
    ("test_reset",              30.0,       0.00),
    ("test_directed_corners",   1400.0,     0.01),
    ("test_invalid_opcode",     120.0,      0.00),
    ("test_back_to_back",       640.0,      0.00),
    ("test_random_constrained", 68320.0,    0.67),
    ("test_exhaustive",         11776040.0, 241.66),
]

COVERAGE_BINS_HIT = 22
COVERAGE_BINS_TOTAL = 22
COVERAGE = [
    ("op_add", 370), ("op_sub", 379), ("op_mul", 357), ("op_div", 394),
    ("a_zero", 39), ("a_max", 55), ("a_mid", 1406),
    ("b_zero", 51), ("b_max", 42), ("b_mid", 1407),
    ("add_carry_out", 144), ("add_no_carry", 226),
    ("sub_borrow", 183), ("sub_no_borrow", 196), ("sub_equal", 3),
    ("mul_by_zero", 24), ("mul_by_one", 36), ("mul_overflow_byte", 282),
    ("div_by_zero", 14), ("div_exact", 48), ("div_with_remainder", 332),
    ("div_divisor_gt_dividend", 194),
]

GATELEVEL_TESTS = 6              # same regression re-run on the Yosys netlist
GATELEVEL_EXHAUSTIVE_S = 116.70

# ------------------------------------------------------- Vivado synthesis ---
FPGA_PART = "xc7a35tcpg236-1"
FPGA_FAMILY = "Artix-7"
VIVADO_VERSION = "2024.2.1"

UTIL = [("LUT",  193, 20800, 0.93),
        ("FF",    86, 41600, 0.21),
        ("IO",    45,   106, 42.45)]
BUFG_USED, BUFG_AVAIL = 1, 32
DSP_USED, BRAM_USED, URAM_USED = 0, 0, 0
LATCHES = 0

CLOCK_PERIOD_NS = 10.000
CLOCK_MHZ = 100
WNS = 5.276
TNS = 0.000
WHS = 0.139
THS = 0.000
WPWS = 4.500
TPWS = 0.000
SETUP_ENDPOINTS = 150
HOLD_ENDPOINTS = 150
PW_ENDPOINTS = 87
FAILING_ENDPOINTS = 0
CRIT_PATH_NS = CLOCK_PERIOD_NS - WNS        # 4.724
FMAX_MHZ = 211.7

# The reported critical path, read from Report Timing - critpath_1.
CP_SOURCE = "div_b_r_reg[4]/C"
CP_DEST = "u_div/acc_reg[10]/R"
CP_GROUP = "sys_clk"
CP_TYPE = "Setup (Max at Slow Process Corner)"
CP_REQUIREMENT = 10.000
CP_DATA_DELAY = 4.111
CP_LOGIC_DELAY = 1.123
CP_LOGIC_PCT = 27.317
CP_NET_DELAY = 2.988
CP_NET_PCT = 72.683
CP_LEVELS = 4
CP_LEVEL_MIX = "LUT2 = 1, LUT3 = 1, LUT4 = 1, LUT5 = 1"
CP_SKEW = -0.145
CP_UNCERTAINTY = 0.035
CP_ARRIVAL = 6.513
CP_REQUIRED = 11.789

# Data path, cell by cell, as listed by Vivado.
CP_DATAPATH = [
    ("FDRE (Prop fdre_C_Q)", "(r) 0.456", "2.858", "div_b_r_reg[4]/Q"),
    ("net (fo=2, unplaced)", "0.752",     "3.610", "u_div/Q[4]"),
    ("LUT4 (Prop lut4_I1_O)", "(r) 0.295", "3.905", "u_div/acc[14]_i_6/O"),
    ("net (fo=1, unplaced)", "0.449",     "4.354", "u_div/acc[14]_i_6_n_0"),
    ("LUT5 (Prop lut5_I4_O)", "(f) 0.124", "4.478", "u_div/acc[14]_i_4/O"),
    ("net (fo=5, unplaced)", "0.477",     "4.955", "u_div/acc[14]_i_4_n_0"),
    ("LUT3 (Prop lut3_I2_O)", "(r) 0.124", "5.079", "u_div/divisor_r[7]_i_1/O"),
    ("net (fo=13, unplaced)", "0.499",    "5.578", "u_div/divisor_r"),
    ("LUT2 (Prop lut2_I0_O)", "(r) 0.124", "5.702", "u_div/acc[14]_i_1/O"),
    ("net (fo=7, unplaced)", "0.811",     "6.513", "u_div/acc[14]_i_1_n_0"),
    ("FDRE", "", "6.513", "u_div/acc_reg[10]/R"),
]

POWER_TOTAL_W = 0.077
POWER_DYNAMIC_W = 0.007
POWER_STATIC_W = 0.070
POWER_DYNAMIC_PCT = 9
POWER_STATIC_PCT = 91
POWER_SPLIT = [("Clocks", 0.002, 24), ("Signals", 0.001, 19),
               ("Logic", 0.002, 23), ("I/O", 0.002, 34)]
JUNCTION_C = 25.4
AMBIENT_C = 25.0
THERMAL_MARGIN_C = 59.6
THERMAL_MARGIN_W = 11.9
THETA_JA = 5.0
POWER_HIER = [("calculator_top (whole design)", 0.007, 9),
              ("u_div (restoring_divider)", 0.004, 5),
              ("Leaf cells at top level", 0.003, 4)]

# Vivado's own view of the synthesised netlist, queried from the Tcl console.
PRIM_COUNTS = [("LUT", 238), ("FLOP_LATCH", 86), ("IO", 45), ("CLK", 1), ("OTHERS", 3)]
PRIM_TOTAL = 373
LUT_IN_DIV = 234
LUT_OUTSIDE_DIV = 4
FF_IN_DIV = 46
FF_OUTSIDE_DIV = 40
TOP_LEAF_CELLS = 91
TOP_NETS = 137
ELAB_CELLS = 99
ELAB_NETS = 202

# -------------------------------------------------------------- Yosys -------
YOSYS_VERSION = "0.64+157"
YOSYS_CELLS = 906
YOSYS_FF = 86
YOSYS_WIRES = 860
YOSYS_PORT_BITS = 45
YOSYS_MIX = [("$_NAND_", 241), ("$_AND_", 201), ("$_OR_", 149), ("$_MUX_", 103),
             ("$_SDFFE_PN0P_", 82), ("$_ANDNOT_", 47), ("$_NOR_", 29),
             ("$_ORNOT_", 29), ("$_XNOR_", 17), ("$_SDFF_PN0_", 4),
             ("$_NOT_", 3), ("$_XOR_", 1)]

# ------------------------------------------------------------- OpenLane -----
OL_VERSION = "v1.0.2"
OL_COMMIT = "ff5509f65b17bfa4068d5336495ab1718987ff69"
PDK = "sky130A"
STDCELL = "sky130_fd_sc_hd"
OL_CLOCK_PERIOD_NS = 20
OL_CLOCK_MHZ = 50
OL_CORE_UTIL_CFG = 40
OL_TARGET_DENSITY = 0.55
OL_DIODE_STRATEGY = 3
OL_STEPS = 41
OL_RUNTIME = "7 minutes 32 seconds"
OL_ROUTED_RUNTIME = "4 minutes 52 seconds"
OL_PEAK_MEM_MB = 551.13

DIE_AREA_MM2 = 0.025912
# The die, read from DIEAREA in the floorplan DEF: ( 0 0 ) ( 155700 166420 )
# at 1000 database units per micron, and cross-checked against
# DIEAREA_mm^2 = 0.0259116 in the run's own metrics.csv.
#
# These were previously recorded as 144.44 x 144.16, which is wrong: that is
# the CORE, and 144.44 x 144.16 = 20822.5 um2 = CoreArea_um^2 exactly. The
# die is larger than the core because the core is inset to leave room for the
# I/O ring and the power straps. Quoting the core dimensions beside the die
# area made the pair inconsistent, since 144.44 x 144.16 is 0.0208 mm2, not
# the 0.0259 mm2 reported everywhere else.
DIE_SIDE_UM = 155.70             # die width
DIE_HEIGHT_UM = 166.42           # die height
CORE_WIDTH_UM = 144.44
CORE_HEIGHT_UM = 144.16
CORE_AREA_UM2 = 20822.47
OL_CELL_COUNT = 822
OL_CELLS_PER_MM2 = 37010.46
OL_UTIL_PCT = 41.76
OL_TOTAL_CELLS = 2876
OL_DECAP = 1129
OL_WELLTAP = 302
OL_FILL = 486
OL_NONPHYS = 959

DRC_VIOLATIONS = 0
LVS_ERRORS = 0
ROUTE_VIOLATIONS = 0
SHORT_VIOLATIONS = 0
ANTENNA_PIN = 1
ANTENNA_NET = 1
OL_WNS = 0.0
OL_TNS = 0.0
OL_CRIT_PATH_NS = 6.97
OL_SUGGESTED_MHZ = 50.0
WIRE_LENGTH_UM = 23381
VIA_COUNT = 6425
ROUTING_LAYERS = [("met1", 0.00), ("met2", 28.82), ("met3", 30.35),
                  ("met4", 1.46), ("met5", 2.30)]

# Signed-off power from the parasitic-extracted STA run, in watts.
OL_POWER_INTERNAL_W = 3.93e-04
OL_POWER_SWITCHING_W = 2.18e-04
OL_POWER_LEAKAGE_W = 6.19e-09
OL_POWER_TOTAL_W = 6.11e-04
OL_POWER_TOTAL_MW = 0.611

GDS_BYTES = 2895454

# ------------------------------------------------------------- toolchain ----
TOOLS = [
    ("Xilinx Vivado", VIVADO_VERSION, "RTL entry, elaboration, simulation, synthesis, timing and power analysis"),
    ("Vivado Simulator (XSim)", VIVADO_VERSION, "Event-driven simulation of the Verilog testbench"),
    ("Icarus Verilog", "12.0", "Open-source simulator driving the Python regression"),
    ("cocotb", "2.0.1", "Python coroutine-based verification framework"),
    ("Python", "3.13", "Reference model, stimulus, scoreboard and coverage"),
    ("Yosys", YOSYS_VERSION, "Independent open-source logic synthesis cross-check"),
    ("OpenLane", OL_VERSION, "Automated RTL-to-GDSII physical implementation flow"),
    ("OpenROAD", "bundled", "Floorplanning, placement, CTS, routing, STA"),
    ("Magic", "bundled", "Layout generation, GDSII stream-out, design rule check"),
    ("Netgen", "bundled", "Layout-versus-schematic comparison"),
    ("KLayout", "bundled", "Independent GDSII stream-out and layout viewing"),
    ("SkyWater SKY130 PDK", PDK, "130 nm open process design kit and standard cell library"),
    ("Docker Desktop", "29.4.2", "Container runtime that hosts the OpenLane image"),
    ("Visual Studio Code", "current", "Editor used for the Python and configuration files"),
]
