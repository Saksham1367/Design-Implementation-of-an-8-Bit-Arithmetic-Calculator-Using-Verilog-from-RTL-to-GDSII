# -*- coding: utf-8 -*-
"""
Viva presentation: 12 slides, paced for 10 minutes.

Every number comes from report_src/facts.py and every image from
report_src/figs, so the deck cannot disagree with the report.
Each slide carries speaker notes with a time budget.

Run:  python ppt_src/build_ppt.py
"""

import os
import re
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "report_src"))

import facts as F                                            # noqa: E402

FIGS = os.path.join(ROOT, "report_src", "figs")
OUT_DIR = r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/09_Presentation"
OUT = os.path.join(OUT_DIR, "Minor_Project_Viva.pptx")

# --------------------------------------------------------------- design ----
W, H = 13.333, 7.5                       # 16:9
NAVY = RGBColor(0x1F, 0x38, 0x64)
RED = RGBColor(0xC0, 0x00, 0x00)
INK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x5A, 0x5A, 0x5A)
LIGHT = RGBColor(0xEE, 0xF1, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x1E, 0x7A, 0x3C)
FONT = "Calibri"

MARGIN = 0.62
BODY_TOP = 1.55


def _tb(slide, l, t, w, h, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    return tf


def _p(tf, text, size=18, bold=False, color=INK, space_after=8, first=False,
       align=PP_ALIGN.LEFT, italic=False, font=FONT):
    para = tf.paragraphs[0] if first else tf.add_paragraph()
    para.alignment = align
    para.space_after = Pt(space_after)
    run = para.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font
    return para


# ** ** before * * so bold wins; backticks for signal and command names.
_MARK = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def _rich(para, text, size, color=INK):
    """Emit a paragraph with inline **bold** and `monospace` honoured.

    Writing the whole bullet in bold when only a phrase was marked, or
    printing the asterisks literally, both look amateurish on a projector.
    """
    for part in _MARK.split(text):
        if not part:
            continue
        run = para.add_run()
        if part.startswith("**") and part.endswith("**"):
            run.text = part[2:-2]
            run.font.bold = True
            run.font.name = FONT
            run.font.size = Pt(size)
        elif part.startswith("*") and part.endswith("*"):
            run.text = part[1:-1]
            run.font.italic = True
            run.font.name = FONT
            run.font.size = Pt(size)
        elif part.startswith("`") and part.endswith("`"):
            run.text = part[1:-1]
            run.font.name = "Consolas"
            run.font.size = Pt(size - 1.5)
        else:
            run.text = part
            run.font.name = FONT
            run.font.size = Pt(size)
        run.font.color.rgb = color
    return para


def _rect(slide, l, t, w, h, fill=None, line=None):
    from pptx.enum.shapes import MSO_SHAPE
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t),
                                Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
    sh.shadow.inherit = False
    return sh


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


