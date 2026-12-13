"""Measure how a reference pixel art draws its lines, then draw the same kind of lines on another picture.

Lines are stored as offsets from the fill beside them (darker by dL, chroma x ratio, hue turned by a few degrees),
never as colours, so the style carries over to a picture with different colours.
"""
import cv2
import numpy as np
from scipy import ndimage as ndi
from sklearn.cluster import KMeans

CROSS = ndi.generate_binary_structure(2, 1)
EDGES = (.3, .5, .7, .85, 1.1)                 # fill lightness bands the line style is measured in
# Measured on one soft anime pixel art. Used when a reference is too small to measure a band itself.
DEFAULT = [dict(mid=.4, dL=.16, chroma=.82, hue=1), dict(mid=.6, dL=.28, chroma=1.0, hue=0),
           dict(mid=.775, dL=.23, chroma=1.72, hue=-7), dict(mid=.975, dL=.19, chroma=2.69, hue=-19)]
_A = np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376],
               [.0514459929, .1073969566, .6299787005]])
_B = np.array([[.2104542553, 1.9779984951, .0259040371], [.793617785, -2.428592205, .7827717662],
               [-.0040720468, .4505937099, -.808675766]])


def oklab(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return np.cbrt(c @ _A) @ _B


def to_rgb(lab):
    lab = np.array(lab, float)
    for _ in range(12):                         # pull out-of-gamut colours toward grey instead of clipping the hue
        c = ((lab @ np.linalg.inv(_B)) ** 3) @ np.linalg.inv(_A)
        bad = ((c < -.002) | (c > 1.002)).any(-1)
        if not bad.any():
            break
        lab[bad, 1:] *= .9
    c = np.clip(c, 0, 1)
    return (np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype(np.uint8)


def native(rgb):
    """Undo an enlargement: find the cell size from the edge profile, then take each cell's median. -> (image, scale)"""
    f = rgb.astype(np.float32)
    prof = [np.abs(np.diff(f, axis=ax)).sum(2).sum(1 - ax) for ax in (0, 1)]
    ps = np.arange(2, 16, .02)
    score = [np.mean([abs((e * np.exp(2j * np.pi * np.arange(1, len(e) + 1) / p)).sum()) / max(e.sum(), 1e-9)
                      for e in prof]) for p in ps]
    k = int(np.flatnonzero(np.array(score) >= .95 * max(score))[-1]); sc = round(ps[k])   # a grid of 4 also scores at 2: take the largest
    if score[k] < .3 or abs(ps[k] - sc) > .06:          # no clear grid: already native
        return rgb, 1
    o = [max(range(sc), key=lambda s: e[(s - 1) % sc::sc].sum()) for e in prof]
    h, w = (rgb.shape[0] - o[0]) // sc, (rgb.shape[1] - o[1]) // sc
    cells = rgb[o[0]:o[0] + h * sc, o[1]:o[1] + w * sc].reshape(h, sc, w, sc, 3)
    return np.median(cells, axis=(1, 3)).astype(np.uint8), sc


def _quantise(rgb):
    """Lab + a colour id per pixel. Screenshots carry noise, so many-colour input is merged to 96 colours first."""
    lab = oklab(rgb); h, w = lab.shape[:2]
    if len(np.unique(rgb.reshape(-1, 3), axis=0)) > 300:
        km = KMeans(96, n_init=1, random_state=0).fit(lab.reshape(-1, 3))
        return km.cluster_centers_[km.labels_].reshape(lab.shape), km.labels_.reshape(h, w)
    return lab, np.unique(rgb.reshape(-1, 3), axis=0, return_inverse=True)[1].reshape(h, w)


def ridge(L, t=.05):
    """One-pixel-wide lines: darker (or lighter) than both neighbours along an axis."""
    h, w = L.shape; P = np.pad(L, 1, mode="edge"); dark = np.zeros((h, w), bool); light = dark.copy()
    for a, b in (((0, 1), (2, 1)), ((1, 0), (1, 2))):
        A, B = P[a[0]:a[0] + h, a[1]:a[1] + w], P[b[0]:b[0] + h, b[1]:b[1] + w]
        dark |= (L < A - t) & (L < B - t); light |= (L > A + t) & (L > B + t)
    return dark, light


def fingerprint(rgb, fig=None):
    """Numbers describing the lines of a native-size pixel art. `fig` = figure mask; guessed if omitted."""
    lab, ids = _quantise(rgb); L = lab[..., 0]; h, w = L.shape
    dark, light = ridge(L)
    if fig is None:                              # the figure is everything that isn't a big flat background area
        flat = ((np.abs(np.diff(L, axis=0, prepend=L[:1])) < .03) & (np.abs(np.diff(L, axis=1, prepend=L[:, :1])) < .03)
                & ~dark & ~light)
        lb, k = ndi.label(flat)
        big = np.isin(lb, 1 + np.flatnonzero(ndi.sum(flat, lb, range(1, k + 1)) > .04 * h * w)) if k else flat & False
        fig = ~big
    nf = max(int(fig.sum()), 1); near_bg = ndi.binary_dilation(~fig, CROSS)
    # the fill beside each dark line = mean of its 4 neighbours that are not lines
    P = np.pad(lab, ((1, 1), (1, 1), (0, 0)), mode="edge"); Pk = np.pad(~dark, 1)
    s, n = np.zeros_like(lab), np.zeros((h, w))
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        k = Pk[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx]
        s += P[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx] * k[..., None]; n += k
    fill = s / np.maximum(n, 1)[..., None]; has = dark & fig & (n > 0)
    fl = fill[..., 0]; lc = np.hypot(lab[..., 1], lab[..., 2]); fc = np.hypot(fill[..., 1], fill[..., 2])
    hue = (np.degrees(np.arctan2(lab[..., 2], lab[..., 1]) - np.arctan2(fill[..., 2], fill[..., 1])) + 180) % 360 - 180
    bands = []
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        m = has & (fl >= lo) & (fl < hi)
        if m.sum() < 15:
            bands.append(None); continue
        hm = m & (lc > .02) & (fc > .02)
        bands.append(dict(lo=lo, hi=hi, n=int(m.sum()), mid=round(float(np.median(fl[m])), 3),
                          dL=round(float(np.median(fl[m] - L[m])), 3),
                          chroma=round(float(np.median(lc[m] / np.maximum(fc[m], .01))), 3),
                          hue=round(float(np.median(hue[hm])) if hm.any() else 0, 1)))
    sz = []
    for k in np.unique(ids):
        lb, c = ndi.label((ids == k) & ~dark)
        if c: sz += list(np.bincount(lb.ravel())[1:])
    sz = np.array(sz); tot = max(sz.sum(), 1)
    return dict(size=[w, h], fig_share=round(float(fig.mean()), 3),
                dark_cov=round(float(dark.mean()), 4), light_cov=round(float(light.mean()), 4),
                dark_cov_fig=round(float((dark & fig).sum() / nf), 4), light_cov_fig=round(float((light & fig).sum() / nf), 4),
                inner_share=round(float((dark & fig & ~near_bg).sum() / max((dark & fig).sum(), 1)), 3),
                thick2x2=int(ndi.binary_erosion(dark, np.ones((2, 2))).sum()),
                near_black=round(float((L[has] < .2).mean()) if has.any() else 0, 3),
                dark_fill_line=round(float((has & (fl < .3)).sum() / max(((L < .3) & fig).sum(), 1)), 4),
                cluster20=round(float(sz[sz >= 20].sum() / tot), 3), cluster60=round(float(sz[sz >= 60].sum() / tot), 3),
                bands=bands)


def line_style(L, bands):
    """(darker by, chroma ratio, hue turn in degrees) for fills of lightness L, interpolated between bands."""
    mid = [b["mid"] for b in bands]
    return tuple(np.interp(L, mid, [b[k] for b in bands]) for k in ("dL", "chroma", "hue"))


def line_colour(lab, dL, cr, hue, floor=.04):
    C = np.hypot(lab[..., 1], lab[..., 2]); a = np.arctan2(lab[..., 2], lab[..., 1])
    a = a + np.radians(np.where(C > .02, hue, 0)); C = np.clip(C * cr, 0, .25)
    return np.stack([np.maximum(lab[..., 0] - dL, floor), C * np.cos(a), C * np.sin(a)], -1)


def _shift(a, dy, dx):
    """out[y, x] = a[y + dy, x + dx], False outside."""
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    out[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)] = a[max(0, dy):h - max(0, -dy) or None,
                                                                    max(0, dx):w - max(0, -dx) or None]
    return out


def _light(L, on):
    """Direction (x, y) pointing toward the lit side: the brightness slope across the figure."""
    y, x = np.nonzero(on)
    if len(y) < 50:
        return -.7, -.7
    Ls = cv2.GaussianBlur(L.astype(np.float32), (0, 0), 3)
    g = np.linalg.lstsq(np.c_[x, y, np.ones(len(x))][::5], Ls[y, x][::5], rcond=None)[0][:2]
    n = np.hypot(*g)
    return (g[0] / n, g[1] / n) if n > 1e-4 else (-.7, -.7)


def _cut(d, ok, idx, target, floor):
    """Highest contrast cut-off that still gives about `target` line pixels."""
    if not ok.any():
        return np.inf
    for t in np.linspace(d[ok].max(), floor, 60):
        if len(np.unique(idx[ok & (d >= t)])) >= target:
            return t
    return floor


def _prune(m):
    """Pixel-perfect lines: drop an L-corner pixel (two perpendicular neighbours that touch diagonally anyway)."""
    m = m.copy()
    for y, x in np.argwhere(m):
        v = int(m[y - 1, x] if y else 0) + int(m[y + 1, x] if y + 1 < m.shape[0] else 0)
        hz = int(m[y, x - 1] if x else 0) + int(m[y, x + 1] if x + 1 < m.shape[1] else 0)
        if v == 1 and hz == 1:
            m[y, x] = False
    return m


def stylize(rgb, on, like, feats=(), bg=None, ring=True, light=None):
    """Draw lines like the reference's on a finished pixel image. `on` = figure mask, `feats` = masks of key features.

    Four kinds of line, all coloured from the fill beside them:
    inner lines (a darker, more saturated shade between regions), light rim lines on dark areas (which cannot take a
    visible dark line), feature contours (rim where the edge faces the light, dark elsewhere) and the outer outline.
    """
    h, w = on.shape; rgb = rgb.copy(); lab = oklab(rgb); L = lab[..., 0]
    bands = [b for b in like["bands"] if b]
    if len(bands) < 2:
        bands = DEFAULT
    ids = np.unique(rgb.reshape(-1, 3), axis=0, return_inverse=True)[1].reshape(h, w)
    lx, ly = light or _light(L, on)
    P, Q = [], []
    for dy, dx in ((0, 1), (1, 0)):                       # every 4-neighbour pair of different colours, both in the figure
        m = (ids[:h - dy, :w - dx] != ids[dy:, dx:]) & on[:h - dy, :w - dx] & on[dy:, dx:]
        y, x = np.nonzero(m); y2, x2 = y + dy, x + dx; sw = L[y, x] < L[y2, x2]
        P.append(np.where(sw, y2, y) * w + np.where(sw, x2, x)); Q.append(np.where(sw, y, y2) * w + np.where(sw, x, x2))
    p, q = np.concatenate(P), np.concatenate(Q)           # p = lighter side of each boundary, q = darker side
    lf = lab.reshape(-1, 3); lp, lq = lf[p], lf[q]
    f = (lp + lq) / 2; d = np.linalg.norm(lp - lq, axis=1)
    lit = (((q // w) - (p // w)) * ly + ((q % w) - (p % w)) * lx) < 0       # the lighter side faces the light
    dl, cr, hu = line_style(f[:, 0], bands); col = line_colour(f, dl, cr, hu)
    n_on = int(on.sum()); colour = np.zeros((h * w, 3)); mask = np.zeros(h * w, bool)

    # 1. inner lines: only where the fill is light enough for a darker line to show, and only if it is darker than both sides
    ok = (f[:, 0] >= .38) & (col[:, 0] < np.minimum(lp[:, 0], lq[:, 0]) - .02)
    sel = ok & (d >= _cut(d, ok, p, like["dark_cov_fig"] * like["inner_share"] * n_on, .03))
    inner = _prune(np.bincount(p[sel], minlength=h * w).reshape(h, w) > 0).ravel()
    o = np.argsort(d[sel]); colour[p[sel][o]] = col[sel][o]; mask |= inner

    # 2. rim lines: dark areas get a lighter edge on the lit side instead of a dark line
    rim = lp.copy(); rim[:, 0] = np.minimum(lp[:, 0] + .12, .5); rim[:, 1:] *= 1.1
    ok = (f[:, 0] < .38) & lit & ~mask[p]
    sel = ok & (d >= _cut(d, ok, p, like["light_cov_fig"] * n_on, .02))
    rm = _prune(np.bincount(p[sel], minlength=h * w).reshape(h, w) > 0).ravel() & ~mask
    o = np.argsort(d[sel]); colour[p[sel][o]] = rim[sel][o]; mask |= rm

    # 3. feature contours: a lighter rim where the edge faces the light, a dark contour elsewhere
    for F in feats:
        F = F & on
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            e = (F & _shift(on & ~F, dy, dx)).ravel()
            if not e.any():
                continue
            facing = (dx * lx + dy * ly) > 0
            c = lf[e].copy()
            c[:, 0] = np.minimum(c[:, 0] + .14, .6) if facing else np.maximum(c[:, 0] - .10, .03)
            if facing:
                c[:, 1:] *= 1.1
            colour[e] = c; mask |= e

    # 4. outer outline: darker than both the figure's edge and what lies behind it
    rg = np.zeros((h, w), bool)
    if ring and not on.all():
        rg = ndi.binary_dilation(on, CROSS) & ~on
        s, n = np.zeros((h, w, 3)), np.zeros((h, w))
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            k = _shift(on, dy, dx); s += _shift(lab, dy, dx) * k[..., None]; n += k
        fl = s / np.maximum(n, 1)[..., None]
        base = fl.copy(); base[..., 0] = np.minimum(fl[..., 0], oklab(bg)[..., 0] if bg is not None else .5)
        a, b, c = line_style(fl[..., 0], bands)
        rc = line_colour(base, a, b, c, floor=.05)
        colour[rg.ravel()] = rc[rg]; mask |= rg.ravel()

    # keep the palette honest: line colours collapse to at most 12 shades
    cl = colour[mask]; k = min(12, len(np.unique(cl.round(3), axis=0)))
    if k:
        km = KMeans(k, n_init=3, random_state=0).fit(cl); colour[mask] = km.cluster_centers_[km.labels_]
        flat = rgb.reshape(-1, 3); flat[mask] = to_rgb(colour[mask]); rgb = flat.reshape(h, w, 3)
    return rgb, dict(ring=rg, lines=mask.reshape(h, w), light=(lx, ly), colours=k)


def compare(ref, out):
    """Pass/fail table of the output's fingerprint against the reference's. Tolerances are starting points."""
    rows = [("dark lines, share of figure", ref["dark_cov_fig"], out["dark_cov_fig"], abs(ref["dark_cov_fig"] - out["dark_cov_fig"]) <= .015),
            ("light lines, share of figure", ref["light_cov_fig"], out["light_cov_fig"], abs(ref["light_cov_fig"] - out["light_cov_fig"]) <= .01),
            ("2x2 blocks in lines (want 0)", 0, out["thick2x2"], out["thick2x2"] == 0),
            ("inner share of lines (want >=0.7)", ref["inner_share"], out["inner_share"], out["inner_share"] >= .7),
            ("near-black lines (want <5%)", ref["near_black"], out["near_black"], out["near_black"] < .05),
            ("dark fills with a dark line (want <5%)", ref["dark_fill_line"], out["dark_fill_line"], out["dark_fill_line"] < .05),
            ("pixels in clusters of 20+", ref["cluster20"], out["cluster20"], abs(ref["cluster20"] - out["cluster20"]) <= .10)]
    for r, o in zip(ref["bands"], out["bands"]):
        if r and o:
            rows.append((f"line darker by, fill L {r['lo']}-{r['hi']}", r["dL"], o["dL"], abs(r["dL"] - o["dL"]) <= .08))
    return rows, all(r[3] for r in rows)


def line_map(rgb, scale=6):
    """The picture dimmed, with its one-pixel lines at full brightness: a quick way to see the linework."""
    lab, _ = _quantise(rgb); dark, light = ridge(lab[..., 0])
    big = np.repeat(np.repeat(rgb, scale, 0), scale, 1)
    m = np.repeat(np.repeat(dark | light, scale, 0), scale, 1)
    return np.where(m[..., None], big, big // 3).astype(np.uint8)
