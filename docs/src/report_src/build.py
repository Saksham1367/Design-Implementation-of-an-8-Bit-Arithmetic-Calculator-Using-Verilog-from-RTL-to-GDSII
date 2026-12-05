# -*- coding: utf-8 -*-
"""Assemble the complete minor project report as a .docx."""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import front                                   # noqa: E402
from render import Report                      # noqa: E402

OUT_DIR = r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/06_Report"
OUT_NAME = "Minor_Project_Report.docx"

CHAPTER_MODULES = ["ch1", "ch2", "ch3", "ch4", "back"]


def load_chapters():
    chapters = []
    for name in CHAPTER_MODULES:
        path = os.path.join(HERE, name + ".py")
        if not os.path.exists(path):
            print("   (%s not written yet - skipped)" % name)
            continue
        mod = importlib.import_module(name)
        chapters.append(mod.blocks())
        print("   loaded %s (%d blocks)" % (name, len(chapters[-1])))
    return chapters


def main():
    fig_dir = os.path.join(HERE, "figs")
    rep = Report(fig_dir)

    print("loading chapters...")
    chapters = load_chapters()

    # Pre-pass so [[fig:x]] / [[tbl:x]] cross references resolve.
    rep.assign_labels(chapters)

    print("rendering front matter...")
    front.build(rep)

    print("rendering body...")
    rep.new_section(numbering="decimal", start=1, footer_size=11)
    for blocks in chapters:
        rep.render(blocks)

    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    out = os.path.join(OUT_DIR, OUT_NAME)
    rep.doc.save(out)
    size = os.path.getsize(out) / 1048576.0
    print("\nsaved %s  (%.1f MB)" % (out, size))
    return out


if __name__ == "__main__":
    main()
