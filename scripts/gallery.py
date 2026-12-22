"""Draw the gallery of the figure library: every example in docs/figures/examples/ as a small PNG in docs/figures/,
and the page docs/figures/gallery.md with each picture and its program.

    uv run python scripts/gallery.py                            # needs tectonic, pdftocairo and pdfseparate
    uv run python scripts/gallery.py cells physics              # draw the pictures of these two files only
    uv run python scripts/gallery.py cells --sheet /tmp/sheets  # a contact sheet /tmp/sheets/cells.png, nothing else

The PNGs are 8-bit palette images at 150 dpi, each less than 60 KB. A contact sheet has all the pictures of one file in
one image, each at the size that it has on the page of a book at 150 dpi, to look at before a commit.
"""

from __future__ import annotations

import argparse
import glob
import inspect
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bhb import figs  # noqa: E402
from bhb.figlib import make, style  # noqa: E402

OUT = os.path.join(ROOT, "docs", "figures")
DPI = 150
LIMIT = 60_000


def png(pdf: str, dest: str):
    """Rasterise one page, trim the white margin and keep a palette image (small, and the same each run)."""
    from PIL import Image

    stem = dest[:-4]
    subprocess.run(["pdftocairo", "-png", "-r", str(DPI), "-singlefile", pdf, stem], check=True)
    figs.trim(dest, pad=10)
    im = Image.open(dest).convert("RGB")
    # the paper and the text keep their own colours, which a mean with the colours near them would change
    few = im.quantize(colors=62, method=Image.Quantize.MAXCOVERAGE, kmeans=2, dither=0).getpalette()[:3 * 62]
    palette = np.array([255, 255, 255, *bytes.fromhex(style.INK), *few], np.uint8).reshape(-1, 3)
    pixels = np.asarray(im)
    seen, place = np.unique(pixels.reshape(-1, 3), axis=0, return_inverse=True)
    near = np.square(seen[:, None].astype(int) - palette[None].astype(int)).sum(axis=2).argmin(axis=1)
    out = Image.fromarray(near[place].reshape(pixels.shape[:2]).astype(np.uint8), "L")
    out.putpalette(palette.ravel().tolist())
    out.save(dest, optimize=True)


def sheet(pictures: list[tuple[str, str]], dest: str, cols: int = 2):
    """Put the pictures (name, PNG file) in columns in one image, each with its name above it."""
    from PIL import Image, ImageDraw

    gap, head = 24, 16
    ims = [(name, Image.open(p).convert("RGB")) for name, p in pictures]
    wide = max(im.width for _, im in ims)
    ends = [0] * cols
    places = []
    for name, im in ims:
        k = ends.index(min(ends))
        places.append((k, ends[k], name, im))
        ends[k] += im.height + head + gap
    page = Image.new("RGB", (cols * wide + (cols + 1) * gap, max(ends) + gap), "white")
    d = ImageDraw.Draw(page)
    for k, y, name, im in places:
        x = gap + k * (wide + gap)
        d.text((x, y + gap - 10), name, fill=(110, 110, 110))
        page.paste(im, (x, y + gap + head - 10))
    page.save(dest, optimize=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Draw the gallery of the figure library.")
    ap.add_argument("files", nargs="*", help="names of example files without .py (all files when none is given)")
    ap.add_argument("--sheet", metavar="DIR", help="write one contact sheet for each file into DIR, and nothing else")
    args = ap.parse_args(argv)
    paths = sorted(glob.glob(os.path.join(OUT, "examples", "*.py")))
    stems = [os.path.basename(p)[:-3] for p in paths]
    for name in args.files:
        if name not in stems:
            ap.error(f"no example file {name}: the files are {', '.join(stems)}")
    pages = []
    failed = 0
    for path, stem in zip(paths, stems, strict=True):
        code = re.search(r'^CODE = "(\w+)"', open(path).read(), re.M).group(1)
        mod, registered = figs._load(path, code)
        pages.append((path, mod, registered))
        if args.files and stem not in args.files:
            continue
        items = [(name, make(f)) for name, f in registered.items()]
        with tempfile.TemporaryDirectory() as tmp:
            bad = figs.compile_tikz(code, items, tmp)
            failed += len(bad)
            good = [name for name, _ in items if name not in bad]
            out = tmp if args.sheet else OUT
            for name in good:
                png(os.path.join(tmp, name + ".pdf"), os.path.join(out, name + ".png"))
            if args.sheet and good:
                os.makedirs(args.sheet, exist_ok=True)
                sheet([(n, os.path.join(tmp, n + ".png")) for n in good], os.path.join(args.sheet, stem + ".png"))
    n = sum(len(r) for (*_, r), stem in zip(pages, stems, strict=True) if not args.files or stem in args.files)
    print(f"{n} examples drawn, {failed} failed")
    if args.sheet:
        return 1 if failed else 0
    write_page(pages)
    big = [p for p in glob.glob(os.path.join(OUT, "*.png")) if os.path.getsize(p) > LIMIT]
    for p in big:
        print(f"{os.path.relpath(p, ROOT)}: {os.path.getsize(p)} bytes, more than {LIMIT}", file=sys.stderr)
    return 1 if failed or big else 0


def write_page(pages):
    out = ["# Gallery of the figure library", "",
           "Each picture is drawn by the program under it. The programs are in docs/figures/examples/, and"
           " `uv run python scripts/gallery.py` draws them again. The rules and the API are in"
           " [figures.md](../figures.md).", ""]
    for path, mod, registered in pages:
        out += [f"## {os.path.basename(path)}", "", (mod.__doc__ or "").strip().split("\n")[0], ""]
        for name, f in registered.items():
            doc = inspect.getdoc(f.fn) or ""
            src = inspect.getsource(f.fn)
            src = re.sub(r'\n    """.*?"""\n', "\n", src, count=1, flags=re.S)
            out += [f"### {name}", "", doc, "", f"![{name}]({name}.png)", "", "```python", src.rstrip(), "```", ""]
    open(os.path.join(OUT, "gallery.md"), "w").write("\n".join(out))


if __name__ == "__main__":
    sys.exit(main())
