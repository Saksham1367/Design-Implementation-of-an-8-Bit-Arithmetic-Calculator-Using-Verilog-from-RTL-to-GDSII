# -*- coding: utf-8 -*-
"""
Independent check of the finished PDF: caption numbering, the three generated
lists, and page numbering. Reads only the PDF, so it cannot inherit a mistake
from the generator.
"""

import re
import sys

import fitz

PDF = r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/06_Report/Minor_Project_Report.pdf"

# The hand-written table used to stop at xx, so the moment the front matter
# grew past twenty pages the checker reported the last pages as unnumbered
# even though they were numbered correctly. Parse the numeral properly
# instead of listing the ones we happen to have needed so far.
_ROMAN_VALUES = (("x", 10), ("ix", 9), ("v", 5), ("iv", 4), ("i", 1))


def roman_to_int(text):
    """Return the value of a lower-case roman numeral, or None if it is not one."""
    s = (text or "").strip().lower()
    if not s or any(ch not in "ivx" for ch in s):
        return None
    total, i = 0, 0
    while i < len(s):
        for sym, val in _ROMAN_VALUES:
            if s.startswith(sym, i):
                total += val
                i += len(sym)
                break
        else:
            return None
    # Reject strings that are made of the right letters but are not valid,
    # such as "iiii", by requiring the round trip to agree.
    return total if int_to_roman(total) == s else None


def int_to_roman(n):
    out, rest = [], n
    for sym, val in (("x", 10), ("ix", 9), ("v", 5), ("iv", 4), ("i", 1)):
        while rest >= val:
            out.append(sym)
            rest -= val
    return "".join(out)

problems = []
def bad(msg):
    problems.append(msg)

doc = fitz.open(PDF)
raw = [doc[i].get_text() for i in range(doc.page_count)]
flat = [" ".join(t.split()) for t in raw]


def footer_number(i):
    """The page number Word printed in the footer of pdf page i."""
    words = doc[i].get_text("words")          # x0,y0,x1,y1,word,...
    h = doc[i].rect.height
    cands = [w[4] for w in words if w[3] > h - 60]
    for c in cands:
        if re.fullmatch(r"\d+", c):
            return ("arabic", int(c))
        if re.fullmatch(r"[ivxl]+", c.lower()):
            return ("roman", roman_to_int(c))
    return (None, None)


# ---------------------------------------------------------------- numbering --
print("=" * 68)
print("PAGE NUMBERING")
print("=" * 68)
kinds = [footer_number(i) for i in range(doc.page_count)]
roman_seq = [(i, n) for i, (k, n) in enumerate(kinds) if k == "roman"]
arab_seq = [(i, n) for i, (k, n) in enumerate(kinds) if k == "arabic"]
print("unnumbered pages (cover/title/certificate): %d" %
      sum(1 for k, _ in kinds if k is None))
print("roman-numbered pages : %d  (%s .. %s)" %
      (len(roman_seq), roman_seq[0][1] if roman_seq else "-",
       roman_seq[-1][1] if roman_seq else "-"))
print("arabic-numbered pages: %d  (%s .. %s)" %
      (len(arab_seq), arab_seq[0][1] if arab_seq else "-",
       arab_seq[-1][1] if arab_seq else "-"))

for name, seq in (("roman", roman_seq), ("arabic", arab_seq)):
    nums = [n for _, n in seq]
    if nums != list(range(nums[0], nums[0] + len(nums))):
        bad("%s page numbers are not consecutive: %s" % (name, nums))
    else:
        print("  %s numbering is consecutive with no gaps" % name)
if arab_seq and arab_seq[0][1] != 1:
    bad("body numbering starts at %d, not 1" % arab_seq[0][1])

printed2pdf = {}
for i, (k, n) in enumerate(kinds):
    if k == "arabic":
        printed2pdf.setdefault(n, i)

# ------------------------------------------------------- caption sequencing --
print()
print("=" * 68)
print("CAPTION NUMBERING")
print("=" * 68)

front_end = min(i for i, (k, _) in enumerate(kinds) if k == "arabic")

