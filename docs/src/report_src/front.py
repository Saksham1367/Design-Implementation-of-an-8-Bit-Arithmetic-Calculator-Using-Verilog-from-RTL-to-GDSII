# -*- coding: utf-8 -*-
"""Cover, title, certificate, declaration, acknowledgement, abstract and lists."""

import os

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import (WD_ALIGN_PARAGRAPH, WD_LINE_SPACING,
                            WD_TAB_ALIGNMENT, WD_TAB_LEADER)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

import facts as F
from blocks import add_bookmark, add_field, bookmark_name, shade

ARIAL = "Arial"
TNR = "Times New Roman"


def _outline(p, level=0):
    """Make a paragraph count as a level-1 entry for the Contents.

    The starting pages are headed by plain centred paragraphs rather than by
    Word heading styles, because they have to be centred and sized by hand.
    Word's Contents field collects paragraphs by outline level, not by style
    name, so setting the level here is enough to list these pages alongside
    the chapters -- which is what the department's sample report does, with
    the roman numerals picked up automatically from the page itself.
    """
    pPr = p._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:outlineLvl")):
        pPr.remove(old)
    el = OxmlElement("w:outlineLvl")
    el.set(qn("w:val"), str(level))
    pPr.append(el)
    return p


RED = RGBColor(0xC0, 0x00, 0x00)
NAVY = RGBColor(0x1F, 0x38, 0x64)


def _borders(el, val, sz, color, edges=("top", "left", "bottom", "right",
                                        "insideH", "insideV")):
    """Set the borders of a table (or clear them, with val='none')."""
    pr = el._tbl.tblPr
    for old in pr.findall(qn("w:tblBorders")):
        pr.remove(old)
    b = OxmlElement("w:tblBorders")
    for edge in edges:
        e = OxmlElement("w:" + edge)
        e.set(qn("w:val"), val)
        e.set(qn("w:sz"), str(sz))
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), color)
        b.append(e)
    pr.append(b)


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def _cell_text(cell, text, size=12, bold=False, italic=False, font=TNR,
               align=WD_ALIGN_PARAGRAPH.LEFT, color=None, after=0, before=0):
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    if color is not None:
        r.font.color.rgb = color
    return p


def _box_para(cell, text, size=12, bold=False, italic=False,
              align=WD_ALIGN_PARAGRAPH.CENTER, color=None, after=4, before=0,
              spacing=WD_LINE_SPACING.SINGLE):
    p = cell.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing_rule = spacing
    if text:
        r = p.add_run(text)
        r.font.name = TNR
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        if color is not None:
            r.font.color.rgb = color
    return p


def _line(rep, text, size, font=ARIAL, bold=False, after=0, before=0,
          align=WD_ALIGN_PARAGRAPH.CENTER, italic=False, outline=False):
    p = rep.doc.add_paragraph()
    rep._consume_break(p)
    p.alignment = align
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    if outline:
        _outline(p)
    return p


def _toc_only(rep, text):
    """An entry the Contents must show for a page that carries no heading.

    The title page is listed in the sample report's Contents as page i, but
    nothing on the page itself says "Title Page" -- the page is the project
    title. This paragraph supplies the Contents entry and prints as nothing:
    one point tall and white.
    """
    p = rep.doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = Pt(1)
    r = p.add_run(text)
    r.font.name = TNR
    r.font.size = Pt(1)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    _outline(p)
    return p


def _student_block(rep, label):
    _line(rep, "Submitted By", 16, bold=False, after=10)
    for name, enr in F.STUDENTS:
        _line(rep, name, 16, bold=True, after=0)
        _line(rep, "%s %s" % (label, enr), 16, after=10)


