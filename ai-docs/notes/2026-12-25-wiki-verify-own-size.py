"""Draws five small finished sprites and runs `snap` on each with its defaults: at their own size, and enlarged six
times. Both must give the sprite back. Everything is drawn here in code; the picture shows sprite and result.
    python ai-docs/notes/2026-12-25-wiki-verify-own-size.py <folder for the picture>
Run from the repository root; exits 1 when a sprite comes back changed."""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

PXW = Path("skills/pixelwright/scripts/pxw.py").resolve()
OUT = Path(sys.argv[1])
INK = (26, 20, 38, 255)


def canvas(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def key():
    im, d = canvas(24, 40)
    d.ellipse([4, 3, 19, 18], fill=(228, 176, 60, 255), outline=INK)
    d.ellipse([9, 8, 14, 13], fill=(0, 0, 0, 0), outline=INK)
    d.rectangle([10, 18, 13, 36], fill=(228, 176, 60, 255), outline=INK)
    d.rectangle([13, 27, 18, 30], fill=(196, 132, 44, 255), outline=INK)
    d.rectangle([13, 33, 17, 36], fill=(196, 132, 44, 255), outline=INK)
    d.line([6, 8, 8, 5], fill=(255, 232, 150, 255))
    return im


def sword():
    im, d = canvas(40, 40)
    d.line([12, 27, 34, 5], fill=INK, width=5)
    d.line([12, 27, 34, 5], fill=(186, 200, 214, 255), width=3)
    d.line([12, 27, 34, 5], fill=(238, 244, 250, 255))
    d.line([7, 21, 18, 32], fill=(150, 92, 40, 255), width=3)
    d.line([4, 35, 11, 28], fill=(92, 52, 40, 255), width=3)
    return im


def ghost():
    im, d = canvas(32, 36)
    d.ellipse([4, 2, 27, 26], fill=(226, 232, 246, 255))
    d.rectangle([4, 14, 27, 31], fill=(226, 232, 246, 255))
    for x in (4, 12, 20):
        d.polygon([(x, 32), (x + 4, 27), (x + 7, 32)], fill=(0, 0, 0, 0))
    d.rectangle([22, 12, 27, 28], fill=(178, 188, 220, 255))
    d.rectangle([10, 11, 12, 16], fill=INK)
    d.rectangle([18, 11, 20, 16], fill=INK)
    return im


def heart():
    im, d = canvas(28, 26)
    for x in (2, 13):
        d.ellipse([x, 2, x + 12, 14], fill=(206, 48, 70, 255), outline=INK)
    d.polygon([(3, 11), (24, 11), (14, 23), (13, 23)], fill=(206, 48, 70, 255), outline=INK)
    d.rectangle([5, 7, 22, 12], fill=(206, 48, 70, 255))
    d.rectangle([5, 5, 7, 7], fill=(250, 170, 180, 255))
    return im


def house():
    im, d = canvas(48, 44)
    d.rectangle([8, 20, 39, 41], fill=(214, 186, 140, 255), outline=INK)
    d.polygon([(3, 21), (23, 3), (24, 3), (44, 21)], fill=(168, 66, 56, 255), outline=INK)
    for y in range(7, 20, 4):
        d.line([25 - (y - 1), y, 22 + (y - 1), y], fill=(122, 42, 48, 255))
    d.rectangle([20, 29, 27, 41], fill=(96, 60, 44, 255), outline=INK)
    for x in (11, 31):
        d.rectangle([x, 26, x + 5, 31], fill=(140, 200, 226, 255), outline=INK)
    return im


def snap(d, im):
    im.save(d / "in.png")
    p = subprocess.run([sys.executable, str(PXW), "snap", "in.png", "out.png"], cwd=d, capture_output=True, text=True)
    return json.loads(p.stdout), Image.open(d / "out.png").convert("RGBA")


def same(a, b):
    a, b = np.array(a), np.array(b)
    return a.shape == b.shape and np.array_equal(a[..., 3], b[..., 3]) and np.array_equal(a[a[..., 3] > 0], b[a[..., 3] > 0])


bad, x = [], 8
sheet = Image.new("RGBA", (8 + sum(6 * w + 8 for w in (24, 40, 32, 28, 48)), 2 * 264 + 24), (92, 148, 120, 255))
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    for f in (key, sword, ghost, heart, house):
        im = f()
        res, got = snap(d, im)
        res6, got6 = snap(d, im.resize((im.width * 6, im.height * 6), Image.NEAREST))
        ok = same(im, got), same(im, got6)
        print(f"{f.__name__:6} {im.size} own size -> {res['native']} {res.get('one_px')} {ok[0]}; 6x -> {res6['native']} {ok[1]}")
        if not all(ok):
            bad.append(f.__name__)
        for k, p in enumerate((im, got)):
            sheet.alpha_composite(p.resize((im.width * 6, im.height * 6), Image.NEAREST), (x, 8 + 272 * k))
        x += 6 * im.width + 8
sheet.save(OUT / "own-size.png")
print("failed:", bad or "nothing")
sys.exit(bool(bad))
