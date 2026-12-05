# -*- coding: utf-8 -*-
"""
Renderer that turns a list of content blocks into the college-format .docx.

Format rules enforced here come straight from the department's instruction
sheet: Times New Roman, 16 pt bold chapter headings, 14 pt bold section
headings, 12 pt body, 1.5 line spacing, roman page numbers through the front
matter and arabic from Chapter 1, page numbers 1.5 cm from the bottom centre,
captions centred below figures and tables, and a separator sheet in front of
every chapter.
"""

import os
import re

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

BODY_FONT = "Times New Roman"
CODE_FONT = "Consolas"

# Child order enforced by the CT_SectPr schema. We insert into this order so
# Word never has to repair the file.
_SECTPR_ORDER = [
    "footnotePr", "endnotePr", "type", "pgSz", "pgMar", "paperSrc", "pgBorders",
    "lnNumType", "pgNumType", "cols", "formProt", "vAlign", "noEndnote",
    "titlePg", "textDirection", "bidi", "rtlGutter", "docGrid",
    "printerSettings", "sectPrChange",
]


def _sect_insert(sectPr, tag):
    """Return the child <w:tag>, creating it in schema order if missing."""
    existing = sectPr.find(qn("w:" + tag))
    if existing is not None:
        return existing
    el = OxmlElement("w:" + tag)
    idx = _SECTPR_ORDER.index(tag)
    for child in sectPr:
        name = child.tag.split("}")[-1]
        if name in _SECTPR_ORDER and _SECTPR_ORDER.index(name) > idx:
            child.addprevious(el)
            return el
    sectPr.append(el)
    return el


def set_page_numbering(section, fmt, start=None):
    """fmt is 'decimal' or 'lowerRoman'."""
    pg = _sect_insert(section._sectPr, "pgNumType")
    pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))


def set_different_first_page(section):
    _sect_insert(section._sectPr, "titlePg")


_BOOKMARK_ID = [4000]


def add_bookmark(paragraph, name):
    """Wrap a paragraph in a bookmark so a PAGEREF field can point at it.

    The lists of figures and tables are laid out as three-column tables
    rather than as Word TOC fields, because the department's sample report
    puts the number, the name and the page in separate columns instead of
    running them together with dot leaders. A table has no automatic page
    numbers, so each caption is bookmarked and each row asks for the page by
    PAGEREF. Word fills those in on the same field update that builds the
    Contents.
    """
    bid = str(_BOOKMARK_ID[0])
    _BOOKMARK_ID[0] += 1
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), bid)
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), bid)
    p = paragraph._p
    pPr = p.find(qn("w:pPr"))
    # w:pPr has to stay the first child, so the bookmark goes after it.
    if pPr is not None:
        pPr.addnext(start)
    else:
        p.insert(0, start)
    p.append(end)
    return name


def bookmark_name(kind, label):
    return "%s%s" % (kind, label.replace(".", "_"))


def add_field(paragraph, instruction, placeholder="1"):
    """Insert a Word field such as PAGE or TOC."""
    r1 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "begin")
    r1._r.append(fc)

    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instruction
    r2._r.append(it)

    r3 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "separate")
    r3._r.append(fc)

    r4 = paragraph.add_run(placeholder)

    r5 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "end")
    r5._r.append(fc)
    return paragraph


def shade(cell_or_par, hex_fill):
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:color"), "auto")
    el.set(qn("w:fill"), hex_fill)
    if hasattr(cell_or_par, "_tc"):
        cell_or_par._tc.get_or_add_tcPr().append(el)
    else:
        cell_or_par.paragraph_format.element.get_or_add_pPr().append(el)


def keep_with_next(par):
    par.paragraph_format.keep_with_next = True


