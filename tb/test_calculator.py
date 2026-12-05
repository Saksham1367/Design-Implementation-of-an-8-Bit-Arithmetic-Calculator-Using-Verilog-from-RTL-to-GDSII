"""
test_calculator.py -- cocotb testbench for calculator_top.

Verification architecture
-------------------------
This testbench implements the same component roles that UVM provides,
without the UVM class library (which is disproportionate for a single
combinational-plus-FSM DUT):

    UVM component      here
    -------------      ----------------------------------------
    sequencer          directed vector lists / random_stimulus
    driver             CalcDriver.send()
    monitor            CalcDriver.send() samples on the done pulse
    scoreboard         Scoreboard.check()  (vs calc_model.predict)
    coverage collector CoverageCollector   (functional cover bins)

Every test is self-checking: nothing is verified by eyeballing a
waveform. A failure raises an assertion naming the exact operands.
"""

import os
import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ClockCycles

from calc_model import (
    MASK, WIDTH, VALID_OPS,
    OP_ADD, OP_SUB, OP_MUL, OP_DIV,
    predict, op_name,
)

CLK_PERIOD_NS = 10
TIMEOUT_CYCLES = 64          # generous: DIV needs about WIDTH+3 cycles


# ======================================================================
# Scoreboard
# ======================================================================
class Scoreboard:
    """Compares every observed transaction against the reference model."""

    def __init__(self, dut):
        self.dut = dut
        self.checked = 0

    def check(self, opcode, a, b, observed):
        exp = predict(opcode, a, b)
        self.checked += 1

        mismatches = [
            "{}: got {}, expected {}".format(k, observed[k], exp[k])
            for k in exp
            if observed[k] != exp[k]
        ]
        if mismatches:
            raise AssertionError(
                "MISMATCH on {} a={} b={} (0x{:02X}, 0x{:02X})\n  {}".format(
                    op_name(opcode), a, b, a, b, "\n  ".join(mismatches)
                )
            )


# ======================================================================
# Functional coverage
# ======================================================================
class CoverageCollector:
    """
    Records which interesting input conditions the stimulus actually hit.

    Same idea as a SystemVerilog covergroup: it answers "did we really
    test the corner, or did random simply never get there?"
    """

    BINS = [
        "op_add", "op_sub", "op_mul", "op_div",
        "a_zero", "a_max", "a_mid",
        "b_zero", "b_max", "b_mid",
        "add_carry_out", "add_no_carry",
        "sub_borrow", "sub_no_borrow", "sub_equal",
        "mul_by_zero", "mul_by_one", "mul_overflow_byte",
        "div_by_zero", "div_exact", "div_with_remainder",
        "div_divisor_gt_dividend",
    ]

    OP_BIN = {OP_ADD: "op_add", OP_SUB: "op_sub",
              OP_MUL: "op_mul", OP_DIV: "op_div"}

    def __init__(self):
        self.hits = dict((b, 0) for b in self.BINS)

    def sample(self, opcode, a, b):
        h = self.hits
        if opcode in self.OP_BIN:
            h[self.OP_BIN[opcode]] += 1

        h["a_zero" if a == 0 else "a_max" if a == MASK else "a_mid"] += 1
        h["b_zero" if b == 0 else "b_max" if b == MASK else "b_mid"] += 1

        if opcode == OP_ADD:
            h["add_carry_out" if a + b > MASK else "add_no_carry"] += 1

        elif opcode == OP_SUB:
            if a == b:
                h["sub_equal"] += 1
            h["sub_borrow" if a < b else "sub_no_borrow"] += 1

        elif opcode == OP_MUL:
            if a == 0 or b == 0:
                h["mul_by_zero"] += 1
            if a == 1 or b == 1:
                h["mul_by_one"] += 1
            if a * b > MASK:
                h["mul_overflow_byte"] += 1

        elif opcode == OP_DIV:
            if b == 0:
                h["div_by_zero"] += 1
            else:
                h["div_exact" if a % b == 0 else "div_with_remainder"] += 1
                if b > a:
                    h["div_divisor_gt_dividend"] += 1

    def report(self, dut):
        covered = sum(1 for v in self.hits.values() if v > 0)
        total = len(self.hits)
        lines = [
            "",
            "=" * 62,
            " FUNCTIONAL COVERAGE : {}/{} bins hit ({:.1f}%)".format(
                covered, total, 100.0 * covered / total),
            "=" * 62,
        ]
        for name in self.BINS:
            n = self.hits[name]
            lines.append("   {}  {:<26} {:>7}".format(
                "HIT " if n else "MISS", name, n))
        lines.append("=" * 62)
        dut._log.info("\n".join(lines))
        return covered, total