def _cover_like(rep, roll_label):
    _line(rep, '"%s"' % F.TITLE, 20, bold=True, after=18)
    _line(rep, "Minor Project", 16, after=22)
    _line(rep, "SUBMITTED IN PARTIAL FULFILLMENT OF THE", 14, after=0)
    _line(rep, "REQUIREMENTS FOR THE AWARD OF THE DEGREE", 14, after=0)
    _line(rep, "OF", 14, after=10)
    _line(rep, "BACHELOR OF TECHNOLOGY", 18, bold=True, after=6)
    _line(rep, "IN", 14, after=6)
    _line(rep, "ELECTRONICS & COMMUNICATION ENGINEERING", 16, bold=True, after=22)
    _student_block(rep, roll_label)

    logo = os.path.join(rep.fig_dir, "gtbit.jpg")
    if os.path.exists(logo):
        p = rep.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(14)
        p.add_run().add_picture(logo, width=Inches(1.25))
    else:
        rep.blank(3)

    _line(rep, F.SESSION, 14, font=TNR, bold=True, after=8)
    _line(rep, F.UNIVERSITY, 14, font=TNR, bold=True, after=8)
    _line(rep, "Guru Tegh Bahadur Institute of Technology", 16, font=TNR,
          bold=True, after=0)
    _line(rep, "G-8 Area, Rajouri Garden, New Delhi-110064", 14, font=TNR,
          bold=True, after=0)


def cover_and_title(rep):
    # The cover is the one page in the report that carries no number at all.
    _cover_like(rep, "Enrollment No.")
    # Roman numbering starts on the title page, which the department's sample
    # report lists in its Contents as page i. Opening a new section here is
    # also what moves us onto the next page, so no separate break is needed.
    rep.new_section(numbering="lowerRoman", start=1)
    _toc_only(rep, "TITLE PAGE")
    _cover_like(rep, "Roll No.")


def certificate(rep):
    """The department's printed certificate: a ruled frame, the institute
    heading, the MINOR PROJECT REPORT banner and the two signature lines.

    Printed landscape, on its own section, exactly as the department's form
    is. The pages either side stay portrait and the roman numbering runs
    straight through, because the new sections do not restart it.
    """
    rep.new_section(landscape=True)
    TW = 10.1                        # 29.7 cm page less two 2 cm margins

    _line(rep, "CERTIFICATE", 14, font=TNR, bold=True, after=2,
          outline=True, align=WD_ALIGN_PARAGRAPH.LEFT)

    outer = rep.doc.add_table(rows=1, cols=1)
    outer.alignment = WD_TABLE_ALIGNMENT.CENTER
    outer.autofit = False
    outer.columns[0].width = Inches(TW)
    cell = outer.cell(0, 0)
    cell.width = Inches(TW)
    _borders(outer, "double", 18, "1F3864")

    # A dotted rule inside the solid one, as on the printed form.
    inner = cell.add_table(rows=1, cols=1)
    inner.alignment = WD_TABLE_ALIGNMENT.CENTER
    inner.autofit = False
    inner.columns[0].width = Inches(TW - 0.30)
    box = inner.cell(0, 0)
    box.width = Inches(TW - 0.30)
    _borders(inner, "dotted", 8, "1F3864")

    _cell_text(box, "", size=6)

    logo = os.path.join(rep.fig_dir, "gtbit.jpg")
    if os.path.exists(logo):
        p = box.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        p.add_run().add_picture(logo, width=Inches(0.55))

    _box_para(box, "GURU TEGH BAHADUR INSTITUTE OF TECHNOLOGY",
              size=14, bold=True, color=NAVY, after=1)
    _box_para(box, "GURU GOBIND SINGH INDRAPRASTHA UNIVERSITY (Affiliated)",
              size=10, bold=True, color=RED, after=1)
    _box_para(box, "G-8 Area, Rajouri Garden, New Delhi-110064",
              size=9, after=8)

    # On the printed form the banner is a red ribbon; a shaded bar prints the
    # same on a mono printer and survives photocopying.
    ban = box.add_table(rows=1, cols=1)
    ban.alignment = WD_TABLE_ALIGNMENT.CENTER
    ban.autofit = False
    ban.columns[0].width = Inches(4.0)
    bc = ban.cell(0, 0)
    bc.width = Inches(4.0)
    _borders(ban, "none", 0, "FFFFFF")
    shade(bc, "C00000")
    _cell_text(bc, "MINOR PROJECT REPORT", size=13, bold=True,
               align=WD_ALIGN_PARAGRAPH.CENTER,
               color=RGBColor(0xFF, 0xFF, 0xFF), before=3, after=3)

    _box_para(box, "", size=8, after=2)

    # The certificate is left as a blank form, the way the department's
    # printed one is: the names, the enrollment numbers and the project title
    # go in by hand once it is signed. Nothing identifying anybody is
    # pre-printed here. The same details are set in type on the title page
    # and the declaration, so nothing is lost by leaving them open here.
    #
    # The rules are dot-leader tab stops rather than typed full stops, so
    # they line up exactly and stay put if the wording is ever edited.
    def rule(pre, stop_in, post="", after=18):
        p = box.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(after)
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.left_indent = Inches(1.0)
        pf.right_indent = Inches(1.0)
        pf.tab_stops.add_tab_stop(Inches(stop_in), WD_TAB_ALIGNMENT.LEFT,
                                  WD_TAB_LEADER.DOTS)
        r = p.add_run(pre + "\t" + post)
        r.font.name = TNR
        r.font.size = Pt(12)
        return p

    rule("This is to certify that", 5.3, " has completed his/her minor project")
    rule("Enrollment No.", 5.3)
    rule("on", 8.1)

    closing = ('submitted in partial fulfilment for the award of the degree '
               'of Bachelor of Technology in Electronics & Communication '
               'Engineering under GGSIPU University, New Delhi.')
    par = _box_para(box, closing, size=12,
                    align=WD_ALIGN_PARAGRAPH.LEFT, after=6,
                    spacing=WD_LINE_SPACING.SINGLE)
    par.paragraph_format.left_indent = Inches(1.0)
    par.paragraph_format.right_indent = Inches(1.0)

    # Blank space above the signature lines, so there is somewhere to sign.
    _box_para(box, "", size=12, after=0)
    _box_para(box, "", size=12, after=2)

    sig = box.add_table(rows=1, cols=2)
    sig.autofit = False
    _borders(sig, "none", 0, "FFFFFF")
    half = (TW - 1.2) / 2.0
    for i, text in enumerate(("Project Guide", "Head of Department (ECE)")):
        c = sig.cell(0, i)
        c.width = Inches(half)
        sig.columns[i].width = Inches(half)
        _cell_text(c, text, size=12, bold=True,
                   align=WD_ALIGN_PARAGRAPH.LEFT if i == 0
                   else WD_ALIGN_PARAGRAPH.RIGHT)

    _box_para(box, "", size=6, after=0)
    rep.new_section()                # back to portrait for the pages after


