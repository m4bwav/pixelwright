"""Draws the picture of the wiki recipe "A grid that bends": two sprites enlarged along lines that wave and drift, and what
`snap` makes of them.
    python ai-docs/notes/2026-12-25-wiki-verify-bent.py <folder for the picture> [other pxw.py]
Run from the repository root; exits 1 when fewer than 7 of the 8 enlargements come back at the right size."""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1])
PXW = Path(sys.argv[2] if len(sys.argv) > 2 else "skills/pixelwright/scripts/pxw.py").resolve()
INK = (30, 24, 44)


def lighthouse():
    im = Image.new("RGB", (44, 52), (118, 178, 214))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 42, 43, 51], fill=(40, 92, 140))
    for x in range(1, 44, 7):
        d.line([x, 45 + x % 3, x + 3, 45 + x % 3], fill=(150, 200, 226))
    d.polygon([(8, 45), (14, 39), (32, 39), (38, 45)], fill=(104, 96, 100), outline=INK)
    d.polygon([(16, 39), (18, 15), (27, 15), (29, 39)], fill=(238, 232, 220), outline=INK)
    for y in (18, 26, 34):
        d.rectangle([18, y, 27, y + 3], fill=(200, 60, 58))
    d.rectangle([18, 9, 27, 14], fill=(250, 214, 96), outline=INK)
    d.polygon([(16, 9), (22, 3), (23, 3), (29, 9)], fill=(150, 44, 52), outline=INK)
    d.rectangle([21, 35, 24, 39], fill=INK)
    d.ellipse([33, 6, 40, 10], fill=(244, 248, 250))
    return im


def fish():
    im = Image.new("RGB", (52, 38), (28, 74, 112))
    d = ImageDraw.Draw(im)
    d.polygon([(34, 18), (46, 9), (43, 18), (46, 28)], fill=(228, 120, 44), outline=INK)
    d.ellipse([7, 8, 37, 29], fill=(244, 156, 60), outline=INK)
    for x in (17, 26):
        d.rectangle([x, 9, x + 3, 28], fill=(250, 240, 224))
    d.ellipse([10, 14, 14, 18], fill=(255, 255, 255), outline=INK)
    d.point((12, 16), INK)
    d.polygon([(19, 8), (24, 3), (30, 9)], fill=(228, 120, 44), outline=INK)
    for x, y in ((3, 6), (5, 3), (48, 33), (4, 31), (41, 4)):
        d.rectangle([x, y, x + 1, y + 1], fill=(126, 184, 214))
    return im


def bend(im, scale, wave, drift, seed):
    """Enlarged with cells that grow and shrink, on lines that wave by a few px."""
    a, r = np.array(im), np.random.default_rng(seed)
    h, w = a.shape[:2]

    def edges(n):
        size = 1 + drift * np.sin(2 * np.pi * np.arange(n) / n + r.uniform(0, 6))
        return np.concatenate([[0], np.cumsum(size)]) * n * scale / size.sum()
    y, x = np.mgrid[0:round(h * scale), 0:round(w * scale)] + 0.5
    u = x + wave * np.sin(2 * np.pi * 2 * y / y.max() + r.uniform(0, 6))
    v = y + wave * np.sin(2 * np.pi * 2 * x / x.max() + r.uniform(0, 6))
    cell = lambda t, e, n: np.clip(np.searchsorted(e, t, "right") - 1, 0, n - 1)
    return Image.fromarray(a[cell(v, edges(h), h), cell(u, edges(w), w)])


good, x, sheet = 0, 8, Image.new("RGB", (2 * (52 * 7 + 12) + 8, 2 * 52 * 7 + 24), "white")
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    for f in (lighthouse, fish):
        im, row = f(), []
        for k, (scale, wave, drift) in enumerate(((7, 3, 0.06), (4.6, 2, 0), (5.5, 2.5, 0.02), (9, 4, 0.03))):
            big = bend(im, scale, wave, drift, k)
            big.save(d / "in.png")
            p = subprocess.run([sys.executable, str(PXW), "snap", "in.png", "out.png"], cwd=d, capture_output=True, text=True)
            res = json.loads(p.stdout)
            row.append((res["native"], res["pitch_source"]))
            good += res["native"] == list(im.size)
            if k == 0:
                sheet.paste(big, (x, 8))
                got = Image.open(d / "out.png").convert("RGB")
                sheet.paste(got.resize((got.width * 7, got.height * 7), Image.NEAREST), (x, 16 + 52 * 7))
        x += 52 * 7 + 12
        print(f"{f.__name__:10} {list(im.size)} -> {row}")
sheet.save(OUT / "snap-bent.png")
print("right size:", good, "of 8")
sys.exit(good < 7)
