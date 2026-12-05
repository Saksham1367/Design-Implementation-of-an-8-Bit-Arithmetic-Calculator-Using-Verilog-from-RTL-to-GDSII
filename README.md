# 8-Bit Arithmetic Calculator — RTL to GDSII

An 8-bit arithmetic unit written in Verilog and carried all the way from
register-transfer level description to a manufacturable GDSII layout on the
SkyWater SKY130 130 nm open process — verified exhaustively, implemented on
both an FPGA and an ASIC flow, and completed entirely on a laptop with no
commercial EDA licence on the physical side.

Minor project, Department of Electronics & Communication Engineering,
Guru Tegh Bahadur Institute of Technology, GGSIPU, New Delhi.

---

## Results at a glance

| | FPGA — Artix-7 `xc7a35tcpg236-1` | ASIC — SKY130 `sky130_fd_sc_hd` |
|---|---|---|
| Logic | **193** lookup tables | **822** standard cells |
| Flip-flops | **86** | **86** |
| Clock target | 100 MHz | 50 MHz |
| Timing | met, **+5.276 ns** slack | met, **0.0 ns** WNS |
| Power | 0.077 W | **0.611 mW** |
| Die area | — | **0.025912 mm²** (155.70 × 166.42 µm) |
| Sign-off | 0 failing endpoints | **0 DRC, 0 LVS, 0 routing violations** |
| Flow runtime | — | **7 min 32 s** |

**Verification:** 230/230 directed checks, **262,144 exhaustive operations with
zero mismatches**, 22/22 functional coverage bins, and the same exhaustive
regression re-run against the post-synthesis gate-level netlist — passing
unchanged.

---

## What makes this different

Most calculator projects write `a + b` and let the synthesis tool decide what
hardware to build. We imposed one rule on ourselves at the start:

> **No Verilog arithmetic operator appears anywhere in the design.**
> No `+`, no `-`, no `*`, no `/`.

Every operation is built upwards from a single-bit full adder and a single-bit
full subtractor:

```verilog
// rtl/full_adder.v — the only primitive in the entire design
assign sum  = a ^ b ^ cin;
assign cout = (a & b) | (b & cin) | (a & cin);
```

The consequences are measurable, not cosmetic:

- **Zero DSP blocks inferred.** A design written with `*` would almost
  certainly have been mapped onto the FPGA's hard multipliers. Ours occupies
  general logic, because the tool never recognises a multiplication.
- **The divider needs no comparator.** A restoring divider normally needs both
  a subtractor and a magnitude comparator. The borrow output of our
  ripple-borrow subtractor is asserted exactly when the remainder is smaller
  than the divisor, so the comparison comes free with the trial subtraction.
  That reuse is only visible because the subtraction is a named module rather
  than an operator.
- **Cost is attributable.** The divider holds 234 of the 238 LUT cells. One
  operation out of four accounts for almost all the logic, and we can say so
  because each operation is its own module.

---

## Architecture

Seven modules, each built from the one below it.

| Module | Type | Built from |
|---|---|---|
| `full_adder` | combinational | two Boolean equations |
| `full_subtractor` | combinational | two Boolean equations |
| `ripple_carry_adder` | combinational | 8 full adders |
| `ripple_borrow_subtractor` | combinational | 8 full subtractors |
| `array_multiplier` | combinational | 64 AND gates + 56 full adders (7 rows) |
| `restoring_divider` | sequential | 8 cycles, reuses the subtractor |
| `calculator_top` | sequential | operand mux, 2-state FSM, flag logic |

<p align="center">
  <img src="results/schematics/A2_sources_hierarchy.png" width="85%"><br>
  <em>Elaborated design hierarchy — the eight <code>full_adder</code> instances
  are explicit in the source, not inferred</em>
</p>

The interface is a synchronous request/acknowledge handshake: a one-cycle
`start` pulse latches the opcode and operands, `busy` is held while an
operation is in flight, and `done` pulses for one cycle when the 16-bit
`result` is valid. Five status flags report zero, carry, borrow, divide-by-zero
and invalid opcode.

| Operation | Opcode | Latency | Result field |
|---|---|---|---|
| Addition | `000` | 1 cycle | `{7'b0, carry, sum[7:0]}` |
| Subtraction | `001` | 1 cycle | `{8'b0, diff[7:0]}` |
| Multiplication | `010` | 1 cycle | `product[15:0]` |
| Division | `011` | 8 cycles | `{remainder[7:0], quotient[7:0]}` |

<p align="center">
  <img src="results/schematics/B3_schematic_adder.png" width="47%">
  <img src="results/schematics/B5_schematic_divider.png" width="47%"><br>
  <em>Left: the 8-bit ripple-carry adder, carry chain visible.
  Right: the restoring divider.</em>
</p>

---

## Verification

The design was checked in **two independent environments** that share no code,
no language and no simulator — so a mistake in one cannot hide a mistake in the
design.

