# -*- coding: utf-8 -*-
"""Block renderer: turns the content lists into pages."""

import os

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from blocks import (BODY_FONT, CODE_FONT, ReportBuilder, add_bookmark,
                    bookmark_name, keep_with_next, shade)


def _set_table_borders(tbl, hex_color):
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), hex_color)
        borders.append(el)
    tblPr.append(borders)


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


class Report(ReportBuilder):


    def heading(self, text, level):
        h = self.doc.add_heading(text, level=level)
        self._consume_break(h)
        return h

    def toc_anchor(self, text, level=1):
        """A heading that exists only so the Contents can list the chapter.

        The chapter number and title belong on the separator sheet, and
        printing them again at the top of the first page of text just repeats
        the sheet the reader has only turned past. Word, however, builds the
        Contents from heading paragraphs, so something still has to carry the
        outline level and the bookmark. This paragraph does that and nothing
        else: one point tall, white, no spacing above or below. It prints as
        nothing, and the Contents entry reads exactly as it did before.
        """
        h = self.doc.add_heading(text, level=level)
        self._consume_break(h)
        pf = h.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = Pt(1)
        for r in h.runs:
            r.font.size = Pt(1)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        return h

    # --------------------------------------------------------- components ---
    def separator_sheet(self, number, title):
        self.blank(7)
        p = self.para("CHAPTER %d" % number, style="SepChapter")
        p.paragraph_format.space_after = Pt(24)
        self.para(title.upper(), style="SepChapter")
        self.page_break()

    def separator_sheet_named(self, line1, line2):
        self.blank(7)
        p = self.para(line1, style="SepChapter")
        p.paragraph_format.space_after = Pt(24)
        self.para(line2.upper(), style="SepChapter")
        self.page_break()

    def references(self, entries):
        for i, text in enumerate(entries, 1):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf = p.paragraph_format
            pf.left_indent = Inches(0.45)
            pf.first_line_indent = Inches(-0.45)
            pf.space_after = Pt(8)
            pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
            self._emit_runs(p, "[%d]\t%s" % (i, text))
            for r in p.runs:
                r.font.name = BODY_FONT
                if r.font.size is None:
                    r.font.size = Pt(12)

    def figure(self, filename, caption, label, width_in=None):
        path = os.path.join(self.fig_dir, filename)
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        p = self.doc.add_paragraph(style="FigImage")
        keep_with_next(p)
        p.add_run().add_picture(path, width=Inches(width_in or self.fig_width))
        cap = self.doc.add_paragraph(style="FigCaption")
        self._emit_runs(cap, "Figure %s: %s" % (label, caption))
        for r in cap.runs:
            r.font.size = Pt(11)
        # The List of Figures asks for this page by PAGEREF.
        add_bookmark(cap, bookmark_name("fig", label))

    def placeholder_figure(self, caption, label, hint):
        tbl = self.doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        cell = tbl.cell(0, 0)
        cell.width = Inches(self.text_width)
        tbl.columns[0].width = Inches(self.text_width)
        cp = cell.paragraphs[0]
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.space_before = Pt(40)
        cp.paragraph_format.space_after = Pt(40)
        r = cp.add_run(hint)
        r.font.size = Pt(11)
        r.font.italic = True
        r.font.name = BODY_FONT
        r.font.color.rgb = RGBColor(0x70, 0x70, 0x70)
        _set_table_borders(tbl, "BBBBBB")
        cap = self.doc.add_paragraph(style="FigCaption")
        self._emit_runs(cap, "Figure %s: %s" % (label, caption))
        for rr in cap.runs:
            rr.font.size = Pt(11)
        add_bookmark(cap, bookmark_name("fig", label))

    def table(self, caption, headers, rows, label, widths=None):
        # The department's instruction sheet puts captions at the bottom of
        # tables as well as figures, so the caption is emitted after the grid.
        ncols = len(headers)
        tbl = self.doc.add_table(rows=1, cols=ncols)
        tbl.style = "Table Grid"
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False

        if widths is None:
            widths = [self.text_width / float(ncols)] * ncols
        else:
            scale = self.text_width / float(sum(widths))
            widths = [w * scale for w in widths]

        hdr = tbl.rows[0].cells
        for i, h in enumerate(headers):
            hdr[i].width = Inches(widths[i])
            p = hdr[i].paragraphs[0]
            p.style = self.doc.styles["TableHead"]
            self._emit_runs(p, str(h))
            shade(hdr[i], "E8E8E8")
        _repeat_header(tbl.rows[0])

        for row in rows:
            cells = tbl.add_row().cells
            for i, val in enumerate(row):
                cells[i].width = Inches(widths[i])
                p = cells[i].paragraphs[0]
                p.style = self.doc.styles["TableText"]
                self._emit_runs(p, str(val))
        for i, w in enumerate(widths):
            tbl.columns[i].width = Inches(w)

        # caption=None renders the grid alone, which also keeps it out of the
        # List of Tables (used for the front-matter glossaries).
        if caption is not None:
            cap = self.doc.add_paragraph(style="TblCaption")
            cap.paragraph_format.space_before = Pt(5)
            cap.paragraph_format.space_after = Pt(12)
            self._emit_runs(cap, "Table %s: %s" % (label, caption))
            for r in cap.runs:
                r.font.size = Pt(11)
            add_bookmark(cap, bookmark_name("tbl", label))
        else:
            self.blank(1, size=6)

    def code_block(self, caption, text, size=9.0, keep=True):
        if caption:
            cap = self.doc.add_paragraph(style="CodeCaption")
            self._emit_runs(cap, caption)
            for r in cap.runs:
                r.font.size = Pt(11)
                r.font.italic = True
            keep_with_next(cap)
        lines = text.rstrip("\n").split("\n")
        # Holding a long listing together forces it onto the next page whole
        # and leaves several inches of white space behind it. Short excerpts
        # are worth keeping intact; long ones are allowed to flow.
        if keep and len(lines) > 20:
            keep = False
        for i, line in enumerate(lines):
            p = self.doc.add_paragraph(style="CodeBlock")
            r = p.add_run(line if line.strip() else " ")
            r.font.name = CODE_FONT
            r.font.size = Pt(size)
            rf = r._element.get_or_add_rPr().get_or_add_rFonts()
            for a in ("w:ascii", "w:hAnsi", "w:cs"):
                rf.set(qn(a), CODE_FONT)
            shade(p, "F4F4F4")
            # Long appendix listings must be allowed to break across pages;
            # only short inline excerpts are held together.
            if keep and i < len(lines) - 1:
                keep_with_next(p)
        self.blank(1, size=6)

    def bullets(self, items, numbered=False):
        style = "List Number" if numbered else "List Bullet"
        for it in items:
            p = self.doc.add_paragraph(style=style)
            self._emit_runs(p, it)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
            p.paragraph_format.space_after = Pt(4)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            for r in p.runs:
                r.font.name = BODY_FONT
                if r.font.size is None:
                    r.font.size = Pt(12)

    # -------------------------------------------------------------- main ---
    def render(self, blocks):
        for b in blocks:
            kind = b[0]
            if kind == "chapter":
                _, num, title = b
                # Without an explicit break the separator text simply lands at
                # the bottom of the previous chapter's last page instead of
                # getting a sheet of its own.
                if self.chapter != 0:
                    self.page_break()
                self.chapter = num
                self.fig_n = 0
                self.tbl_n = 0
                # The anchor goes before the separator sheet, not after it, so
                # that the Contents sends the reader to the sheet that
                # announces the chapter rather than to the page after it.
                self.toc_anchor("CHAPTER %d   %s" % (num, title.upper()), 1)
                self.separator_sheet(num, title)
            elif kind == "appendix":
                _, letter, title = b
                self.toc_anchor("APPENDIX %s   %s" % (letter, title.upper()),
                                level=1)
                self.separator_sheet_named("APPENDIX %s" % letter, title)
            elif kind == "plain1":
                self.heading(self.resolve(b[1]), 1)
            elif kind == "refs":
                self.references(b[1])
            elif kind == "h2":
                self.heading(self.resolve(b[1]), 2)
            elif kind == "h3":
                self.heading(self.resolve(b[1]), 3)
            elif kind == "p":
                self.para(self.resolve(b[1]))
            elif kind == "bul":
                self.bullets([self.resolve(x) for x in b[1]])
            elif kind == "num":
                self.bullets([self.resolve(x) for x in b[1]], numbered=True)
            elif kind == "note":
                self.para(self.resolve(b[1]), style="NoteBox")
            elif kind == "fig":
                _, key, filename, caption = b[:4]
                width = b[4] if len(b) > 4 else None
                self.fig_n += 1
                self.figure(filename, self.resolve(caption),
                            "%d.%d" % (self.chapter, self.fig_n), width)
            elif kind == "placeholder":
                _, key, caption, hint = b
                self.fig_n += 1
                self.placeholder_figure(self.resolve(caption),
                                        "%d.%d" % (self.chapter, self.fig_n), hint)
            elif kind == "tbl":
                _, key, caption, headers, rows = b[:5]
                widths = b[5] if len(b) > 5 else None
                self.tbl_n += 1
                self.table(self.resolve(caption), headers,
                           [[self.resolve(str(c)) for c in r] for r in rows],
                           "%d.%d" % (self.chapter, self.tbl_n), widths)
            elif kind == "code":
                size = b[3] if len(b) > 3 else 9.0
                keep = b[4] if len(b) > 4 else True
                self.code_block(self.resolve(b[1]) if b[1] else None, b[2],
                                size=size, keep=keep)
            elif kind == "listing":
                # Full-file appendix listing: smaller, allowed to flow.
                self.code_block(self.resolve(b[1]), b[2], size=8.0, keep=False)
            elif kind == "pb":
                self.page_break()
            else:
                raise ValueError("unknown block %r" % (kind,))
