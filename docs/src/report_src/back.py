# -*- coding: utf-8 -*-
"""References and appendices."""

import io
import os

import facts as F

RTL = r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/01_RTL"
SIM = r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/03_Simulation"
WORK = r"C:/Users/saksh/Desktop/Minor Project-Calculator(RTL TO GDS11)"
VIV = r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/02_Vivado"


def read(path):
    try:
        with io.open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read().replace("\t", "    ").rstrip("\n")
    except OSError:
        return "[ file not available: %s ]" % path


REFERENCES = [
    "IEEE Standard for Verilog Hardware Description Language, "
    "IEEE Std 1364-2005, IEEE, New York, NY, USA, 2006.",

    "IEEE Standard for SystemVerilog \u2014 Unified Hardware Design, "
    "Specification, and Verification Language, IEEE Std 1800-2017, "
    "IEEE, New York, NY, USA, 2018.",

    "S. Palnitkar, __Verilog HDL: A Guide to Digital Design and Synthesis__, "
    "2nd ed. Upper Saddle River, NJ, USA: Prentice Hall, 2003.",

    "M. D. Ciletti, __Advanced Digital Design with the Verilog HDL__, "
    "2nd ed. Upper Saddle River, NJ, USA: Pearson, 2010.",

    "B. Parhami, __Computer Arithmetic: Algorithms and Hardware Designs__, "
    "2nd ed. New York, NY, USA: Oxford University Press, 2010.",

    "I. Koren, __Computer Arithmetic Algorithms__, 2nd ed. Natick, MA, USA: "
    "A K Peters, 2002.",

    "N. H. E. Weste and D. M. Harris, __CMOS VLSI Design: A Circuits and "
    "Systems Perspective__, 4th ed. Boston, MA, USA: Addison-Wesley, 2010.",

    "J. M. Rabaey, A. Chandrakasan, and B. Nikolic, __Digital Integrated "
    "Circuits: A Design Perspective__, 2nd ed. Upper Saddle River, NJ, USA: "
    "Prentice Hall, 2003.",

    "M. J. S. Smith, __Application-Specific Integrated Circuits__. Boston, "
    "MA, USA: Addison-Wesley, 1997.",

    "C. S. Wallace, \u201cA suggestion for a fast multiplier,\u201d "
    "__IEEE Transactions on Electronic Computers__, vol. EC-13, no. 1, "
    "pp. 14\u201317, Feb. 1964.",

    "L. Dadda, \u201cSome schemes for parallel multipliers,\u201d "
    "__Alta Frequenza__, vol. 34, pp. 349\u2013356, 1965.",

    "A. D. Booth, \u201cA signed binary multiplication technique,\u201d "
    "__The Quarterly Journal of Mechanics and Applied Mathematics__, "
    "vol. 4, no. 2, pp. 236\u2013240, 1951.",

    "J. E. Robertson, \u201cA new class of digital division methods,\u201d "
    "__IRE Transactions on Electronic Computers__, vol. EC-7, no. 3, "
    "pp. 218\u2013222, Sep. 1958.",

    "K. D. Tocher, \u201cTechniques of multiplication and division for "
    "automatic binary computers,\u201d __The Quarterly Journal of Mechanics "
    "and Applied Mathematics__, vol. 11, no. 3, pp. 364\u2013384, 1958.",

    "AMD Xilinx, __Vivado Design Suite User Guide: Synthesis__, UG901. "
    "San Jose, CA, USA: AMD Xilinx, 2024.",

    "AMD Xilinx, __Vivado Design Suite User Guide: Using Constraints__, "
    "UG903. San Jose, CA, USA: AMD Xilinx, 2024.",

    "AMD Xilinx, __7 Series FPGAs Configurable Logic Block User Guide__, "
    "UG474. San Jose, CA, USA: AMD Xilinx, 2016.",

    "Accellera Systems Initiative, __Universal Verification Methodology "
    "(UVM) 1.2 User's Guide__. Elk Grove, CA, USA: Accellera, 2015.",

    "cocotb Development Team, \u201ccocotb documentation.\u201d [Online]. "
    "Available: https://docs.cocotb.org. [Accessed: Nov. 2026].",

    "S. Williams, \u201cIcarus Verilog.\u201d [Online]. "
    "Available: http://iverilog.icarus.com. [Accessed: Nov. 2026].",

    "C. Wolf, \u201cYosys Open SYnthesis Suite.\u201d [Online]. "
    "Available: https://yosyshq.net/yosys/. [Accessed: Nov. 2026].",

    "T. Ajayi et al., \u201cOpenROAD: Toward a self-driving, open-source "
    "digital layout implementation tool chain,\u201d in __Proc. Government "
    "Microcircuit Applications and Critical Technology Conf. "
    "(GOMACTech)__, Albuquerque, NM, USA, 2019, pp. 1105\u20131110.",

    "M. Shalan and T. Edwards, \u201cBuilding OpenLANE: A 130nm "
    "OpenROAD-based tapeout-ready flow,\u201d in __Proc. IEEE/ACM Int. Conf. "
    "Computer-Aided Design (ICCAD)__, San Diego, CA, USA, 2020, pp. 1\u20136.",

    "R. T. Edwards, \u201cMagic VLSI layout tool.\u201d [Online]. "
    "Available: http://opencircuitdesign.com/magic/. [Accessed: Nov. 2026].",

    "R. T. Edwards, \u201cNetgen: A netlist comparison (LVS) tool.\u201d "
    "[Online]. Available: http://opencircuitdesign.com/netgen/. "
    "[Accessed: Nov. 2026].",

    "KLayout Development Team, \u201cKLayout layout viewer and editor.\u201d "
    "[Online]. Available: https://www.klayout.de. [Accessed: Nov. 2026].",

    "SkyWater Technology and Google, \u201cSkyWater SKY130 PDK "
    "documentation.\u201d [Online]. Available: "
    "https://skywater-pdk.readthedocs.io. [Accessed: Nov. 2026].",

    "Efabless Corporation, \u201cOpenLane: An automated RTL to GDSII flow.\u201d "
    "[Online]. Available: https://github.com/The-OpenROAD-Project/OpenLane. "
    "[Accessed: Nov. 2026].",

    "J. Bhasker and R. Chadha, __Static Timing Analysis for Nanometer "
    "Designs: A Practical Approach__. New York, NY, USA: Springer, 2009.",

    "A. B. Kahng, J. Lienig, I. L. Markov, and J. Hu, __VLSI Physical "
    "Design: From Graph Partitioning to Timing Closure__, 2nd ed. "
    "Cham, Switzerland: Springer, 2022.",
]