# ======================================================================
# Driver + monitor
# ======================================================================
class CalcDriver:
    """Drives one operation into the DUT and samples the response."""

    def __init__(self, dut, scoreboard, coverage):
        self.dut = dut
        self.sb = scoreboard
        self.cov = coverage

    async def reset(self):
        dut = self.dut
        dut.rst_n.value = 0
        dut.start.value = 0
        dut.opcode.value = 0
        dut.operand_a.value = 0
        dut.operand_b.value = 0
        await ClockCycles(dut.clk, 3)
        dut.rst_n.value = 1
        await RisingEdge(dut.clk)

    async def send(self, opcode, a, b):
        """Drive one transaction, wait for done, score it, sample coverage."""
        dut = self.dut

        # ---- driver ----------------------------------------------------
        dut.opcode.value = opcode
        dut.operand_a.value = a
        dut.operand_b.value = b
        dut.start.value = 1
        await RisingEdge(dut.clk)
        dut.start.value = 0

        # ---- monitor: wait for the done pulse --------------------------
        saw_done = False
        for _ in range(TIMEOUT_CYCLES):
            await RisingEdge(dut.clk)
            if int(dut.done.value) == 1:
                saw_done = True
                break
        if not saw_done:
            raise AssertionError(
                "TIMEOUT: no done after {} cycles for {} a={} b={}".format(
                    TIMEOUT_CYCLES, op_name(opcode), a, b)
            )

        observed = {
            "result":     int(dut.result.value),
            "zero":       int(dut.flag_zero.value),
            "carry":      int(dut.flag_carry.value),
            "borrow":     int(dut.flag_borrow.value),
            "div_zero":   int(dut.flag_div_zero.value),
            "invalid_op": int(dut.flag_invalid_op.value),
        }

        # ---- scoreboard + coverage -------------------------------------
        self.sb.check(opcode, a, b, observed)
        self.cov.sample(opcode, a, b)
        return observed


async def setup(dut):
    """Start the clock, reset the DUT, return (driver, scoreboard, coverage)."""
    cocotb.start_soon(Clock(dut.clk, CLK_PERIOD_NS, "ns").start())
    sb = Scoreboard(dut)
    cov = CoverageCollector()
    drv = CalcDriver(dut, sb, cov)
    await drv.reset()
    return drv, sb, cov


# ======================================================================
# Tests
# ======================================================================
@cocotb.test()
async def test_reset(dut):
    """Reset drives result and all flags to a known-zero state."""
    drv, sb, cov = await setup(dut)
    assert int(dut.result.value) == 0, "result not cleared by reset"
    assert int(dut.busy.value) == 0, "busy asserted after reset"
    for f in ("flag_zero", "flag_carry", "flag_borrow",
              "flag_div_zero", "flag_invalid_op"):
        assert int(getattr(dut, f).value) == 0, f + " not cleared by reset"
    dut._log.info("Reset state clean.")


