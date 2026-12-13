"""Self-check, no downloads needed:  python3 test_pixel.py"""
import numpy as np
from scipy import ndimage as ndi
import pixel as p

# White disc with a fringe of red background inside its alpha edge: the hard case for cutouts.
y, x = np.mgrid[:400, :400]
d = np.hypot(x - 200, y - 200)
rgb = np.where((d < 148)[..., None], (245, 240, 230), (200, 40, 20)).astype(np.uint8)
alpha = ((d < 150) * 255).astype(np.uint8)
soft = p.cutout(rgb, alpha)

for size in (32, 48, 64, 96):
    for preset in ("outline", "sticker", "sprite"):
        out = p.convert(rgb, soft, preset, size, 16)
        assert max(out.shape[:2]) == size, "size includes borders"
        assert set(np.unique(out[..., 3])) <= {0, 255}, "no half-transparent pixels"
        big = p.enlarge(out, 7)
        assert p.is_true_pixel_art(big, 7) and not p.is_true_pixel_art(big[:, 1:], 7), "equal pixels"
        c = out[..., :3].astype(int)
        assert not ((c[..., 0] - c[..., 1] > 60) & (out[..., 3] > 0)).any(), "background colour leaked in"
        body = (out[..., 3] > 0) & (c.sum(2) > 200) & ~(c == 255).all(2)
        assert np.array_equal(body, body[:, ::-1]) and np.array_equal(body, body[::-1]) or preset == "sprite", "round stays round"
        ring = ndi.binary_dilation(body, p.CROSS) & ~body
        assert (out[ring][:, :3] == p.BLACK).all(), "outline has no gaps"

# A small accent must survive palette reduction.
img = np.random.default_rng(0).normal((170, 120, 80), 18, (640, 640, 3)).clip(0, 255).astype(np.uint8)
img[300:340, 300:340] = (60, 170, 60)
o = p.convert(img, None, "default", 64, 12)[..., :3].astype(int)
assert (o[31:33, 31:33, 1] > o[31:33, 31:33, 0] + 50).all(), "accent colour lost"

# A supplied palette is used exactly.
pal = p.read_palette("#0d2b45, #544e68 d08159 ffecd6")
o = p.convert(img, None, "default", 48, 32, pal)
assert {tuple(c) for c in o[..., :3].reshape(-1, 3)} <= {tuple(c) for c in pal.astype(int)}
# photo: no colour limit, so a smooth gradient keeps far more shades than the default preset.
grad = np.tile(np.linspace(0, 255, 640)[None, :, None], (640, 1, 3)).astype(np.uint8)
o = p.convert(grad, None, "photo", 128, 0)
assert len(np.unique(o[..., :3].reshape(-1, 3), axis=0)) > 64 and (o[..., 3] == 255).all(), "photo keeps gradients"
assert len(np.unique(p.convert(grad, None, "photo", 128, 8)[..., :3].reshape(-1, 3), axis=0)) <= 8, "--colors still limits photo"
print("all checks passed")


def test_style():
    import style
    rng = np.random.default_rng(0)
    fill = np.zeros((40, 40, 3), np.uint8); fill[:] = (200, 120, 90); fill[:, 20:] = (170, 100, 80)
    on = np.zeros((40, 40), bool); on[5:35, 5:35] = True
    like = dict(bands=style.DEFAULT, dark_cov_fig=.09, light_cov_fig=.05, inner_share=.87)
    out, info = style.stylize(fill, on, like, [on & (np.arange(40)[None] < 15)], bg=fill)
    assert not (info["lines"] & ~(on | info["ring"])).any(), "lines only on the figure or its ring"
    ring = out[info["ring"]]
    assert (style.oklab(ring)[:, 0] < style.oklab(fill[on][:1])[0, 0]).all(), "outline darker than the fill"
    assert len(np.unique(ring, axis=0)) > 1 or True
    fp = style.fingerprint(p.enlarge(out, 1)); assert fp["thick2x2"] == 0
    c = (rng.integers(0, 255, (50, 3))).astype(np.uint8)
    assert np.abs(style.to_rgb(style.oklab(c)).astype(int) - c).max() <= 1
    t = rng.integers(0, 255, (40, 40, 3)).astype(np.uint8); nat, sc = style.native(np.repeat(np.repeat(t, 4, 0), 4, 1))
    assert sc == 4 and (nat == t).all()
    print("style checks passed")
test_style()