def blocks():
    out = []

    # --------------------------------------------------------- references --
    out += [
        ("pb",),                       # References begins on its own page
        ("plain1", "REFERENCES"),
        ("refs", REFERENCES),
        ("pb",),
    ]

    # ----------------------------------------------------------- appendix A
    out += [
        ("appendix", "A", "Verilog Source Code"),
        ("p",
         "This appendix reproduces the complete synthesisable source of the "
         "design, in the order in which the modules are built up: the two "
         "single-bit cells first, then the structures assembled from them, "
         "then the top level. The files are given exactly as they were "
         "compiled; nothing has been reformatted or abridged."),
        ("h2", "A.1  full_adder.v"),
        ("listing", "`01_RTL/full_adder.v`", read(os.path.join(RTL, "full_adder.v"))),
        ("h2", "A.2  full_subtractor.v"),
        ("listing", "`01_RTL/full_subtractor.v`", read(os.path.join(RTL, "full_subtractor.v"))),
        ("h2", "A.3  ripple_carry_adder.v"),
        ("listing", "`01_RTL/ripple_carry_adder.v`", read(os.path.join(RTL, "ripple_carry_adder.v"))),
        ("h2", "A.4  ripple_borrow_subtractor.v"),
        ("listing", "`01_RTL/ripple_borrow_subtractor.v`", read(os.path.join(RTL, "ripple_borrow_subtractor.v"))),
        ("h2", "A.5  array_multiplier.v"),
        ("listing", "`01_RTL/array_multiplier.v`", read(os.path.join(RTL, "array_multiplier.v"))),
        ("h2", "A.6  restoring_divider.v"),
        ("listing", "`01_RTL/restoring_divider.v`", read(os.path.join(RTL, "restoring_divider.v"))),
        ("h2", "A.7  calculator_top.v"),
        ("listing", "`01_RTL/calculator_top.v`", read(os.path.join(RTL, "calculator_top.v"))),
        ("pb",),
    ]

    # ----------------------------------------------------------- appendix B
    out += [
        ("appendix", "B", "Verification Source Code"),
        ("p",
         "The two verification environments described in Section 2.10. The "
         "Verilog testbench is run under the Vivado Simulator; the Python "
         "environment runs under cocotb driving Icarus Verilog."),
        ("h2", "B.1  tb_calculator_top.v"),
        ("listing", "`03_Simulation/tb_calculator_top.v`",
         read(os.path.join(SIM, "tb_calculator_top.v"))),
        ("h2", "B.2  calc_model.py \u2014 the reference model"),
        ("p",
         "The reference model is written with Python's native arbitrary-"
         "precision integers and the ordinary arithmetic operators, so it "
         "shares no implementation detail with the hardware it checks."),
        ("listing", "`tb/calc_model.py`", read(os.path.join(WORK, "tb", "calc_model.py"))),
        ("h2", "B.3  test_calculator.py \u2014 the cocotb testbench"),
        ("listing", "`tb/test_calculator.py`",
         read(os.path.join(WORK, "tb", "test_calculator.py"))),
        ("pb",),
    ]

    # ----------------------------------------------------------- appendix C
    out += [
        ("appendix", "C", "Constraints, Scripts and Configuration"),
        ("h2", "C.1  timing.xdc \u2014 Vivado timing constraints"),
        ("listing", "`02_Vivado/timing.xdc`", read(os.path.join(VIV, "timing.xdc"))),
        ("h2", "C.2  run_sim.py \u2014 simulation runner"),
        ("listing", "`tb/run_sim.py`", read(os.path.join(WORK, "tb", "run_sim.py"))),
        ("h2", "C.3  run_synth.py \u2014 Yosys synthesis and netlist export"),
        ("listing", "`synth/run_synth.py`", read(os.path.join(WORK, "synth", "run_synth.py"))),
        ("h2", "C.4  config.json \u2014 OpenLane flow configuration"),
        ("listing", "`designs/calculator_8bit/config.json`",
         read(r"C:/Users/saksh/Desktop/OpenLane/designs/calculator_8bit/config.json")),
        ("pb",),
    ]

    # ----------------------------------------------------------- appendix D
    out += [
        ("appendix", "D", "Reproducing the Results"),
        ("p",
         "Every result in this report can be reproduced from the submitted "
         "project directory. The commands below are the ones actually used."),
        ("h2", "D.1  Functional simulation in Vivado"),
        ("p",
         "Open `02_Vivado/calculator_8bit/calculator_8bit.xpr` in Vivado "
         "%s, then in the Flow Navigator select **SIMULATION \u2192 Run "
         "Simulation \u2192 Run Behavioral Simulation**. The transcript of "
         "Section 3.1 appears in the Tcl console and the waveform opens "
         "automatically." % F.VIVADO_VERSION),
        ("h2", "D.2  Python regression"),
        ("code", "Standard regression, then the exhaustive sweep",
         "python tb/run_sim.py\n"
         "python tb/run_sim.py --exhaustive\n"
         "python tb/run_sim.py --waves          # also dump a VCD for GTKWave", 9.0),
        ("h2", "D.3  Gate-level regression"),
        ("code", "Re-run the same tests against the synthesised netlist",
         "python synth/run_synth.py              # writes calculator_top_netlist.v\n"
         "python tb/run_sim.py --netlist --exhaustive", 9.0),
        ("h2", "D.4  Synthesis, timing and power in Vivado"),
        ("code", "Run from the Vivado Tcl console with the project open",
         "launch_runs synth_1 -jobs 4\n"
         "wait_on_run synth_1\n"
         "open_run synth_1 -name synth_1\n"
         "report_utilization      -name util_1\n"
         "report_timing_summary   -name timing_1\n"
         "report_power            -name power_1\n"
         "report_timing -max_paths 1 -nworst 1 -name critpath_1", 9.0),
        ("h2", "D.5  Physical implementation"),
        ("p",
         "With Docker running, the complete flow is launched by the command "
         "given in Section 2.13.2. The outputs appear under "
         "`designs/calculator_8bit/runs/<tag>/`, with the GDSII in "
         "`results/final/gds/calculator_top.gds`, the metrics in "
         "`reports/metrics.csv`, and the sign-off reports in "
         "`reports/signoff/`."),
        ("h2", "D.6  Directory layout of the submission"),
        ("code", None,
         "01_RTL/              the seven synthesisable Verilog files\n"
         "02_Vivado/           Vivado project, Tcl scripts and timing.xdc\n"
         "03_Simulation/       testbench, waveform and console transcript\n"
         "04_Synthesis/        utilisation, timing and power reports\n"
         "05_Physical_GDSII/   GDSII, DEF, metrics, sign-off reports, die views\n"
         "06_Report/           this report and the supporting documents\n"
         "07_Screenshots/      the tool captures reproduced as figures", 9.0),
    ]
    return out
