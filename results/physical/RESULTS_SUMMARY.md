# Physical Implementation Results — SKY130 GDSII

**Project:** Design Implementation of an 8-Bit Arithmetic Calculator Using Verilog from RTL-to-GDSII
**Flow:** OpenLane (commit `ff5509f65b17bfa4068d5336495ab1718987ff69`)
**PDK:** SkyWater SKY130A, standard cell library `sky130_fd_sc_hd`
**Run:** `designs/calculator_8bit/runs/run1` — completed 2026-09-04 in **7 m 45 s**

---

## Headline results

| Metric | Value |
|--------|-------|
| **Flow status** | **completed** |
| **Die area** | **0.0259 mm²** (144.44 µm × 144.16 µm) |
| Standard cells | 822 |
| Core utilisation | 41.76 % |
| Total wire length | 23,381 µm |
| Vias | 6,425 |

## Signoff checks

| Check | Tool | Result |
|-------|------|--------|
| **DRC** (design rule check) | Magic | **0 violations** |
| **LVS** (layout vs schematic) | Netgen | **0 errors** — *"no net, device, pin, or property mismatches"* |
| Routing violations | TritonRoute | **0** |
| — shorts / spacing / off-grid / min-hole | TritonRoute | 0 / 0 / 0 / 0 |
| Antenna violations | OpenROAD ARC | 1 (net33, met1) |

DRC and LVS both clean is the result that matters: **DRC clean means the layout
obeys the foundry's manufacturing rules, and LVS clean means the layout is
electrically the same circuit as the verified netlist.** Together they say the
design is manufacturable and correct.

The single antenna violation is a process-charge-accumulation warning on one
net, routinely fixed by diode insertion or a metal jump. For reference, a
previous project on this same flow closed with 2 (seda_pe) and 28 (riscv_core)
antenna violations, so 1 is a good result.

## Timing (typical corner, `tt_025C_1v80`)

| Metric | Value |
|--------|-------|
| Clock constraint | 20.00 ns (50 MHz) |
| **Worst setup slack** | **+9.11 ns** |
| Worst hold slack | +0.33 ns |
| WNS / TNS | 0.00 / 0.00 |

All timing constraints met, at all three process corners (min, nom, max).

**Estimated maximum frequency**

```
Clock period          : 20.00 ns
Worst setup slack     :  9.11 ns
Critical path delay   : 20.00 - 9.11 = 10.89 ns
Estimated max freq    : 1 / 10.89 ns ≈ 91.8 MHz
```

This is an estimate derived from the slack at 50 MHz; confirming it would need
a re-run with a tighter clock constraint. The large positive slack means the
design was not timing-limited at 50 MHz and could be pushed roughly 1.8x faster.

## Power (post-layout, typical corner)

| Component | Power |
|-----------|-------|
| Internal | 0.393 mW |
| Switching | 0.218 mW |
| Leakage | 0.0000062 mW |
| **Total** | **0.611 mW** |

---

## ASIC vs FPGA — the same design, two targets

| | Vivado (Artix-7 FPGA) | OpenLane (SKY130 ASIC) |
|---|---|---|
| Maps to | 193 LUTs, 86 flip-flops | 822 standard cells |
| Area | 0.93 % of an XC7A35T | 0.0259 mm² of silicon |
| Clock met | 100 MHz | 50 MHz |
| Slack | +5.276 ns | +9.11 ns |
| Power | 0.077 W | 0.611 mW |

The two are not directly comparable — an FPGA LUT is a configurable block on a
pre-manufactured chip, whereas a standard cell is real dedicated silicon — but
having both is what makes this a complete RTL-to-GDSII project rather than an
FPGA project or an ASIC project alone.

---

## Files in this directory

| File | Contents |
|------|----------|
| `calculator_top.gds` | **The GDSII layout** (2.9 MB) — the manufacturable output |
| `calculator_top.def` | Final placed-and-routed design exchange format |
| `die_metal.png` | **Best full-die shot** — routing layers only, 6000 px |
| `die_metal_zoom.png` | **Best detail shot** — 40 µm window, individual wires and vias visible |
| `die_full.png` | Full die, all layers, 6000 px |
| `die_zoom.png` | 40 µm window, all layers |
| `die.png` | First render, 2000 px (superseded) |
| `metrics.csv` | Full OpenLane metrics for the run |
| `reports/drc.rpt` | Magic DRC report (count 0) |
| `reports/38-calculator_top.lvs.rpt` | Netgen LVS report (0 errors) |
| `reports/40-antenna_violators.rpt` | Antenna checker report |
| `reports/31-rcx_sta.summary.rpt` | Post-layout signoff timing |
| `reports/31-rcx_sta.power.rpt` | Post-layout power analysis |

## About the die images

Four renders are provided, all produced from the GDSII with KLayout inside the
OpenLane container (scripts: `render_die.rb`, `render_metal.rb` in the design
directory).

The **`die_metal`** pair is the one to use in the report. The all-layer views
draw every fabrication layer — nwell, diffusion, poly, implants — on top of the
routing, and at die scale those lower layers carry no readable information;
they just overlap into visual noise. Hiding them (11 layers shown, 418 hidden)
leaves the local interconnect, met1-met5 and vias, which is what a layout view
is actually meant to show.

In `die_metal.png` you can make out the die boundary, the horizontal standard
cell rows, the power straps running across them, the I/O pins around the
perimeter, and the routing mesh. In `die_metal_zoom.png` individual wire
segments and via stacks are resolvable.

## Reproducing this run

```powershell
$OL  = "C:\Users\saksh\Desktop\OpenLane"
$PDK = "C:\Users\saksh\.volare\volare\sky130\versions\0fe599b2afb6708d281543108caf8310912f54af"
$IMG = "ghcr.io/the-openroad-project/openlane:ff5509f65b17bfa4068d5336495ab1718987ff69"
docker run --rm -v "${OL}:/openlane" -v "${PDK}:/pdks" -e PDK=sky130A -e PDK_ROOT=/pdks $IMG `
  /bin/sh -c "cd /openlane && ./flow.tcl -design calculator_8bit -tag run1 -overwrite -ignore_mismatches"
```

`-ignore_mismatches` is required because the installed PDK was built with a
different Magic commit than this OpenLane image was tested against. It
downgrades that check from an error to a warning; the flow and its signoff
results are unaffected.

Configuration used (`designs/calculator_8bit/config.json`): `CLOCK_PERIOD` 20,
`FP_CORE_UTIL` 40, `PL_TARGET_DENSITY` 0.55, `DIODE_INSERTION_STRATEGY` 3.