class Deck(object):

    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.blank = self.prs.slide_layouts[6]
        # Badges count deck position, so the title page is 01 and a spoken
        # reference to "slide 08" lands on the slide the audience sees.
        self.n = 1

    # ------------------------------------------------------------- slides --
    def title_slide(self):
        s = self.prs.slides.add_slide(self.blank)
        _rect(s, 0, 0, W, H, fill=NAVY)
        _rect(s, 0, 3.02, W, 0.055, fill=RED)

        tf = _tb(s, 1.0, 1.25, W - 2.0, 1.7)
        _p(tf, "Design and Implementation of an 8-Bit", 33, True, WHITE,
           4, True, PP_ALIGN.CENTER)
        _p(tf, "Arithmetic Calculator Using Verilog", 33, True, WHITE, 4,
           align=PP_ALIGN.CENTER)
        _p(tf, "from RTL to GDSII", 33, True, WHITE, 0, align=PP_ALIGN.CENTER)

        tf = _tb(s, 1.0, 3.35, W - 2.0, 0.5)
        _p(tf, "Minor Project  \u2014  Final Viva", 16, False,
           RGBColor(0xBF, 0xCD, 0xE4), 0, True, PP_ALIGN.CENTER)

        tf = _tb(s, 1.0, 4.25, W - 2.0, 1.5)
        _p(tf, "Saksham Dhingra  (%s)        Reet Anand  (%s)"
           % (F.STUDENTS[0][1], F.STUDENTS[1][1]),
           17, True, WHITE, 10, True, PP_ALIGN.CENTER)
        _p(tf, "Under the supervision of %s" % F.GUIDE, 15, False,
           RGBColor(0xBF, 0xCD, 0xE4), 0, align=PP_ALIGN.CENTER)

        tf = _tb(s, 1.0, 6.1, W - 2.0, 1.0)
        _p(tf, "Department of Electronics & Communication Engineering", 13,
           False, RGBColor(0xA8, 0xBA, 0xD6), 2, True, PP_ALIGN.CENTER)
        _p(tf, "Guru Tegh Bahadur Institute of Technology  \u00b7  GGSIPU, "
               "New Delhi", 13, False, RGBColor(0xA8, 0xBA, 0xD6), 0,
           align=PP_ALIGN.CENTER)
        return s

    def slide(self, title, kicker=None):
        self.n += 1
        s = self.prs.slides.add_slide(self.blank)
        _rect(s, 0, 0, W, 1.12, fill=NAVY)
        _rect(s, 0, 1.12, W, 0.045, fill=RED)

        tf = _tb(s, MARGIN, 0.22, W - 2 * MARGIN - 0.8, 0.72,
                 anchor=MSO_ANCHOR.MIDDLE)
        _p(tf, title, 25, True, WHITE, 0, True)
        if kicker:
            tf2 = _tb(s, MARGIN, 0.80, W - 2 * MARGIN - 0.8, 0.3)
            _p(tf2, kicker, 13, False, RGBColor(0xBF, 0xCD, 0xE4), 0, True)

        tf3 = _tb(s, W - MARGIN - 0.75, 0.33, 0.75, 0.5)
        _p(tf3, "%02d" % self.n, 15, True, RGBColor(0x8C, 0xA3, 0xC6), 0,
           True, PP_ALIGN.RIGHT)
        return s

    def closing_slide(self):
        s = self.prs.slides.add_slide(self.blank)
        _rect(s, 0, 0, W, H, fill=NAVY)
        _rect(s, 0, 3.55, W, 0.055, fill=RED)
        tf = _tb(s, 1.0, 2.5, W - 2.0, 1.0)
        _p(tf, "Thank You", 46, True, WHITE, 0, True, PP_ALIGN.CENTER)
        tf = _tb(s, 1.0, 3.95, W - 2.0, 0.6)
        _p(tf, "Questions", 20, False, RGBColor(0xBF, 0xCD, 0xE4), 0, True,
           PP_ALIGN.CENTER)
        tf = _tb(s, 1.0, 5.6, W - 2.0, 1.0)
        _p(tf, "Complete flow, exhaustive verification and a clean GDSII "
               "layout \u2014 all on open tools.", 14, False,
           RGBColor(0xA8, 0xBA, 0xD6), 0, True, PP_ALIGN.CENTER)
        return s

    # ---------------------------------------------------------- components --
    def bullets(self, s, items, l=MARGIN, t=BODY_TOP, w=None, size=17,
                gap=13):
        w = w or (W - 2 * MARGIN)
        tf = _tb(s, l, t, w, H - t - 0.5)
        for i, it in enumerate(items):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.space_after = Pt(gap)
            bullet = para.add_run()
            bullet.text = "\u2022   "
            bullet.font.size = Pt(size)
            bullet.font.bold = True
            bullet.font.name = FONT
            bullet.font.color.rgb = NAVY
            _rich(para, it, size)
        return tf

    def kv_panel(self, s, rows, l, t, w, title=None, size=15):
        """A shaded panel of label/value pairs - the headline numbers."""
        rh = 0.42
        head = 0.46 if title else 0.0
        h = head + rh * len(rows) + 0.22
        _rect(s, l, t, w, h, fill=LIGHT)
        if title:
            tf = _tb(s, l + 0.22, t + 0.1, w - 0.44, 0.34)
            _p(tf, title.upper(), 12, True, NAVY, 0, True)
        for i, (k, v, *rest) in enumerate(rows):
            col = rest[0] if rest else INK
            y = t + head + 0.1 + i * rh
            # The value box has to be generous: "0.025912 mm2" and
            # "144.4 x 144.2 um" both wrapped onto a second line when it was
            # sized at 38% of the panel.
            tf = _tb(s, l + 0.22, y, w * 0.56, rh)
            _p(tf, k, size, False, GREY, 0, True)
            tf = _tb(s, l + w * 0.48, y, w * 0.52 - 0.22, rh)
            _p(tf, v, size, True, col, 0, True, PP_ALIGN.RIGHT)
        return h

    def picture(self, s, name, l, t, max_w, max_h, caption=None):
        from PIL import Image
        path = os.path.join(FIGS, name)
        iw, ih = Image.open(path).size
        scale = min(max_w / (iw / 96.0), max_h / (ih / 96.0))
        w, h = (iw / 96.0) * scale, (ih / 96.0) * scale
        left = l + (max_w - w) / 2.0
        pic = s.shapes.add_picture(path, Inches(left), Inches(t),
                                   Inches(w), Inches(h))
        pic.line.color.rgb = RGBColor(0xC8, 0xD0, 0xDC)
        pic.line.width = Pt(0.75)
        if caption:
            tf = _tb(s, l, t + h + 0.08, max_w, 0.34)
            _p(tf, caption, 11, False, GREY, 0, True, PP_ALIGN.CENTER)
        return h

    def table(self, s, headers, rows, l, t, w, col_w=None, size=13):
        nr, nc = len(rows) + 1, len(headers)
        h = 0.36 + 0.34 * len(rows)
        shape = s.shapes.add_table(nr, nc, Inches(l), Inches(t), Inches(w),
                                   Inches(h))
        tbl = shape.table
        tbl.first_row = True
        if col_w:
            tot = float(sum(col_w))
            for i, cw in enumerate(col_w):
                tbl.columns[i].width = Emu(int(Inches(w) * (cw / tot)))
        for i, head in enumerate(headers):
            c = tbl.cell(0, i)
            c.text = ""
            c.fill.solid()
            c.fill.fore_color.rgb = NAVY
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if i else PP_ALIGN.LEFT
            r = p.add_run(); r.text = str(head)
            r.font.size = Pt(size); r.font.bold = True
            r.font.color.rgb = WHITE; r.font.name = FONT
        for ri, row in enumerate(rows, 1):
            for ci, val in enumerate(row):
                c = tbl.cell(ri, ci)
                c.text = ""
                c.fill.solid()
                c.fill.fore_color.rgb = WHITE if ri % 2 else LIGHT
                p = c.text_frame.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER if ci else PP_ALIGN.LEFT
                txt, bold, col = str(val), False, INK
                if txt.startswith("**") and txt.endswith("**"):
                    txt, bold, col = txt[2:-2], True, GREEN
                r = p.add_run(); r.text = txt
                r.font.size = Pt(size); r.font.bold = bold
                r.font.color.rgb = col; r.font.name = FONT
        return h

    def code(self, s, lines, l, t, w, size=14):
        h = 0.3 + 0.28 * len(lines)
        _rect(s, l, t, w, h, fill=RGBColor(0x1E, 0x24, 0x30))
        tf = _tb(s, l + 0.22, t + 0.15, w - 0.44, h - 0.3)
        for i, ln in enumerate(lines):
            _p(tf, ln, size, False, RGBColor(0x9C, 0xDC, 0xFE), 2, i == 0,
               font="Consolas")
        return h

    def save(self):
        # python-pptx's default template carries its own author's name in
        # last_modified_by and "generated using python-pptx" in comments.
        # Both show up in File > Properties on a submitted deck, so they are
        # replaced with the real ones.
        cp = self.prs.core_properties
        cp.title = ("Design and Implementation of an 8-Bit Arithmetic "
                    "Calculator Using Verilog from RTL to GDSII")
        cp.subject = "Minor Project — Final Viva"
        cp.author = "Saksham Dhingra; Reet Anand; Varsha Gupta"
        cp.last_modified_by = "Saksham Dhingra"
        cp.keywords = ("Verilog, RTL-to-GDSII, OpenLane, SKY130, FPGA, "
                       "functional verification")
        cp.comments = ""
        cp.category = ""

        if not os.path.isdir(OUT_DIR):
            os.makedirs(OUT_DIR)
        self.prs.save(OUT)
        return OUT