class ReportBuilder:
    def __init__(self, fig_dir, text_width_in=5.9, fig_width_in=4.85):
        self.doc = Document()
        self.fig_dir = fig_dir
        self.text_width = text_width_in
        # Screenshots are 16:9-ish, so at full text width a figure plus its
        # caption is too tall to share a page with much text and Word pushes
        # it over, leaving half-empty pages. A slightly narrower figure packs
        # far better and is still perfectly legible in print.
        self.fig_width = fig_width_in
        self.chapter = 0
        self.fig_n = 0
        self.tbl_n = 0
        self.labels = {}        # key -> "2.3"
        self._setup_styles()
        self._setup_first_section()

    # ------------------------------------------------------------ styles ---
    def _setup_styles(self):
        d = self.doc
        normal = d.styles["Normal"]
        normal.font.name = BODY_FONT
        normal.font.size = Pt(12)
        rpr = normal.element.get_or_add_rPr()
        rfonts = rpr.get_or_add_rFonts()
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if rfonts.get(qn(a)) is not None:
                del rfonts.attrib[qn(a)]
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(a), BODY_FONT)
        pf = normal.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        pf.space_after = Pt(6)
        pf.space_before = Pt(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        def style_heading(name, size, before, after):
            st = d.styles[name]
            st.font.name = BODY_FONT
            st.font.size = Pt(size)
            st.font.bold = True
            st.font.color.rgb = RGBColor(0, 0, 0)
            r = st.element.get_or_add_rPr().get_or_add_rFonts()
            # The built-in heading styles point at the document theme's major
            # font (a sans serif). A plain w:ascii does not win against a
            # theme attribute, so the theme references have to be removed or
            # the headings come out in Calibri instead of Times New Roman.
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme",
                      "w:eastAsiaTheme"):
                if r.get(qn(a)) is not None:
                    del r.attrib[qn(a)]
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                r.set(qn(a), BODY_FONT)
            p = st.paragraph_format
            p.space_before = Pt(before)
            p.space_after = Pt(after)
            p.keep_with_next = True
            p.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            return st

        style_heading("Heading 1", 16, 0, 14)
        style_heading("Heading 2", 14, 14, 8)
        style_heading("Heading 3", 12, 12, 6)

        def new_style(name, size=12, bold=False, italic=False, font=BODY_FONT,
                      align=WD_ALIGN_PARAGRAPH.LEFT, spacing=WD_LINE_SPACING.ONE_POINT_FIVE,
                      before=0, after=6):
            st = d.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = d.styles["Normal"]
            st.font.name = font
            st.font.size = Pt(size)
            st.font.bold = bold
            st.font.italic = italic
            r = st.element.get_or_add_rPr().get_or_add_rFonts()
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme",
                      "w:eastAsiaTheme"):
                if r.get(qn(a)) is not None:
                    del r.attrib[qn(a)]
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                r.set(qn(a), font)
            p = st.paragraph_format
            p.alignment = align
            p.line_spacing_rule = spacing
            p.space_before = Pt(before)
            p.space_after = Pt(after)
            return st

        new_style("FigCaption", 12, align=WD_ALIGN_PARAGRAPH.CENTER,
                  spacing=WD_LINE_SPACING.SINGLE, before=3, after=10)
        new_style("TblCaption", 12, align=WD_ALIGN_PARAGRAPH.CENTER,
                  spacing=WD_LINE_SPACING.SINGLE, before=10, after=4)
        # Code listings are captioned too, but they are not tables and must
        # not be swept into the List of Tables, so they get their own style.
        new_style("CodeCaption", 11, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                  spacing=WD_LINE_SPACING.SINGLE, before=10, after=4)
        new_style("FigImage", 12, align=WD_ALIGN_PARAGRAPH.CENTER,
                  spacing=WD_LINE_SPACING.SINGLE, before=6, after=0)
        st = new_style("CodeBlock", 9, font=CODE_FONT,
                       align=WD_ALIGN_PARAGRAPH.LEFT,
                       spacing=WD_LINE_SPACING.SINGLE, before=0, after=0)
        st.paragraph_format.left_indent = Inches(0.12)
        new_style("CoverLine", 14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                  spacing=WD_LINE_SPACING.SINGLE, before=0, after=0)
        new_style("FrontHead", 16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                  spacing=WD_LINE_SPACING.SINGLE, before=0, after=18)
        new_style("TocEntry", 12, align=WD_ALIGN_PARAGRAPH.LEFT,
                  spacing=WD_LINE_SPACING.SINGLE, before=0, after=4)
        st = new_style("NoteBox", 12, italic=False,
                       align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=8, after=8)
        st.paragraph_format.left_indent = Inches(0.35)
        st.paragraph_format.right_indent = Inches(0.2)
        new_style("TableText", 11, align=WD_ALIGN_PARAGRAPH.LEFT,
                  spacing=WD_LINE_SPACING.SINGLE, before=2, after=2)
        new_style("TableHead", 11, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                  spacing=WD_LINE_SPACING.SINGLE, before=2, after=2)
        new_style("SepChapter", 16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                  spacing=WD_LINE_SPACING.SINGLE, before=0, after=0)

    # ----------------------------------------------------------- sections ---
    def _page_setup(self, section, landscape=False):
        if landscape:
            section.orientation = WD_ORIENT.LANDSCAPE
            section.page_width = Cm(29.7)
            section.page_height = Cm(21.0)
            section.left_margin = Cm(2.0)
            section.right_margin = Cm(2.0)
            section.top_margin = Cm(2.0)
            section.bottom_margin = Cm(2.0)
        else:
            section.orientation = WD_ORIENT.PORTRAIT
            section.page_width = Cm(21.0)
            section.page_height = Cm(29.7)
            section.left_margin = Cm(3.5)     # extra for the hard binding
            section.right_margin = Cm(2.5)
            section.top_margin = Cm(2.5)
            section.bottom_margin = Cm(2.5)
        section.footer_distance = Cm(1.5)     # page number 1.5 cm from bottom

    def _setup_first_section(self):
        s = self.doc.sections[0]
        self._page_setup(s)
        # Cover and title pages carry no page number at all.
        s.footer.is_linked_to_previous = False
        for p in list(s.footer.paragraphs):
            p.text = ""

    def new_section(self, landscape=False, numbering=None, start=None,
                    footer_numbers=True, footer_size=8):
        s = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self._page_setup(s, landscape=landscape)
        s.footer.is_linked_to_previous = False
        s.header.is_linked_to_previous = False
        if numbering:
            set_page_numbering(s, numbering, start)
        else:
            # add_section clones the previous section's properties, and that
            # copy carries w:pgNumType with start="1". Left alone, every new
            # section would silently restart the page numbering -- which is
            # exactly what the landscape certificate did, resetting the front
            # matter to i twice over. Dropping the start attribute while
            # keeping the format makes the section continue the sequence.
            pgNumType = s._sectPr.find(qn("w:pgNumType"))
            if pgNumType is not None and pgNumType.get(qn("w:start")) is not None:
                del pgNumType.attrib[qn("w:start")]
        f = s.footer
        p = f.paragraphs[0] if f.paragraphs else f.add_paragraph()
        p.text = ""
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        if footer_numbers:
            add_field(p, " PAGE ")
            for r in p.runs:
                r.font.name = BODY_FONT
                r.font.size = Pt(footer_size)
        return s

    # ------------------------------------------------------------ helpers ---
    def para(self, text="", style=None, align=None, size=None, bold=None,
             italic=None, space_after=None, space_before=None):
        p = self.doc.add_paragraph(style=style)
        self._consume_break(p)
        if text:
            self._emit_runs(p, text)
        if align is not None:
            p.alignment = align
        if space_after is not None:
            p.paragraph_format.space_after = Pt(space_after)
        if space_before is not None:
            p.paragraph_format.space_before = Pt(space_before)
        for r in p.runs:
            if size is not None:
                r.font.size = Pt(size)
            if bold is not None:
                r.font.bold = bold
            if italic is not None:
                r.font.italic = italic
        return p

    _MARKUP = re.compile(r"(\*\*.+?\*\*|`.+?`|__.+?__)", re.S)

    def _emit_runs(self, p, text):
        """**bold**, `code` and __italic__ inside body text."""
        for piece in self._MARKUP.split(text):
            if not piece:
                continue
            if piece.startswith("**") and piece.endswith("**"):
                p.add_run(piece[2:-2]).bold = True
            elif piece.startswith("__") and piece.endswith("__"):
                p.add_run(piece[2:-2]).italic = True
            elif piece.startswith("`") and piece.endswith("`"):
                r = p.add_run(piece[1:-1])
                r.font.name = CODE_FONT
                r.font.size = Pt(10.5)
                rf = r._element.get_or_add_rPr().get_or_add_rFonts()
                for a in ("w:ascii", "w:hAnsi", "w:cs"):
                    rf.set(qn(a), CODE_FONT)
            else:
                p.add_run(piece)

    def blank(self, n=1, size=12):
        for _ in range(n):
            p = self.doc.add_paragraph()
            self._consume_break(p)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.add_run("").font.size = Pt(size)

    def page_break(self):
        """Break before the *next* paragraph instead of inserting one.

        `add_page_break()` creates an empty paragraph to carry the break. When
        the preceding content happens to end exactly at a page boundary that
        paragraph lands alone on a page of its own, producing a blank page
        that still carries a page number. Flagging the next real paragraph
        avoids creating anything.
        """
        self._pending_break = True

    def _consume_break(self, par):
        if getattr(self, "_pending_break", False):
            par.paragraph_format.page_break_before = True
            self._pending_break = False
        return par

    # ------------------------------------------------- numbering pre-pass ---
    def assign_labels(self, chapters):
        """Walk every block once so [[fig:key]] / [[tbl:key]] can be resolved.

        The caption text is recorded too. The lists of figures and tables are
        built in the front matter, which is rendered before the body, so they
        need to know every caption before a single one has been emitted.
        """
        ch = 0
        f = t = 0
        self.fig_list = []
        self.tbl_list = []
        for blocks in chapters:
            for b in blocks:
                kind = b[0]
                if kind == "chapter":
                    ch = b[1]
                    f = t = 0
                elif kind in ("fig", "placeholder"):
                    f += 1
                    label = "%d.%d" % (ch, f)
                    self.labels["fig:" + b[1]] = label
                    caption = b[3] if kind == "fig" else b[2]
                    self.fig_list.append((label, caption))
                elif kind == "tbl":
                    t += 1
                    label = "%d.%d" % (ch, t)
                    self.labels["tbl:" + b[1]] = label
                    self.tbl_list.append((label, b[2]))

    _REF = re.compile(r"\[\[(fig|tbl):([A-Za-z0-9_.\-]+)\]\]")

    def resolve(self, text):
        def sub(m):
            key = m.group(1) + ":" + m.group(2)
            return self.labels.get(key, "?.?")
        return self._REF.sub(sub, text)