def captions(word):
    """(label, page_printed, text) for every real caption in the body."""
    out = []
    pat = re.compile(r"%s (\d+)\.(\d+):\s*((?:(?!Figure \d|Table \d).){0,60})" % word)
    for i in range(front_end, doc.page_count):
        for m in pat.finditer(flat[i]):
            out.append(((int(m.group(1)), int(m.group(2))),
                        kinds[i][1], m.group(3).strip()))
    return out

for word in ("Figure", "Table"):
    caps = captions(word)
    labels = [c[0] for c in caps]
    print("%ss found in body: %d" % (word, len(labels)))
    if len(labels) != len(set(labels)):
        dupes = sorted({l for l in labels if labels.count(l) > 1})
        bad("duplicate %s numbers: %s" % (word, dupes))
    by_ch = {}
    for ch, nu in labels:
        by_ch.setdefault(ch, []).append(nu)
    for ch in sorted(by_ch):
        got = by_ch[ch]
        want = list(range(1, len(got) + 1))
        status = "ok" if got == want else "BROKEN"
        print("   chapter %d: %d %ss, %s" % (ch, len(got), word.lower(), status))
        if got != want:
            bad("%s numbering in chapter %d is %s, expected %s"
                % (word, ch, got, want))
    # captions must not run backwards through the document
    order = [l for l in labels]
    if order != sorted(order):
        bad("%s captions do not appear in ascending order" % word)
    else:
        print("   appear in ascending order through the document")

# ------------------------------------------------------------- the 3 lists --
print()
print("=" * 68)
print("CONTENTS, LIST OF FIGURES, LIST OF TABLES")
print("=" * 68)

def list_range(title, nxt):
    a = next(i for i in range(front_end) if title in flat[i][:60])
    b = next(i for i in range(a + 1, front_end) if nxt in flat[i][:60])
    return a, b

def entries(a, b, pat):
    txt = " ".join(flat[a:b])
    return re.findall(pat, txt)


# The lists of figures and tables are three-column tables now, not TOC fields
# with dot leaders, so they are read column-wise: a line holding just the
# label, then the name over as many lines as it needs, then a line holding
# just the page. Repeated headers and the roman footer are skipped.
_SKIP = {"Figure No.", "Name Of Figure", "Table no.", "Table name",
         "Page no.", "LIST OF FIGURES", "LIST OF TABLES"}


def table_list_entries(a, b):
    """Read a three-column list by column position, not by line text.

    Reading it line by line looked fine until a caption ending "licensed CC
    BY-SA 3.0" wrapped so that "3.0" sat alone on a line, and the parser took
    it for the next figure's number. Where a word sits across the page is the
    only reliable signal: the number column is hard left, the page column is
    hard right, and everything between them is the name.

    Rows are clustered with a tolerance rather than by exact coordinate. A
    caption like `array_multiplier.v` in the Vivado editor mixes a monospaced
    run with a serif one, the two sit on very slightly different baselines,
    and bucketing on the exact value split one printed line into two and
    scrambled the word order.
    """
    LABEL_X = 175.0
    PAGE_X = 470.0
    ROW_TOL = 5.0
    out = []
    for i in range(a, b):
        page = doc[i]
        h = page.rect.height
        words = [w for w in page.get_text("words") if w[1] <= h - 60]
        words.sort(key=lambda w: ((w[1] + w[3]) / 2.0, w[0]))

        rows = []
        for w in words:
            mid = (w[1] + w[3]) / 2.0
            if rows and abs(mid - rows[-1][0]) <= ROW_TOL:
                rows[-1][1].append(w)
            else:
                rows.append((mid, [w]))

        for _, row in rows:
            row = sorted(row, key=lambda w: w[0])
            text = " ".join(w[4] for w in row)
            if "Page no." in text or text.startswith("LIST OF"):
                continue                            # repeated header
            label = None
            pageno = None
            name = []
            for w in row:
                x0, word = w[0], w[4]
                if x0 < LABEL_X and re.fullmatch(r"\d+\.\d+", word):
                    label = word
                elif x0 > PAGE_X and re.fullmatch(r"\d+", word):
                    pageno = word
                else:
                    name.append(word)
            if label is not None:
                out.append([label, name, pageno])
            elif out:
                out[-1][1].extend(name)
                if pageno is not None and out[-1][2] is None:
                    out[-1][2] = pageno
    return [(l, " ".join(n), p) for l, n, p in out if p is not None]


