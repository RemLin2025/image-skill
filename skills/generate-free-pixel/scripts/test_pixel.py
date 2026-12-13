"""Self-check, no downloads needed:  python3 test_pixel.py"""
import tempfile
from pathlib import Path
from PIL import Image
import pixel as p

ART = """# a heart
palette
. transparent
K #1b1b2f
r #c8323c
w #ffffff
grid
.KK.
KrwK
KrrK
.KrK
..K.
"""

rows, pal = p.parse(ART, "odd")
assert rows[0] == ".KK.KK." and all(len(r) == 7 for r in rows), "odd mirror shares the centre column"
assert p.parse(ART, "even")[0][1] == "KrwKKwrK", "even mirror copies every column"

with tempfile.TemporaryDirectory() as d:
    art = Path(d, "heart.txt"); art.write_text(ART)
    im, k, notes = p.render(art, Path(d, "heart.png"), mirror="odd")
    one = Image.open(Path(d, "heart.1x.png")); big = Image.open(Path(d, "heart.png"))
    assert one.size == (7, 5) and big.size == (7 * k, 5 * k), "true size plus whole-number upscale"
    assert big.getpixel((k * 1 + k // 2, k * 1 + k // 2)) == (200, 50, 60, 255), "nearest-neighbour, no blending"
    assert big.getpixel((0, 0))[3] == 0, "transparent stays transparent"
    assert any("isolated" in n and "(2, 1)" in n for n in notes), "lone highlight is reported"
    p.proof([art], Path(d, "proof.png"), "odd")
    assert Image.open(Path(d, "proof.png")).width > 7 * 8, "proof sheet is written"

for bad, msg in [(ART.replace("KrrK", "KrrrK"), "width"), (ART.replace("KrrK", "KrzK"), "not in palette"),
                 (ART.replace("KrrK", "Kr K"), "spaces"), (ART.replace("r #c8323c", "r red"), "bad colour")]:
    try:
        p.parse(bad); raise AssertionError(f"accepted bad input ({msg})")
    except ValueError as e:
        assert msg in str(e), e

print("all checks passed")
