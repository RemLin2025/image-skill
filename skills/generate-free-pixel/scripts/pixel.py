#!/usr/bin/env python3
"""Render hand-placed pixel art from a text grid, and proof it.

  pixel.py render ART.txt OUT.png [--scale N] [--mirror even|odd]
      writes OUT.png (whole-number upscale) and OUT.1x.png (true size), prints checks
  pixel.py proof A.txt [B.txt ...] -o proof.png [--mirror even|odd]
      contact sheet: true size, x4, x8 on light and dark, silhouette

ART.txt format (lines starting with '#' are comments; one character per pixel, no spaces in the grid):

  palette
  . transparent
  K #1b1b2f
  s #f4d1a6
  grid
  ..KKKK..
  .KssssK.
"""
import argparse, re, sys
from pathlib import Path
from PIL import Image, ImageDraw

HEX = re.compile(r"#?([0-9a-fA-F]{6})([0-9a-fA-F]{2})?$")


def parse(text, mirror=None):
    """-> (rows, palette {char: (r,g,b,a)}). Raises ValueError with a line number on bad input."""
    pal, rows, mode = {}, [], None
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if not line or line.startswith("#"):  # '#' is reserved for comments, so it is never a palette char
            continue
        if line.strip() in ("palette", "grid"):
            mode = line.strip(); continue
        if mode == "palette":
            parts = line.split()
            if len(parts) != 2 or len(parts[0]) != 1:
                raise ValueError(f"line {n}: palette lines are '<char> <#rrggbb|transparent>'")
            if parts[1].lower() == "transparent":
                pal[parts[0]] = (0, 0, 0, 0)
            elif m := HEX.match(parts[1]):
                h = m.group(1) + (m.group(2) or "ff")
                pal[parts[0]] = tuple(int(h[i:i + 2], 16) for i in range(0, 8, 2))
            else:
                raise ValueError(f"line {n}: bad colour {parts[1]!r}")
        elif mode == "grid":
            if " " in line:
                raise ValueError(f"line {n}: spaces in the grid; use a palette char such as '.' for transparent")
            rows.append(line)
        else:
            raise ValueError(f"line {n}: text before 'palette'")
    if not rows:
        raise ValueError("no grid")
    if mirror == "even":
        rows = [r + r[::-1] for r in rows]
    elif mirror == "odd":
        rows = [r + r[-2::-1] for r in rows]
    widths = {len(r) for r in rows}
    if len(widths) > 1:
        bad = [i + 1 for i, r in enumerate(rows) if len(r) != len(rows[0])]
        raise ValueError(f"rows differ in width ({sorted(widths)}); first row is {len(rows[0])}, mismatched grid rows: {bad[:10]}")
    unknown = sorted({c for r in rows for c in r} - pal.keys())
    if unknown:
        raise ValueError(f"characters not in palette: {''.join(unknown)}")
    return rows, pal


def to_image(rows, pal):
    im = Image.new("RGBA", (len(rows[0]), len(rows)))
    im.putdata([pal[c] for r in rows for c in r])
    return im


def checks(rows, pal):
    """Human-readable findings. Isolated pixels are listed, not banned: an eye glint is one on purpose."""
    h, w = len(rows), len(rows[0])
    opaque = lambda c: pal[c][3] > 0
    used = {c for r in rows for c in r}
    colours = sorted(c for c in used if opaque(c))
    out = [f"size {w}x{h}, {len(colours)} colours: {''.join(colours)}"]
    if unused := sorted(set(pal) - used):
        out.append(f"unused palette entries: {''.join(unused)}")
    lone = []
    for y in range(h):
        for x in range(w):
            c = rows[y][x]
            if not opaque(c):
                continue
            nb = [rows[j][i] for j in range(max(0, y - 1), min(h, y + 2)) for i in range(max(0, x - 1), min(w, x + 2)) if (i, j) != (x, y)]
            if c not in nb:
                lone.append((x, y))
    if lone:
        out.append(f"isolated pixels ({len(lone)}), keep only deliberate ones: {lone[:12]}{' …' if len(lone) > 12 else ''}")
    edge = [r[0] for r in rows] + [r[-1] for r in rows] + list(rows[0]) + list(rows[-1])
    if any(opaque(c) for c in edge) and any(not opaque(c) for c in used):  # transparent bg = a sprite
        out.append("art touches the canvas edge (fine for tiles and scenes, usually a mistake for sprites)")
    if len(colours) > 32:
        out.append("WARNING: over 32 colours; it will read as noise, not pixel art")
    return out


def render(path, out, scale=None, mirror=None):
    rows, pal = parse(Path(path).read_text(), mirror)
    im = to_image(rows, pal)
    scale = scale or max(1, 768 // max(im.size))  # whole number only: anything else makes uneven pixels
    o = Path(out)
    im.save(o.with_suffix(".1x.png"))
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(o)
    return im, scale, checks(rows, pal)


def proof(paths, out, mirror=None):
    LIGHT, DARK, PAD = (236, 236, 236, 255), (34, 32, 52, 255), 16
    strips = []
    for i, p in enumerate(paths):
        rows, pal = parse(Path(p).read_text(), mirror)
        im = to_image(rows, pal)
        sil = Image.new("RGBA", im.size, (0, 0, 0, 0)); sil.paste((0, 0, 0, 255), mask=im.split()[3])
        cells = [("1x", im, LIGHT), ("x4", im, LIGHT), ("x8 light", im, LIGHT), ("x8 dark", im, DARK), ("silhouette x8", sil, LIGHT)]
        tiles = []
        for label, src, bg in cells:
            k = 1 if label == "1x" else 4 if label == "x4" else 8
            big = src.resize((src.width * k, src.height * k), Image.NEAREST)
            t = Image.new("RGBA", (big.width + PAD * 2, big.height + PAD * 2 + 14), bg)
            t.alpha_composite(big, (PAD, PAD + 14))
            ImageDraw.Draw(t).text((PAD, 2), f"[{i + 1}] {label}", fill=(120, 120, 120, 255))
            tiles.append(t)
        strip = Image.new("RGBA", (sum(t.width for t in tiles), max(t.height for t in tiles)), LIGHT)
        x = 0
        for t in tiles:
            strip.paste(t, (x, 0)); x += t.width
        strips.append(strip)
    sheet = Image.new("RGBA", (max(s.width for s in strips), sum(s.height for s in strips)), LIGHT)
    y = 0
    for s in strips:
        sheet.paste(s, (0, y)); y += s.height
    sheet.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render"); r.add_argument("art"); r.add_argument("out")
    r.add_argument("--scale", type=int); r.add_argument("--mirror", choices=["even", "odd"])
    p = sub.add_parser("proof"); p.add_argument("art", nargs="+"); p.add_argument("-o", "--out", default="proof.png")
    p.add_argument("--mirror", choices=["even", "odd"])
    a = ap.parse_args()
    try:
        if a.cmd == "render":
            if a.scale is not None and a.scale < 1:
                sys.exit("--scale must be a whole number of at least 1")
            im, k, notes = render(a.art, a.out, a.scale, a.mirror)
            print(f"Saved {a.out} (x{k}) and {Path(a.out).with_suffix('.1x.png')}")
            print("\n".join(notes))
        else:
            proof(a.art, a.out, a.mirror)
            print(f"Saved {a.out}")
    except (ValueError, OSError) as e:
        sys.exit(f"error: {e}")


if __name__ == "__main__":
    main()