| | Environment 1 | Environment 2 |
|---|---|---|
| Language | Verilog | Python 3.13 |
| Framework | hand-written testbench | cocotb 2.0.1 |
| Simulator | Vivado XSim | Icarus Verilog |
| Stimulus | 28 directed cases + random | directed + random + **exhaustive** |
| Checks | 230 | **262,144** |
| Result | **230 / 230 passed** | **6 / 6 tests passed** |

The Python reference model is deliberately written **using the operators the
design under test is forbidden to use**. The two sides of every comparison
therefore have no shared implementation and no shared misconception — they
agree only if the structural hardware computes what ordinary arithmetic
computes.

Because the operands are 8 bits wide, the input space is small enough to sweep
completely, and we swept it: all 65,536 operand pairs for each of the four
operations.

<p align="center">
  <img src="results/simulation/C9_exhaustive_262144.png" width="85%"><br>
  <em>262,144 checked operations, zero mismatches</em>
</p>

Exhaustive stimulus makes input coverage complete by construction, but says
nothing about which *behaviours* were reached — so a functional coverage model
was kept alongside it. All 22 bins were hit, including the ones random stimulus
rarely reaches on its own: equal operands (3 hits), divide-by-zero (14),
multiply-by-zero (24).

<p align="center">
  <img src="results/simulation/C7_functional_coverage.png" width="85%"><br>
  <em>22 of 22 functional coverage bins hit</em>
</p>

### Waveforms

<p align="center">
  <img src="results/waveforms/W2_wave_add_carry.png" width="47%">
  <img src="results/waveforms/W3_wave_sub_borrow.png" width="47%"><br>
  <em>Addition with carry out · Subtraction with borrow</em>
</p>
<p align="center">
  <img src="results/waveforms/W4_wave_mul_full.png" width="47%">
  <img src="results/waveforms/W5_wave_div_multicycle.png" width="47%"><br>
  <em>Multiplication, full 16-bit product · Multi-cycle division handshake</em>
</p>

All six waveform captures are in [`results/waveforms/`](results/waveforms/).

### Gate-level re-verification

It is usual to assert that synthesis preserves behaviour and move on. We
re-ran the **entire regression, exhaustive sweep included**, against the
gate-level netlist produced by Yosys, with the netlist substituted for the RTL
and nothing else changed. All tests passed unchanged. The claim that synthesis
preserved behaviour is therefore a measurement over the complete input space,
not an expectation.

---

## FPGA implementation

Synthesised and implemented in Vivado 2024.2.1 for an Artix-7 part.

| Resource | Used | Available | % |
|---|---|---|---|
| Lookup tables | 193 | 20,800 | 0.93 |
| Flip-flops | 86 | 41,600 | 0.21 |
| Bonded I/O | 45 | 106 | 42.45 |
| DSP blocks | **0** | 90 | 0.00 |
| Inferred latches | **0** | — | — |

Timing closes with margin: worst negative slack **+5.276 ns** against the 10 ns
constraint, worst hold slack +0.139 ns, zero failing endpoints across 150
setup endpoints, giving an estimated maximum of about 212 MHz.

An independent synthesis run in **Yosys** reports 906 generic cells and the
same **86 flip-flops** Vivado inferred. The cell counts are not comparable —
one tool counts generic gates, the other packed LUTs — but the flip-flop count
is technology-independent, and two tools agreeing on it means both extracted
the same sequential structure from the source.

<p align="center">
  <img src="results/synthesis/D10_device_view.png" width="85%"><br>
  <em>The implemented design on the Artix-7 die</em>
</p>

---

## ASIC implementation

The same unmodified RTL was taken through the **OpenLane** flow on the
SkyWater **SKY130** open process — all 41 steps, from synthesis through
floorplanning, power distribution, placement, clock-tree synthesis, routing and
parasitic extraction to DRC, LVS and GDSII stream-out.

| | |
|---|---|
| Die area | **0.025912 mm²** (155.70 × 166.42 µm) |
| Core | 144.44 × 144.16 µm = 20,822 µm² |
| Logic standard cells | **822** |
| All cell instances | 2,876 (incl. 1,129 decap, 302 well taps, 486 fill) |
| Core utilisation | 41.76 % |
| Routed wire | 23,381 µm across 5 metal layers, 6,425 vias |
| Signed-off power | **0.611 mW** |
| DRC / LVS / routing | **0 / 0 / 0** |
| Antenna | 1 violation (1 pin, 1 net) |
| Runtime | **7 min 32 s**, 551 MB peak memory |

Only 822 of the 2,876 cell instances on the finished die implement logic. The
rest are physical-only cells — decoupling capacitors, well taps and fill —
present because a layout has to be manufacturable, not merely correct.

<p align="center">
  <img src="results/physical/E9_die_full_metal.png" width="52%">
  <img src="results/physical/E10_die_zoom_metal.png" width="42%"><br>
  <em>The finished SKY130 layout, all metal layers — and a detail view</em>
</p>

<p align="center">
  <img src="results/physical/E6_drc_clean.png" width="47%">
  <img src="results/physical/E7_lvs_clean.png" width="47%"><br>
  <em>Magic reports 0 design-rule violations · Netgen reports 0 LVS errors</em>
