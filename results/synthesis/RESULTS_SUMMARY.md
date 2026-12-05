# Synthesis Results Summary

**Project:** Design Implementation of an 8-Bit Arithmetic Calculator Using Verilog from RTL-to-GDSII
**Tool:** AMD Vivado 2024.2.1
**Target device:** `xc7a35tcpg236-1` (Artix-7)
**Clock constraint:** 100 MHz (10.000 ns period), defined in `02_Vivado/timing.xdc`

> The target device is required only because Vivado mandates a target part
> before a project can be created. This project is not board-based: no
> bitstream is generated and no pin constraints are defined. Physical
> implementation is carried out separately in an ASIC flow.

---

## Resource utilisation

| Resource | Used | Available | Utilisation |
|----------|------|-----------|-------------|
| Slice LUTs | **193** | 20,800 | 0.93 % |
| — LUT as Logic | 193 | 20,800 | 0.93 % |
| — LUT as Memory | 0 | 9,600 | 0.00 % |
| Slice Registers (Flip-Flops) | **86** | 41,600 | 0.21 % |
| — Register as Flip Flop | 86 | 41,600 | 0.21 % |
| — Register as Latch | **0** | 41,600 | 0.00 % |
| F7 Muxes | 0 | 16,300 | 0.00 % |
| F8 Muxes | 0 | 8,150 | 0.00 % |

Total cells after synthesis: **374**

Two things worth pointing out:

- **Zero latches inferred.** Every register is a proper flip-flop. Inferred
  latches are the classic symptom of an incompletely specified combinational
  block, so a latch count of zero is evidence the RTL is cleanly written.
- **All 86 registers have a synchronous reset enable**, consistent with the
  single synchronous active-low reset used throughout the design.

---

## Timing

| Metric | Value | Meaning |
|--------|-------|---------|
| **WNS** (Worst Negative Slack) | **+5.276 ns** | Setup timing met, with margin |
| TNS (Total Negative Slack) | 0.000 ns | No path fails setup |
| TNS Failing Endpoints | **0 of 150** | — |
| **WHS** (Worst Hold Slack) | **+0.139 ns** | Hold timing met |
| THS Failing Endpoints | **0 of 150** | — |
| WPWS (Pulse Width Slack) | +4.500 ns | Clock pulse width met |

> **All user specified timing constraints are met.**

### Maximum operating frequency

```
Clock period constraint : 10.000 ns
Worst negative slack    :  5.276 ns
Critical path delay     : 10.000 - 5.276 = 4.724 ns

Maximum frequency = 1 / 4.724 ns ≈ 211.7 MHz
```

The design meets timing at 100 MHz with a large margin and could run at
roughly **212 MHz** before the critical path becomes the limit.

The reported critical path does **not** run through the ripple-carry adder, as
we first expected. Vivado reports it inside the restoring divider: from
`div_b_r_reg[4]/C` to `u_div/acc_reg[10]/R`, four logic levels
(LUT2 + LUT3 + LUT4 + LUT5), data path delay 4.111 ns of which 1.123 ns is
logic and 2.988 ns is routing.

The reason is worth stating, because it is the kind of thing timing analysis is
for. The adder, subtractor and multiplier are purely combinational and their
inputs come straight from the primary ports `operand_a` and `operand_b`. Our
`timing.xdc` declares a clock but no input or output delays, so those
input-to-register paths are not timed at all. What is left to time is the
register-to-register paths, and the deepest of those is the divider's
accumulator update, which is re-evaluated on every one of the eight division
cycles. The multiplier is still the largest block by gate count; it is simply
not on a timed path in this constraint set.

---

## Power

| Component | Power |
|-----------|-------|
| **Total On-Chip Power** | **0.077 W** |
| Dynamic | 0.007 W |
| Device Static | 0.070 W |

Dynamic power is very low because the design is small and mostly idle between
operations; the figure is dominated by device static leakage.

> Note: an earlier synthesis run without the clock constraint reported
> 5.024 W. That number was meaningless — with no clock defined, Vivado falls
> back to worst-case default switching assumptions. Always define the clock
> before quoting power.

---

## Cross-check against an independent tool

The same RTL was independently synthesised with **Yosys** (open-source):

| Metric | Vivado | Yosys |
|--------|--------|-------|
| Flip-flops | **86** | **86** |
| Cells | 374 (FPGA primitives) | 906 (generic gates) |

The flip-flop count matches **exactly** across two completely independent
synthesis tools. The cell counts differ because the two tools target different
libraries — Vivado maps to Artix-7 LUTs and slices, Yosys to generic logic
gates — so the numbers are not directly comparable, but the sequential element
count is a tool-independent property of the design and agreeing on it is a
meaningful check.

---

## Files in this directory

| File | Contents |
|------|----------|
| `utilization_synth.rpt` | Full resource utilisation report |
| `timing_synth.rpt` | Full timing summary and path analysis |
| `power_synth.rpt` | Full power analysis |
| `RESULTS_SUMMARY.md` | This summary |

To regenerate all of these:

```
vivado -mode batch -source 02_Vivado/add_constraints_and_resynth.tcl
```