def declaration(rep):
    # Roman numbering already began on the title page, so there is no section
    # break here -- only the page break that every starting page gets.
    rep.page_break()
    _line(rep, "CANDIDATES’ DECLARATION", 16, font=TNR, bold=True, after=20,
          outline=True)
    names = " and ".join(n for n, _ in F.STUDENTS)
    body = ('We hereby declare that the work which is being presented in this '
            'minor project entitled, "%s", submitted to %s in partial '
            'fulfilment of the requirements for the award of the degree of '
            'Bachelor of Technology in Electronics & Communication '
            'Engineering, is an authentic record of our own work carried out '
            'from %s under the supervision of %s, Department of Electronics & '
            'Communication Engineering, GTBIT.' % (F.TITLE, F.UNIVERSITY,
                                                   F.PERIOD, F.GUIDE))
    rep.para(body)
    rep.para("The matter embodied in this project report has not been "
             "submitted by us for the award of any other degree.")
    rep.blank(2)
    for name, enr in F.STUDENTS:
        p = rep.para(name, align=WD_ALIGN_PARAGRAPH.RIGHT, bold=True)
        p.paragraph_format.space_after = Pt(0)
        p = rep.para("Enrollment No. %s" % enr, align=WD_ALIGN_PARAGRAPH.RIGHT)
        p.paragraph_format.space_after = Pt(12)
    rep.blank(1)
    rep.para("This is to certify that the above statement made by the "
             "candidates is correct to the best of my knowledge.")
    rep.blank(4)
    tbl = rep.doc.add_table(rows=1, cols=2)
    tbl.autofit = False
    for i, text in enumerate(("Project Guide", "External Examiner")):
        c = tbl.cell(0, i)
        c.width = Inches(rep.text_width / 2.0)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.RIGHT
        r = p.add_run(text)
        r.font.name = TNR
        r.font.size = Pt(12)
        r.font.bold = True
    for i in range(2):
        tbl.columns[i].width = Inches(rep.text_width / 2.0)
    rep.page_break()