</p>

---

## A result that contradicted our own prediction

This was the most instructive part of the project, and we report it because we
got it wrong.

The multiplier is 7 rows of ripple-carry adder in series and is plainly the
longest chain of combinational logic in the design. We wrote that prediction
into a comment at the head of `array_multiplier.v` and expected static timing
analysis to name it. **It named the divider instead** — a path from the
divider's latched operand register through four levels of LUT logic to its
accumulator register, 4.111 ns long, every cell inside `u_div`.

The explanation is in the constraints, and specifically in what we left out.
Timing analysis only examines paths between start points and end points, and a
path beginning at a primary input is analysed only if `set_input_delay` has
told the tool when that input becomes valid. Our constraint file contains no
such statement, because the design targets no particular board and inventing
external delays would produce numbers that look more rigorous while being less
true.

The adder, subtractor and multiplier are all combinational and all fed directly
from the primary operand inputs. Every path through them is an
input-to-register path — and every one of them was therefore **not timed at
all**. The divider is the exception: it reads registers the top level latched,
and writes its own accumulator, so its paths run register to register.

Both statements are true at once:

- the **longest combinational chain** is in the multiplier — a property of the
  structure;
- the **critical path** is in the divider — a property of the paths that were
  timed under this constraint set.

A timing report answers the question the constraints asked. Nothing in the tool
output announces which paths were excluded.

<p align="center">
  <img src="results/synthesis/D6b_critical_path_datapath.png" width="85%"><br>
  <em>The reported critical path, cell by cell — every element inside the divider</em>
</p>

One further number from the same report: of the 4.111 ns data-path delay, only
1.123 ns is logic and **2.988 ns (72.7 %) is routing**, through just 4 levels
of logic. Interconnect dominates even at this scale.

---

## Repository layout

```
rtl/            the seven Verilog modules
tb/             Verilog testbench, cocotb testbench, reference model, runner
constraints/    timing.xdc
synth/          Yosys script, generic netlist, synthesis logs
openlane/       config.json, flow scripts, sign-off reports, final GDS/DEF/SDC
results/
  schematics/   elaborated hierarchy and per-module schematics
  waveforms/    six annotated simulation captures
  simulation/   console transcripts, exhaustive and coverage reports
  synthesis/    utilisation, timing, power, critical path, device views
  physical/     flow completion, DRC/LVS sign-off, die renders, metrics
docs/           final report, viva presentation
  src/          the generators that build those documents
```

Every number quoted in the report and the presentation is read from a single
`docs/src/report_src/facts.py`, so the documents cannot drift apart from each
other or from the measured results.

---

## Reproducing the results

**Simulation and exhaustive verification** (needs Python 3, cocotb, Icarus Verilog):

```bash
python tb/run_sim.py                # directed + random regression
python tb/run_sim.py --exhaustive   # all 262,144 operations
```

**Open-source synthesis** (needs Yosys):

```bash
python synth/run_synth.py
```

**Full RTL-to-GDSII flow** (needs Docker and the SKY130 PDK; ~7.5 minutes):

```powershell
$env:OPENLANE_ROOT = "<path to your OpenLane checkout>"
$env:PDK_ROOT      = "<path to your volare sky130 version>"
.\openlane\run_flow.ps1
```

A shorter variant, `openlane\run_stages_demo.ps1`, runs the real flow through
synthesis, floorplan, placement and clock-tree synthesis in about two and a
half minutes.

> `-ignore_mismatches` is required in both: the installed PDK was built with a
> different Magic revision from the one the container image expects, and the
> flow aborts without it.

**FPGA flow:** open `constraints/timing.xdc` and `rtl/` in Vivado 2024.2 or
later, target `xc7a35tcpg236-1`, and run synthesis and implementation.

---

## Documents

| Document | |
|---|---|
| [Project report](docs/Minor_Project_Report.pdf) | 142 pages — full design, verification and implementation write-up |
| [Viva presentation](docs/Viva_Presentation.pdf) | 12 slides |

---

## Tools

| Stage | Tool | Licence |
|---|---|---|
| RTL entry, simulation, FPGA synthesis, STA, power | Xilinx Vivado 2024.2.1 | commercial |
| Open-source simulation | Icarus Verilog 12.0 | free |
| Verification framework | cocotb 2.0.1 + Python 3.13 | free |
| Open-source synthesis | Yosys 0.64 | free |
| Physical implementation | OpenLane v1.0.2 / OpenROAD | free |
| Layout, DRC, stream-out | Magic | free |
| Layout-versus-schematic | Netgen | free |
| Layout rendering | KLayout | free |
| Process design kit | SkyWater SKY130A | free |

The entire physical half of the flow — synthesis through GDSII, including
sign-off — uses no commercial licence and runs on a laptop.

---

## Authors

**Saksham Dhingra** · **Reet Anand**
Department of Electronics & Communication Engineering
Guru Tegh Bahadur Institute of Technology, GGSIPU, New Delhi

Under the supervision of **Assistant Prof. Varsha Gupta**.