lof_a, lof_b = list_range("LIST OF FIGURES", "LIST OF TABLES")
lot_a, lot_b = list_range("LIST OF TABLES", "EXECUTIVE SUMMARY")
# The Contents is the last thing in the front matter now, so it runs to the
# end of it rather than up to the next list.
toc_a = next(i for i in range(front_end) if "CONTENTS" in flat[i][:60])
toc_b = front_end

for word, (a, b) in (("Figure", (lof_a, lof_b)), ("Table", (lot_a, lot_b))):
    listed = table_list_entries(a, b)
    caps = captions(word)
    cap_by_label = {}
    for c in caps:
        cap_by_label.setdefault("%d.%d" % c[0], (c[1], c[2]))
    print("%-7s list entries: %-4d  body captions: %d"
          % (word, len(listed), len(caps)))

    listed_labels = [e[0] for e in listed]
    body_labels = ["%d.%d" % c[0] for c in caps]
    key = lambda t: tuple(int(x) for x in t.split("."))
    if set(listed_labels) != set(body_labels):
        bad("%s list and body disagree: only in list %s | only in body %s"
            % (word, sorted(set(listed_labels) - set(body_labels), key=key),
               sorted(set(body_labels) - set(listed_labels), key=key)))
    elif listed_labels != sorted(body_labels, key=key):
        bad("%s list is not in the same order as the body" % word)
    else:
        print("   list matches the body exactly: %d entries, same order"
              % len(listed_labels))

    wrong_page, missing, wrong_text = 0, 0, 0
    for label, text, pg in listed:
        if label not in cap_by_label:
            missing += 1
            bad("%s %s is listed but does not exist in the body" % (word, label))
            continue
        real_pg, real_text = cap_by_label[label]
        if int(pg) != real_pg:
            wrong_page += 1
            bad("%s %s listed on page %s but is on page %s"
                % (word, label, pg, real_pg))
        a_txt = re.sub(r"\s+", " ", text)[:40].lower()
        b_txt = re.sub(r"\s+", " ", real_text)[:40].lower()
        if a_txt and b_txt and not b_txt.startswith(a_txt[:25]):
            wrong_text += 1
            bad("%s %s text differs:\n      list: %s\n      body: %s"
                % (word, label, a_txt, b_txt))
    print("   page numbers wrong: %d | missing from body: %d | text mismatch: %d"
          % (wrong_page, missing, wrong_text))

# ------------------------------------------------------------- the contents --
toc = entries(toc_a, toc_b, r"((?:CHAPTER \d+|\d+\.\d+(?:\.\d+)?)\s+[^.]{3,70}?)\s*\.{3,}\s*(\d+)")
print("Contents entries: %d" % len(toc))
heading_pat = re.compile(r"^(\d+\.\d+(?:\.\d+)?)\s")
wrong = 0
for text, pg in toc:
    m = heading_pat.match(text.strip())
    if not m:
        continue
    num = m.group(1)
    pdf_i = printed2pdf.get(int(pg))
    if pdf_i is None:
        wrong += 1
        bad("contents points at page %s which does not exist" % pg)
        continue
    found = any(num in flat[j] for j in (pdf_i, min(pdf_i + 1, doc.page_count - 1)))
    if not found:
        wrong += 1
        bad("contents: section %s not found on its listed page %s" % (num, pg))
print("   section entries whose page could not be confirmed: %d" % wrong)

# ------------------------------------------------------------------ verdict --
print()
print("=" * 68)
if problems:
    print("PROBLEMS FOUND: %d" % len(problems))
    for p in problems:
        print("  - %s" % p)
    sys.exit(1)
print("ALL CHECKS PASSED")
print("=" * 68)