def acknowledgement(rep):
    _line(rep, "ACKNOWLEDGEMENT", 16, font=TNR, bold=True, after=20,
          outline=True)
    rep.para(
        "A project of this scope is never the work of its authors alone, and "
        "we are glad of the chance to record the help we received.")
    rep.para(
        "We are deeply grateful to our project guide, %s, Department of "
        "Electronics & Communication Engineering, for the time she gave us "
        "week after week. She let us choose a problem that was larger than "
        "the usual minor project and then kept us honest about finishing it "
        "properly, insisting that every claim we made be backed by a tool "
        "report we could show her. The habit of checking results instead of "
        "assuming them is the most useful thing we take away from this work."
        % F.GUIDE)
    rep.para(
        "We thank the Head of the Department of Electronics & Communication "
        "Engineering and the project coordinator for arranging the reviews "
        "that kept the project on schedule, and for access to the "
        "laboratory machines on which the longer simulation and physical "
        "design runs were carried out.")
    rep.para(
        "We are thankful to the Director of Guru Tegh Bahadur Institute of "
        "Technology for providing an environment in which students are "
        "encouraged to attempt work of this kind.")
    rep.para(
        "This project rests almost entirely on software that other people "
        "wrote and gave away. We would like to acknowledge the maintainers of "
        "Icarus Verilog, cocotb, Yosys, OpenROAD, Magic, Netgen and KLayout, "
        "the OpenLane team at Efabless, and SkyWater Technology together with "
        "Google for releasing the SKY130 process design kit as open source. "
        "Ten years ago a project that carried a design all the way to a "
        "manufacturable layout would have needed licences costing more than "
        "our entire college budget. That we could do it on a laptop is "
        "entirely because of their work.")
    rep.para(
        "Finally, we thank our families and our classmates, who listened "
        "patiently to a great deal of talk about carry chains.")
    rep.blank(3)
    for name, enr in F.STUDENTS:
        p = rep.para(name, align=WD_ALIGN_PARAGRAPH.RIGHT, bold=True)
        p.paragraph_format.space_after = Pt(0)
        p = rep.para("Enrollment No. %s" % enr, align=WD_ALIGN_PARAGRAPH.RIGHT)
        p.paragraph_format.space_after = Pt(10)
    rep.page_break()