@cocotb.test()
async def test_directed_corners(dut):
    """Hand-picked corner cases: identities, extremes, overflow, div-by-zero."""
    drv, sb, cov = await setup(dut)

    vectors = [
        # --- ADD ---
        (OP_ADD, 0,   0),      # identity
        (OP_ADD, 0,   255),
        (OP_ADD, 255, 0),
        (OP_ADD, 255, 255),    # widest carry-out
        (OP_ADD, 1,   255),    # carry rippling the full width
        (OP_ADD, 128, 128),    # exact carry boundary
        (OP_ADD, 127, 1),      # signed-boundary crossing
        # --- SUB ---
        (OP_SUB, 0,   0),
        (OP_SUB, 255, 255),    # zero result
        (OP_SUB, 0,   1),      # borrow / underflow
        (OP_SUB, 0,   255),
        (OP_SUB, 255, 0),
        (OP_SUB, 128, 129),    # borrow by one
        # --- MUL ---
        (OP_MUL, 0,   0),
        (OP_MUL, 0,   255),
        (OP_MUL, 1,   255),    # multiplicative identity
        (OP_MUL, 255, 1),
        (OP_MUL, 255, 255),    # 0xFE01, widest product
        (OP_MUL, 16,  16),     # 0x0100, crosses the byte boundary
        (OP_MUL, 128, 2),
        # --- DIV ---
        (OP_DIV, 0,   1),
        (OP_DIV, 255, 1),      # division identity
        (OP_DIV, 255, 255),    # quotient 1, remainder 0
        (OP_DIV, 1,   255),    # divisor > dividend
        (OP_DIV, 100, 7),      # 14 remainder 2
        (OP_DIV, 254, 2),      # exact
        (OP_DIV, 255, 2),      # 127 remainder 1
        (OP_DIV, 0,   0),      # divide by zero
        (OP_DIV, 255, 0),      # divide by zero, max dividend
        (OP_DIV, 7,   0),
    ]

    for opcode, a, b in vectors:
        await drv.send(opcode, a, b)

    dut._log.info("{} directed vectors passed.".format(sb.checked))


@cocotb.test()
async def test_invalid_opcode(dut):
    """Unused opcodes retire in one cycle with flag_invalid_op set."""
    drv, sb, cov = await setup(dut)
    for opcode in (0b100, 0b101, 0b110, 0b111):
        obs = await drv.send(opcode, 0xAB, 0xCD)
        assert obs["invalid_op"] == 1, "opcode {:03b} not flagged".format(opcode)
    dut._log.info("All 4 unused opcodes flagged correctly.")


@cocotb.test()
async def test_back_to_back(dut):
    """
    Operations issued back to back, mixing the single-cycle units with the
    multi-cycle divider, to shake out FSM handshake bugs.
    """
    drv, sb, cov = await setup(dut)
    seq = [
        (OP_DIV, 200, 3), (OP_ADD, 1, 2), (OP_DIV, 99, 9),
        (OP_MUL, 12, 12), (OP_DIV, 0, 0), (OP_SUB, 5, 9),
        (OP_DIV, 255, 16), (OP_DIV, 17, 17), (OP_ADD, 255, 255),
    ]
    for opcode, a, b in seq:
        await drv.send(opcode, a, b)
    dut._log.info("{} back-to-back operations passed.".format(sb.checked))


@cocotb.test()
async def test_random_constrained(dut):
    """
    Constrained-random regression across all four operations.

    Operand distribution is deliberately weighted towards corner values
    (0, 1, 255, powers of two) as well as uniform values -- purely uniform
    random almost never lands on a corner, even in an 8-bit space.
    """
    drv, sb, cov = await setup(dut)
    n = int(os.environ.get("RANDOM_ITERATIONS", "1500"))
    random.seed(int(os.environ.get("RANDOM_SEED", "20260831")))

    corners = [0, 1, 2, 15, 16, 64, 127, 128, 129, 254, 255]

    def rand_operand():
        r = random.random()
        if r < 0.30:
            return random.choice(corners)
        if r < 0.40:
            return 1 << random.randint(0, WIDTH - 1)
        return random.randint(0, MASK)

    for _ in range(n):
        await drv.send(random.choice(VALID_OPS), rand_operand(), rand_operand())

    dut._log.info("{} constrained-random operations passed.".format(sb.checked))
    covered, total = cov.report(dut)
    assert covered == total, (
        "Functional coverage incomplete: {}/{} bins hit. "
        "Increase RANDOM_ITERATIONS or add directed vectors.".format(
            covered, total)
    )


@cocotb.test(skip=os.environ.get("EXHAUSTIVE", "0") != "1")
async def test_exhaustive(dut):
    """
    Full sweep of every operand pair, for every operation.

    This is a proof rather than a sample: for an 8-bit datapath the input
    space is small enough to enumerate completely, so passing this means
    the calculator is exhaustively verified. Opt in with EXHAUSTIVE=1.
    """
    drv, sb, cov = await setup(dut)
    for opcode in VALID_OPS:
        for a in range(256):
            for b in range(256):
                await drv.send(opcode, a, b)
        dut._log.info("{}: all 65536 operand pairs passed.".format(
            op_name(opcode)))
    dut._log.info("EXHAUSTIVE PASS -- {} operations checked.".format(sb.checked))
