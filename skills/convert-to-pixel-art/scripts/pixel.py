#!/usr/bin/env python3
"""Convert an image to true pixel art: one colour per cell, whole-number upscale.

  pixel.py convert IN OUT.png [--preset default|photo|outline|sticker|sprite] [--size 96] [--colors 32]
  pixel.py sizes   IN OUT.png [same options]     contact sheet of your image at several sizes
  pixel.py mask    IN OUT.png [--only/--add/--cut ...]  cutout overlay with coordinates, to check the edge
  pixel.py fingerprint REF.png OUT.json   measure how a reference pixel art draws its lines (then use --like)
"""
import argparse, json, re, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy import ndimage as ndi
from sklearn.cluster import KMeans

import style

K = 12                       # source samples per cell side; a whole number keeps every cell the same size
BLACK, WHITE = (20, 12, 28), (255, 255, 255)
PRESETS = {                  # cutout, black outline, white ring width, default size, default colours (0 = no limit)
    "default": (False, False, 0, 96, 32),
    "photo": (False, False, 0, 128, 0),
    "outline": (True, True, 0, 96, 32),
    "sticker": (True, True, 2, 96, 32),
    "sprite": (True, True, 0, 64, 16),
}
SIZES = (32, 48, 64, 96, 128)
CROSS = ndi.generate_binary_structure(2, 1)   # 4-neighbour, so outlines have no doubled corners


oklab = style.oklab


def load(path):
    try:
        im = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
    except OSError as e:                                      # missing, unreadable or not an image
        sys.exit(f"Can't open image: {e}")
    im.thumbnail((2048, 2048), Image.LANCZOS)
    a = np.array(im)
    return a[..., :3], a[..., 3]


# ---------- cutout ----------
def shape_mask(spec, hw):
    """'ellipse:cx,cy,rx,ry[,deg]' or 'poly:x,y x,y x,y' in source pixels."""
    kind, _, body = spec.partition(":")
    n = [float(v) for v in re.split(r"[ ,]+", body.strip())]
    m = np.zeros(hw, np.uint8)
    if kind == "ellipse" and len(n) in (4, 5):
        cv2.ellipse(m, ((n[0], n[1]), (2 * n[2], 2 * n[3]), n[4] if len(n) == 5 else 0), 255, -1)
    elif kind == "poly" and len(n) >= 6 and len(n) % 2 == 0:
        cv2.fillPoly(m, [np.array(n).reshape(-1, 2).round().astype(np.int32)], 255)
    else:
        sys.exit(f"bad shape '{spec}': use ellipse:cx,cy,rx,ry[,deg] or poly:x,y x,y x,y")
    return m > 0


def cutout(rgb, alpha, add=(), cut=(), only=()):
    """Soft subject mask 0..1. Two models are combined because each drops different parts."""
    if (alpha < 250).mean() > .01:
        soft = alpha / 255
    else:
        try:
            from rembg import new_session, remove
        except ImportError:
            sys.exit('Cutouts need rembg:  python3 -m pip install "rembg[cpu]"')
        im = Image.fromarray(rgb)
        # named on purpose: rembg's default model needs a paid licence for commercial use
        soft = np.max([np.array(remove(im, session=new_session(m), only_mask=True))
                       for m in ("isnet-general-use", "u2net")], axis=0) / 255
    if only:
        soft = soft * np.any([shape_mask(s, soft.shape) for s in only], axis=0)
    for s in add:
        soft = np.where(shape_mask(s, soft.shape), 1, soft)
    for s in cut:
        soft = np.where(shape_mask(s, soft.shape), 0, soft)
    lab, n = ndi.label(soft > .5)
    if not n:
        sys.exit("No subject found. Mark it with --add, or use --preset default.")
    area = ndi.sum_labels(np.ones_like(lab), lab, range(1, n + 1))
    keep = np.isin(lab, 1 + np.flatnonzero(area >= .02 * area.max()))   # drop specks, keep real parts
    return soft * ndi.binary_dilation(keep, iterations=2)


def bleed(rgb, mask, r):
    """Repaint the rim and background with the nearest safe inside colour, so no background leaks in."""
    # padded, because a tight crop would otherwise hide the edge at its outermost rows
    core = ndi.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1] > r
    core |= mask & (ndi.distance_transform_edt(~core) > 2 * r + 2)      # thin parts have no core: keep them
    if not core.any():
        core = mask
    i = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True)
    return rgb[tuple(i)]