def abstract(rep):
    _line(rep, "ABSTRACT", 16, font=TNR, bold=True, after=20, outline=True)
    rep.para(
        "This project presents the design, verification and complete physical "
        "implementation of an 8-bit arithmetic calculator described in "
        "Verilog HDL and carried from register-transfer level description to "
        "a manufacturable GDSII layout. The calculator performs addition, "
        "subtraction, multiplication and division on two 8-bit unsigned "
        "operands and returns a 16-bit result together with zero, carry, "
        "borrow, divide-by-zero and invalid-opcode status flags.")
    rep.para(
        "The distinguishing feature of the design is that none of the four "
        "arithmetic operations is written using a Verilog arithmetic "
        "operator. Every operation is built upwards from a single-bit full "
        "adder and a single-bit full subtractor described at gate level. "
        "Eight full adders form a ripple-carry adder; eight full subtractors "
        "form a ripple-borrow subtractor; an array of %d AND gates and seven "
        "ripple-carry adder rows form a combinational array multiplier; and a "
        "sequential restoring divider reuses the subtractor as both its trial "
        "subtraction and its magnitude comparator. The hardware is therefore "
        "visible in the source code rather than inferred by the synthesis "
        "tool, which is the point of the exercise."
        % (F.WIDTH * F.WIDTH))
    rep.para(
        "Verification was treated as a first-class activity rather than a "
        "formality. A self-checking Verilog testbench run under the Vivado "
        "Simulator reports %d of %d checks passing. A second, independent "
        "verification environment written in Python with the cocotb framework "
        "drives the design through Icarus Verilog and compares every result "
        "against a reference model that deliberately uses the built-in "
        "operators the design under test never uses. That environment sweeps "
        "every one of the %s possible operand pairs for all four operations, "
        "a total of %s checked operations, with no mismatches, and reaches "
        "%d of %d functional coverage bins. The same regression was re-run "
        "against the gate-level netlist produced by synthesis and passed "
        "unchanged, which demonstrates that synthesis preserved behaviour."
        % (F.XSIM_PASSED, F.XSIM_TOTAL, "{:,}".format(F.OPERAND_PAIRS),
           "{:,}".format(F.EXHAUSTIVE_OPS), F.COVERAGE_BINS_HIT,
           F.COVERAGE_BINS_TOTAL))
    rep.para(
        "Synthesis in Xilinx Vivado for an Artix-7 device uses %d lookup "
        "tables and %d flip-flops with no inferred latches, meets timing at "
        "100 MHz with a worst negative slack of +%.3f ns, and is estimated to "
        "run at approximately %.0f MHz. An independent synthesis run in the "
        "open-source tool Yosys reports %d cells and the same %d flip-flops, "
        "confirming that the result is a property of the design and not of "
        "one vendor's tool."
        % (F.UTIL[0][1], F.UTIL[1][1], F.WNS, F.FMAX_MHZ, F.YOSYS_CELLS,
           F.YOSYS_FF))
    rep.para(
        "Physical implementation was carried out with the OpenLane flow on "
        "the SkyWater SKY130 130 nm open process design kit. The flow "
        "completed all %d steps and produced a die of %.4f mm² containing "
        "%d standard cells at %.2f%% core utilisation. Sign-off is clean: "
        "Magic reports %d design rule violations, Netgen reports %d "
        "layout-versus-schematic errors, and the router reports %d violations. "
        "The result is a layout that could, in principle, be submitted for "
        "fabrication."
        % (F.OL_STEPS, F.DIE_AREA_MM2, F.OL_CELL_COUNT, F.OL_UTIL_PCT,
           F.DRC_VIOLATIONS, F.LVS_ERRORS, F.ROUTE_VIOLATIONS))
    rep.para(
        "Beyond the numbers, the project is an attempt to understand a "
        "complete digital design flow end to end rather than to stop at a "
        "simulation waveform. The discussion in Chapter 3 includes an "
        "instance where the measured result contradicted our expectation "
        "about where the critical path would lie, and works through why the "
        "tool was right and we were wrong.")
    rep.blank(1)
    p = rep.para("Keywords: Verilog HDL, RTL design, gate-level arithmetic, "
                 "ripple-carry adder, array multiplier, restoring division, "
                 "functional verification, cocotb, logic synthesis, static "
                 "timing analysis, physical design, OpenLane, SKY130, GDSII.",
                 italic=True)
    p.paragraph_format.space_before = Pt(10)
    rep.page_break()


def _toc_page(rep, heading, instruction, outline=False):
    _line(rep, heading, 16, font=TNR, bold=True, after=18, outline=outline)
    p = rep.doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    add_field(p, instruction,
              placeholder="Right-click and choose Update Field to build this list.")
    for r in p.runs:
        r.font.name = TNR
        r.font.size = Pt(12)
    rep.page_break()


def contents(rep):
    _toc_page(rep, "CONTENTS", ' TOC \\o "1-3" \\h \\z \\u ')


