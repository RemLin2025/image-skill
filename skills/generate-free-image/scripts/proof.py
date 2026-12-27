"""Proof sheet for critique: each PNG as a row of full / 64px / 32px / 16px / black-and-white.

Usage: python3 proof.py a.png [b.png ...] -o proof.png
Also prints luminance stats so flat, dark or blown-out renders are caught even without looking.
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("images", nargs="+")
ap.add_argument("-o", "--out", default="proof.png")
a = ap.parse_args()

ROW, PAD = 360, 24
rows = []
for i, path in enumerate(a.images):
    im = Image.open(path).convert("RGBA")
    if im.getchannel("A").getextrema()[0] == 0:  # transparent: judge the mark, not the empty canvas around it
        im = im.crop(im.getchannel("A").getbbox())
    flat = Image.new("RGB", im.size, "white"); flat.paste(im, mask=im.split()[3])
    lum = np.asarray(flat.convert("L"), dtype=float) / 255
    print(f"[{i + 1}] {path}: {im.width}x{im.height}  mean={lum.mean():.2f}  std={lum.std():.2f}  "
          f"clipped_white={(lum > 0.995).mean():.1%}  crushed_black={(lum < 0.005).mean():.1%}"
          + ("  WARNING: nearly flat" if lum.std() < 0.04 else ""))
    full = flat.copy(); full.thumbnail((ROW, ROW), Image.LANCZOS)
    cells = [full]
    for s in (64, 32, 16):  # true-size thumbnail, then shown 4x (nearest) so the 32/16px read is visible
        t = flat.copy(); t.thumbnail((s, s), Image.LANCZOS)
        cells.append(t.resize((t.width * (4 if s < 64 else 2), t.height * (4 if s < 64 else 2)), Image.NEAREST))
    # Distance from the background colour, so a mid-tone accent on the mark stays visible.
    px = np.asarray(full, dtype=int); far = np.abs(px - px[0, 0]).max(axis=2) > 60
    bw = Image.fromarray(np.where(far, 0, 255).astype("uint8")).convert("RGB")
    cells.append(bw)
    w = sum(c.width for c in cells) + PAD * (len(cells) + 1)
    row = Image.new("RGB", (w, ROW + 2 * PAD + 20), (236, 236, 236))
    x = PAD
    for c, label in zip(cells, ["full", "64px x2", "32px x4", "16px x4", "black/white"]):
        row.paste(c, (x, PAD + 20 + (ROW - c.height) // 2))
        ImageDraw.Draw(row).text((x, PAD), f"[{i + 1}] {label}", fill=(60, 60, 60))
        x += c.width + PAD
    rows.append(row)

sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows)), (236, 236, 236))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
sheet.save(a.out)
print(f"Saved {a.out}")
