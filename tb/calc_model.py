"""
calc_model.py -- golden reference model for calculator_top.

This is the "predictor" in verification terms: an independent,
behavioural description of what the DUT *should* do, written in a
different language and by a different method than the RTL. The
scoreboard compares DUT output against this on every transaction.

Writing the reference independently of the RTL is the whole point --
if you translate the Verilog line by line into Python you will simply
reproduce your own bugs and the testbench will happily pass.
"""

WIDTH = 8
MASK = (1 << WIDTH) - 1          # 0xFF
RESULT_MASK = (1 << (2 * WIDTH)) - 1

OP_ADD = 0b000
OP_SUB = 0b001
OP_MUL = 0b010
OP_DIV = 0b011
VALID_OPS = (OP_ADD, OP_SUB, OP_MUL, OP_DIV)

OP_NAMES = {
    OP_ADD: "ADD",
    OP_SUB: "SUB",
    OP_MUL: "MUL",
    OP_DIV: "DIV",
}


def op_name(opcode):
    return OP_NAMES.get(opcode, f"INVALID(0b{opcode:03b})")


def predict(opcode, a, b):
    """Return the expected {result, flags} dict for one operation."""
    exp = {
        "result": 0,
        "zero": 0,
        "carry": 0,
        "borrow": 0,
        "div_zero": 0,
        "invalid_op": 0,
    }

    if opcode == OP_ADD:
        total = a + b                       # up to 9 bits, never truncated
        exp["result"] = total
        exp["carry"] = 1 if total > MASK else 0

    elif opcode == OP_SUB:
        exp["result"] = (a - b) & MASK      # wraps on underflow
        exp["borrow"] = 1 if a < b else 0

    elif opcode == OP_MUL:
        exp["result"] = a * b               # up to 16 bits, exact

    elif opcode == OP_DIV:
        if b == 0:
            # Saturating convention: quotient = all ones, remainder = dividend.
            quotient, remainder = MASK, a
            exp["div_zero"] = 1
        else:
            quotient, remainder = a // b, a % b
        exp["result"] = ((remainder & MASK) << WIDTH) | (quotient & MASK)

    else:
        # Unrecognised opcode retires immediately with result = 0.
        exp["result"] = 0
        exp["invalid_op"] = 1

    exp["result"] &= RESULT_MASK
    exp["zero"] = 1 if exp["result"] == 0 else 0
    return exp