# ---------- conversion ----------
def cells(rgb, w, h):
    """Main colour of each cell (2-means, bigger group wins) rather than a blurry average."""
    b = rgb.reshape(h, K, w, K, 3).transpose(0, 2, 1, 3, 4).reshape(h * w, K * K, 3).astype(float)
    order = np.argsort(b.sum(2), 1)
    c = np.stack([np.take_along_axis(b, order[:, [q], None], 1)[:, 0] for q in (K * K // 8, -K * K // 8)], 1)
    for _ in range(6):
        near = ((b[:, :, None] - c[:, None]) ** 2).sum(3).argmin(2)
        for j in (0, 1):
            m = (near == j)[..., None]
            c[:, j] = np.where(m.any(1), (b * m).sum(1) / np.maximum(m.sum(1), 1), c[:, j])
    return c[np.arange(len(c)), (near.mean(1) > .5).astype(int)].reshape(h, w, 3)


def read_palette(spec):
    """An image, or hex colours separated by commas/spaces."""
    if Path(spec).is_file():
        rgb, a = load(spec)
        px = rgb[a > 127]
        u = np.unique(px, axis=0)
        return u.astype(float) if len(u) <= 64 else fit_palette(px[::max(1, len(px) // 20000)], 24)
    hexes = re.findall(r"[0-9a-fA-F]{6}", spec)
    if len(hexes) < 2:
        sys.exit(f"palette '{spec}' is neither a file nor a list of hex colours")
    return np.array([[int(x[i:i + 2], 16) for i in (0, 2, 4)] for x in hexes], float)


HUE = np.array([1, 4, 4])    # colour counts more than lightness, or small accents (eyes) vanish


def fit_palette(px, n):
    px = np.asarray(px, float)
    n = min(n, len(np.unique(px.round(), axis=0)))
    lab = KMeans(n, n_init=6, random_state=0).fit(oklab(px) * HUE).labels_
    return np.array([np.median(px[lab == i], 0) for i in range(n)]).round()


def despeckle(idx, pal, on):
    """Single stray pixels take the commonest neighbour colour; strong contrast (eye glints) is kept."""
    lab, out = oklab(pal), idx.copy()
    for y, x in np.argwhere(on):
        ys, xs = slice(max(0, y - 1), y + 2), slice(max(0, x - 1), x + 2)
        near = idx[ys, xs][on[ys, xs]]
        if (near == idx[y, x]).sum() == 1 and len(near) > 1:
            best = np.bincount(near[near != idx[y, x]]).argmax()
            if np.linalg.norm(lab[best] - lab[idx[y, x]]) < .2:
                out[y, x] = best
    return out


def tidy_edge(on):
    """Remove one-pixel bumps, fill one-pixel notches, drop crumbs cut off from the subject."""
    n = ndi.convolve(on.astype(int), CROSS.astype(int), mode="constant") - on
    on = (on & (n > 1)) | (~on & (n > 2))
    lab, k = ndi.label(on, np.ones((3, 3)))
    if k < 2:
        return on
    area = np.bincount(lab.ravel())[1:]
    return np.isin(lab, 1 + np.flatnonzero(area >= .02 * area.max()))


def prepare(a):
    """Everything that doesn't depend on size, so the size sheet runs the cutout once."""
    rgb, alpha = load(a.input)
    if a.brightness or a.contrast or a.saturation:
        f = (rgb.astype(float) - 128) * (1 + a.contrast / 100) + 128 + a.brightness * 1.28
        g = f.mean(2, keepdims=True)
        rgb = np.clip(g + (f - g) * (1 + a.saturation / 100), 0, 255).astype(np.uint8)
    cut = PRESETS[a.preset][0] or (alpha < 250).mean() > .01
    return rgb, cutout(rgb, alpha, a.add, a.cut, a.only) if cut else None


def convert(rgb, soft, preset, size, colors, pal=None, like=None, feats=()):
    """Return true-size RGBA. `size` is the longest side of the final image, borders included."""
    _, black, ring, _, _ = PRESETS[preset]
    border = black + ring
    inner = size - 2 * border
    if inner < 8:
        sys.exit("size is too small")
    if soft is not None:
        ys, xs = np.where(soft > .5)
        s = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        rgb, soft = rgb[s], soft[s]
        feats = [f[s] for f in feats]
    H, W = rgb.shape[:2]
    step = max(H, W) / inner                                  # source px per cell, same both ways = square
    w, h = max(1, round(W / step)), max(1, round(H / step))
    if soft is not None:
        rgb = bleed(rgb, soft > .5, max(3, step * .5, max(H, W) / 150))
    interp = cv2.INTER_AREA if step > K else cv2.INTER_CUBIC
    fm = [cv2.resize(f.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) > .4 for f in feats]
    if preset == "photo":                                     # plain block average keeps gradients and small accents
        px = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA).astype(float)
    else:
        px = cells(cv2.resize(rgb, (w * K, h * K), interpolation=interp), w, h)
    on = np.ones((h, w), bool)
    if soft is not None:
        # smoothing over about half a cell turns a wobbly model edge into clean steps
        pad = int(step * 2) + 2
        sm = cv2.GaussianBlur(np.pad((soft > .5).astype(np.float32), pad), (0, 0), max(.8, step * .5))
        sm = sm[pad:-pad, pad:-pad]
        on = tidy_edge(cv2.resize(sm, (w, h), interpolation=cv2.INTER_AREA) > .5)
        if not on.any():
            sys.exit("The subject vanished at this size. Use a bigger --size.")
    lab = oklab(px)
    if not colors and pal is None:
        out = np.zeros((h, w, 4), np.uint8)
        out[on] = np.c_[px.round()[on], np.full(on.sum(), 255)]
        return np.pad(out, ((border,) * 2, (border,) * 2, (0, 0)))
    if pal is None:
        pal, weight = fit_palette(px[on], max(2, colors - black - bool(ring))), HUE
    else:
        # someone else's palette: stretch lightness to its range first, or the picture goes flat
        weight, L = 1, oklab(pal)[:, 0]
        lo, hi = np.percentile(lab[on][:, 0], (2, 98))
        lab[..., 0] = (lab[..., 0] - lo) / max(hi - lo, .05) * np.ptp(L) + L.min()
    idx = ((lab[:, :, None] * weight - oklab(pal) * weight) ** 2).sum(3).argmin(2)
    out = np.zeros((h, w, 4), np.uint8)
    out[on] = np.c_[pal[despeckle(idx, pal, on)][on], np.full(on.sum(), 255)]
    out, on = np.pad(out, ((border,) * 2, (border,) * 2, (0, 0))), np.pad(on, border)
    todo = [BLACK] * black + [WHITE] * ring
    if like:                                                  # lines coloured from the fill, like the reference's
        rgb2, info = style.stylize(out[..., :3], on, like, [np.pad(f, border) for f in fm], ring=bool(black))
        out[..., :3] = rgb2
        if black:
            out[info["ring"], 3] = 255
            on, todo = on | info["ring"], [WHITE] * ring
    for col in todo:
        grown = ndi.binary_dilation(on, CROSS)
        out[grown & ~on] = (*col, 255)
        on = grown
    if preset == "sprite":                                    # square canvas, standing on the bottom edge
        c = np.zeros((size, size, 4), np.uint8)
        x = (size - out.shape[1]) // 2
        c[size - out.shape[0]:, x:x + out.shape[1]] = out
        out = c
    return out


def enlarge(a, scale):
    return a.repeat(scale, 0).repeat(scale, 1)


def is_true_pixel_art(big, scale):
    h, w = big.shape[:2]
    return h % scale == 0 and w % scale == 0 and np.array_equal(enlarge(big[::scale, ::scale], scale), big)


# ---------- commands ----------
def on_grey(a):
    return np.where(a[..., 3:] > 0, a[..., :3], 150).astype(np.uint8)


def load_like(spec):
    """A fingerprint .json, or a pixel art image (enlarged or not) to measure."""
    if spec.endswith(".json"):
        return json.load(open(spec))
    nat, _ = style.native(np.array(Image.open(spec).convert("RGB")))
    return style.fingerprint(nat)


def cmd_fingerprint(a):
    nat, sc = style.native(np.array(Image.open(a.input).convert("RGB")))
    fp = style.fingerprint(nat)
    json.dump(fp, open(a.output, "w"), indent=1)
    Image.fromarray(style.line_map(nat)).save(Path(a.output).with_suffix(".png"))
    print(f"native {nat.shape[1]}x{nat.shape[0]} (cells of {sc}px); dark lines {fp['dark_cov_fig']:.1%} of the figure, "
          f"light lines {fp['light_cov_fig']:.1%}, inner {fp['inner_share']:.0%}, near-black {fp['near_black']:.0%}\n"
          f"{a.output}\n{Path(a.output).with_suffix('.png')}  (lines at full brightness, the rest dimmed)")


def cmd_convert(a):
    rgb, soft = prepare(a)
    like = a.like and load_like(a.like)
    if like and not a.size_given:
        a.size = max(like["size"])
    feats = [shape_mask(s, rgb.shape[:2]) for s in a.feature]
    out = convert(rgb, soft, a.preset, a.size, a.colors, a.palette and read_palette(a.palette), like, feats)
    scale = a.scale or max(1, round(1024 / max(out.shape[:2])))
    big, p = enlarge(out, scale), Path(a.output)
    assert is_true_pixel_art(big, scale)
    small = p.with_name(f"{p.stem}-{out.shape[1]}x{out.shape[0]}.png")
    Image.fromarray(big).save(p)
    Image.fromarray(out).save(small)
    n = len(np.unique(out[out[..., 3] > 0], axis=0))
    print(f"{out.shape[1]}x{out.shape[0]} px, {n} colors, every pixel exactly {scale}x{scale}\n{p}\n{small}")
    if like:
        fp = style.fingerprint(out[..., :3], out[..., 3] > 0)
        rows, ok = style.compare(like, fp)
        print("\nline style vs reference:")
        for name, r, o, good in rows:
            print(f"  {'ok  ' if good else 'FAIL'} {name}: reference {r}, this {o}")
        Image.fromarray(style.line_map(out[..., :3])).save(p.with_name(f"{p.stem}-lines.png"))


def cmd_sizes(a):
    rgb, soft = prepare(a)
    pal, tiles = a.palette and read_palette(a.palette), []
    for s in SIZES:
        o = on_grey(convert(rgb, soft, a.preset, s, a.colors, pal))
        tiles.append((f"{s}px", enlarge(o, 384 // s)))
    W = sum(t.shape[1] + 16 for _, t in tiles) + 16
    sheet = Image.new("RGB", (W, max(t.shape[0] for _, t in tiles) + 56), "white")
    d, x = ImageDraw.Draw(sheet), 16
    for name, t in tiles:
        d.text((x, 10), name, fill="black", font=ImageFont.load_default(24))
        sheet.paste(Image.fromarray(t), (x, 44))
        x += t.shape[1] + 16
    sheet.save(a.output)
    print(a.output)


def cmd_mask(a):
    rgb, alpha = load(a.input)
    m = (cutout(rgb, alpha, a.add, a.cut, a.only) > .5).astype(np.uint8)
    z = max(1, round(1400 / max(m.shape)))
    v = enlarge(np.where(m[..., None] > 0, rgb, rgb // 4).astype(np.uint8), z).copy()
    cv2.drawContours(v, cv2.findContours(enlarge(m, z), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0], -1, (0, 255, 0), 2)
    im, (h, w) = Image.fromarray(v), m.shape
    d, step = ImageDraw.Draw(im), 50 if max(h, w) <= 800 else 100
    for t in range(0, max(h, w), step):
        for xy, ok in (((t * z, 2), t < w), ((2, t * z), t < h)):
            if ok:
                d.text(xy, str(t), fill="yellow", font=ImageFont.load_default(16))
    im.save(a.output)
    print(f"{a.output}  (green = cut line, numbers = source pixels, image is {w}x{h})")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=("convert", "sizes", "mask", "fingerprint"))
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--preset", choices=PRESETS, default="default")
    p.add_argument("--size", type=int, help="longest side in art pixels")
    p.add_argument("--colors", type=int)
    p.add_argument("--palette", help="image or hex list to take colours from")
    p.add_argument("--scale", type=int, help="whole-number enlargement")
    p.add_argument("--add", action="append", default=[], help="add a shape to the cutout")
    p.add_argument("--cut", action="append", default=[], help="remove a shape from the cutout")
    p.add_argument("--like", help="pixel art whose line style to copy (image, or a .json from fingerprint)")
    p.add_argument("--feature", action="append", default=[], help="shape of a key feature (sword, helmet) to give a contour")
    p.add_argument("--only", action="append", default=[], help="ignore everything outside this shape")
    for s in ("brightness", "contrast", "saturation"):
        p.add_argument("--" + s, type=int, default=0, help="-100..100, 0 = faithful")
    a = p.parse_args()
    a.size_given = bool(a.size)
    a.size, a.colors = a.size or PRESETS[a.preset][3], a.colors or PRESETS[a.preset][4]
    if not (8 <= a.size <= 512 and (a.colors == 0 or 2 <= a.colors <= 256) and (a.scale is None or 1 <= a.scale <= 64)):
        p.error("--size must be 8-512, --colors 2-256 (or 0 = no limit), --scale 1-64")
    {"convert": cmd_convert, "sizes": cmd_sizes, "mask": cmd_mask, "fingerprint": cmd_fingerprint}[a.command](a)


if __name__ == "__main__":
    main()