def _caption_list(rep, heading, items, kind, num_head, name_head):
    """Number, name and page in three columns, as the sample report has them.

    Word's TOC field can only produce a single run of text with dot leaders,
    so these lists are built as borderless tables instead. The page number in
    each row is a PAGEREF field pointing at a bookmark placed on the caption
    itself, which means the numbers are real and update with everything else
    rather than being typed in and going stale.
    """
    _line(rep, heading, 16, font=TNR, bold=True, after=16, outline=True)

    widths = [1.0, 4.0, 0.9]
    tbl = rep.doc.add_table(rows=1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _borders(tbl, "none", 0, "FFFFFF")

    for i, head in enumerate((num_head, name_head, "Page no.")):
        c = tbl.rows[0].cells[i]
        c.width = Inches(widths[i])
        _cell_text(c, head, size=12, bold=True, after=8,
                   align=WD_ALIGN_PARAGRAPH.LEFT if i == 1
                   else WD_ALIGN_PARAGRAPH.CENTER)
    _repeat_header(tbl.rows[0])

    for label, caption in items:
        cells = tbl.add_row().cells
        for i in range(3):
            cells[i].width = Inches(widths[i])
        _cell_text(cells[0], label, size=12,
                   align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
        # Captions carry the report's own markup -- `module.v` in a monospaced
        # face, **emphasis** in bold -- so they go through the same emitter
        # the body uses. Setting the text with a plain run would print the
        # backticks and asterisks literally.
        cp = cells[1].paragraphs[0]
        cp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        cp.paragraph_format.space_after = Pt(4)
        cp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        rep._emit_runs(cp, rep.resolve(caption))
        for r in cp.runs:
            if r.font.name is None:
                r.font.name = TNR
            if r.font.size is None:
                r.font.size = Pt(12)
        p = cells[2].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        add_field(p, " PAGEREF %s \\h " % bookmark_name(kind, label),
                  placeholder="-")
        for r in p.runs:
            r.font.name = TNR
            r.font.size = Pt(12)
    for i, w in enumerate(widths):
        tbl.columns[i].width = Inches(w)
    rep.page_break()


def list_of_figures(rep):
    _caption_list(rep, "LIST OF FIGURES", rep.fig_list, "fig",
                  "Figure No.", "Name Of Figure")


def list_of_tables(rep):
    _caption_list(rep, "LIST OF TABLES", rep.tbl_list, "tbl",
                  "Table no.", "Table name")


ABBREVIATIONS = [
    ("ASIC", "Application-Specific Integrated Circuit"),
    ("CTS", "Clock Tree Synthesis"),
    ("DEF", "Design Exchange Format"),
    ("DRC", "Design Rule Check"),
    ("DSP", "Digital Signal Processing block"),
    ("EDA", "Electronic Design Automation"),
    ("FF", "Flip-Flop"),
    ("FPGA", "Field-Programmable Gate Array"),
    ("FSM", "Finite State Machine"),
    ("GDSII", "Graphic Design System II, the layout interchange format"),
    ("HDL", "Hardware Description Language"),
    ("IOB", "Input/Output Block"),
    ("LEF", "Library Exchange Format"),
    ("LUT", "Look-Up Table"),
    ("LVS", "Layout Versus Schematic"),
    ("PDK", "Process Design Kit"),
    ("PDN", "Power Distribution Network"),
    ("RTL", "Register-Transfer Level"),
    ("SDC", "Synopsys Design Constraints"),
    ("SPEF", "Standard Parasitic Exchange Format"),
    ("STA", "Static Timing Analysis"),
    ("TNS", "Total Negative Slack"),
    ("VCD", "Value Change Dump"),
    ("WNS", "Worst Negative Slack"),
    ("WHS", "Worst Hold Slack"),
    ("XDC", "Xilinx Design Constraints"),
]

SYMBOLS = [
    ("a, b", "The two 8-bit operands presented to an arithmetic unit"),
    ("cin, cout", "Carry into and out of a full adder stage"),
    ("bin, bout", "Borrow into and out of a full subtractor stage"),
    ("pp[i][j]", "Partial product bit j of row i in the array multiplier"),
    ("acc", "16-bit accumulator holding remainder and quotient in the divider"),
    ("WIDTH", "Operand width parameter, fixed at 8 throughout this report"),
    ("T_clk", "Clock period, 10 ns for the FPGA target and 20 ns for the ASIC target"),
    ("f_max", "Highest clock frequency at which the design still meets setup timing"),
]


def _glossary(rep, heading, pairs, left_width=1.3):
    """Term, dash, meaning -- no grid, as the sample report prints them."""
    _line(rep, heading, 16, font=TNR, bold=True, after=16, outline=True)
    tbl = rep.doc.add_table(rows=0, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _borders(tbl, "none", 0, "FFFFFF")
    widths = [left_width, 0.35, rep.text_width - left_width - 0.35]
    for term, meaning in pairs:
        cells = tbl.add_row().cells
        for i in range(3):
            cells[i].width = Inches(widths[i])
        _cell_text(cells[0], term, size=12, after=7)
        _cell_text(cells[1], "-", size=12, after=7,
                   align=WD_ALIGN_PARAGRAPH.CENTER)
        _cell_text(cells[2], meaning, size=12, after=7)
    for i, w in enumerate(widths):
        tbl.columns[i].width = Inches(w)
    rep.page_break()


def abbreviations(rep):
    _glossary(rep, "LIST OF ABBREVIATIONS", ABBREVIATIONS)
    _glossary(rep, "LIST OF SYMBOLS", SYMBOLS)


def executive_summary(rep):
    _line(rep, "EXECUTIVE SUMMARY", 16, font=TNR, bold=True, after=18,
          outline=True)
    rep.para(
        "This report is organised into four chapters, which follow the order "
        "in which the work was actually carried out.")
    rep.para(
        "**Chapter 1, Introduction**, sets out why a calculator built from "
        "gate-level cells is a more useful exercise than one written with "
        "arithmetic operators, states the problem and the objectives, fixes "
        "the scope of the work, and introduces the register-transfer level to "
        "GDSII design flow together with the twelve software tools used at "
        "its various stages.")
    rep.para(
        "**Chapter 2, Project Work**, is the implementation chapter and is "
        "the longest. It is divided into three parts. The first specifies the "
        "calculator as a block with a defined interface and handshake, then "
        "builds the arithmetic hardware upwards from the single-bit full "
        "adder and full subtractor through the ripple-carry adder, the "
        "ripple-borrow subtractor, the array multiplier and the sequential "
        "restoring divider to the top-level control machine, with the "
        "relevant source code and the elaborated schematic shown for each "
        "block. The second part describes the two independent verification "
        "environments and the reasoning behind choosing a Python framework "
        "over the Universal Verification Methodology for a design of this "
        "size. The third part covers implementation: synthesis and "
        "constraint writing in Vivado, the cross-check in Yosys, and the "
        "complete OpenLane physical design flow on the SKY130 process.")
    rep.para(
        "**Chapter 3, Results and Discussion**, presents the measured "
        "outcomes with the tool output that produced each one: simulation "
        "transcripts, the exhaustive %s-operation sweep, functional "
        "coverage, resource utilisation, static timing analysis, power "
        "estimation, and the physical sign-off results. It also discusses "
        "the one place where a measurement contradicted our expectation, "
        "and explains the constraint-related reason for it."
        % "{:,}".format(F.EXHAUSTIVE_OPS))
    rep.para(
        "**Chapter 4, Conclusions and Future Scope**, states what was "
        "achieved against the objectives set in Chapter 1, records what we "
        "learned, and identifies the specific directions in which the design "
        "could be extended: faster multiplier structures, a pipelined "
        "datapath, higher-radix division, signed arithmetic, design for "
        "testability, and the steps that would be required to take the "
        "layout to an actual multi-project wafer shuttle.")
    rep.para(
        "The appendices carry the complete Verilog source, the Python "
        "verification code, the constraint and configuration files, and the "
        "exact commands used to reproduce every result in the report.")
    rep.page_break()


def build(rep):
    # The sample report the department circulates puts every list before the
    # Contents, so that the Contents is the last thing the reader passes on
    # the way into Chapter 1 -- and lists each of them, with its roman page
    # number, as an entry.
    cover_and_title(rep)
    certificate(rep)
    acknowledgement(rep)
    declaration(rep)
    abstract(rep)
    abbreviations(rep)
    list_of_figures(rep)
    list_of_tables(rep)
    executive_summary(rep)
    contents(rep)
