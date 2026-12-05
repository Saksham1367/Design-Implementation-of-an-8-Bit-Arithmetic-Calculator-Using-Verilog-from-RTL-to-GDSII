# -*- coding: utf-8 -*-
"""Copy the screenshots into a working folder, downscaling the huge renders."""

import os
import shutil

from PIL import Image

SRC = r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/07_Screenshots"
EXTRA = {
    "waveform.png": r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/03_Simulation/waveform.png",
    "gtbit.jpg": r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/06_Report/gtbit.jpg",
    "die_full.png": r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/05_Physical_GDSII/die_full.png",
    "die_zoom.png": r"C:/Users/saksh/Desktop/Calculator_RTL_to_GDSII/05_Physical_GDSII/die_zoom.png",
}
DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
# Screenshots are flat-colour PNGs that already compress extremely well;
# re-encoding them actually triples the file size, so they are copied byte for
# byte. Only the huge layout renders are worth resampling.
MAX_PX = 2400
DIE_PX = 1700


def put(name, path):
    out = os.path.join(DST, name)
    try:
        im = Image.open(path)
        w, h = im.size
    except Exception as exc:                      # not an image we can touch
        shutil.copy2(path, out)
        print("copied raw %-34s (%s)" % (name, exc))
        return
    # Layout renders are dense dithered artwork. Keeping them as PNG costs
    # 8-12 MB each; as JPEG they are a few hundred KB and look identical on
    # paper. Screenshots of text stay PNG so the glyphs stay crisp.
    if "die" in name.lower():
        scale = min(1.0, DIE_PX / float(max(w, h)))
        if scale < 1.0:
            im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
        if im.mode != "RGB":
            im = im.convert("RGB")
        out = os.path.splitext(out)[0] + ".jpg"
        im.save(out, "JPEG", quality=88, optimize=True, progressive=True)
        print("jpeg    %-34s %dx%d -> %dx%d  %.2f MB"
              % (name, w, h, im.size[0], im.size[1],
                 os.path.getsize(out) / 1048576.0))
        return
    if max(w, h) <= MAX_PX:
        im.close()
        shutil.copy2(path, out)
        print("copied  %-34s %dx%d" % (name, w, h))
        return
    scale = MAX_PX / float(max(w, h))
    im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    if im.mode in ("RGBA", "P"):
        im = im.convert("RGB")
    im.save(out, optimize=True)
    print("resized %-34s %dx%d -> %dx%d" % (name, w, h, im.size[0], im.size[1]))


def main():
    if not os.path.isdir(DST):
        os.makedirs(DST)
    for f in sorted(os.listdir(SRC)):
        if f.lower().endswith(".png"):
            put(f, os.path.join(SRC, f))
    for name, path in EXTRA.items():
        if os.path.exists(path):
            put(name, path)
        else:
            print("MISSING %s" % path)
    # Freely licensed reference diagrams for Chapter 1. Credits are recorded
    # in web_figs/CREDITS.json and reproduced in each figure caption.
    web = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web_figs")
    if os.path.isdir(web):
        for f in sorted(os.listdir(web)):
            if f.lower().endswith((".png", ".jpg", ".jpeg")):
                put(f, os.path.join(web, f))
    total = sum(os.path.getsize(os.path.join(DST, f)) for f in os.listdir(DST))
    print("\n%d files, %.1f MB total" % (len(os.listdir(DST)), total / 1024.0 / 1024.0))


if __name__ == "__main__":
    main()
