"""Draws two wiki pictures: a cut-out with a white rim two pixels wide before and after `halo --fix`, and a ground with
flowers that an edit model added, whose tile comes back slightly off everywhere, before and after `tilevary --keep-colours`.
    python ai-docs/notes/2026-12-25-wiki-verify-rim-feature.py <folder for the pictures> [other pxw.py]
Run from the repository root; exits 1 when the rim is not gone, the lantern is hurt or the tile takes more than the flower."""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1])
PXW = Path(sys.argv[2] if len(sys.argv) > 2 else "skills/pixelwright/scripts/pxw.py").resolve()


def lantern():
    im = Image.new("RGBA", (40, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([17, 6, 22, 11], fill=(96, 74, 52))
    d.polygon([(10, 16), (15, 11), (24, 11), (29, 16)], fill=(126, 92, 58))
    d.rectangle([11, 17, 28, 36], fill=(244, 184, 72))
    d.rectangle([15, 21, 24, 33], fill=(255, 226, 138))
    for x in (11, 27):
        d.rectangle([x, 17, x + 1, 36], fill=(96, 74, 52))
    d.rectangle([8, 37, 31, 41], fill=(126, 92, 58))
    return np.array(im)


def white_rim(a):
    """Two pixels around it, each the colour beside it mixed half and half with white: a cut that was too generous."""
    a, known = a.copy(), a[..., 3] > 0
    col = a[..., :3].astype(float)
    for _ in range(2):
        near, n = np.zeros_like(col), np.zeros(known.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            m = np.roll(known, (dy, dx), (0, 1))
            near, n = near + np.roll(col, (dy, dx), (0, 1)) * m[..., None], n + m
        new = (n > 0) & ~known
        col[new], known = near[new] / n[new][:, None], known | new
        a[new, :3], a[new, 3] = np.round(col[new] / 2 + 127), 255
    return a


def meadow():
    r, a = np.random.default_rng(12), np.full((32, 32, 4), 255, np.uint8)
    a[..., :3] = (86, 140, 72)
    for _ in range(70):
        y, x = r.integers(0, 32, 2)
        a[np.arange(y, y + 3) % 32, x, :3] = ((104, 160, 80), (68, 116, 66))[int(r.integers(2))]
    return a


def edited(a):
    """What an edit model hands back: the flower, and every ground colour a little off."""
    r, b = np.random.default_rng(5), a.astype(int)
    for c, d in (((86, 140, 72), (8, 3, -5)), ((104, 160, 80), (6, -4, 9)), ((68, 116, 66), (-3, 7, 6))):
        m = (a[..., :3] == c).all(-1)
        b[m, :3] = np.array(c) + d + r.integers(-2, 3, (int(m.sum()), 3))
    for y, x, c in ((13, 15, 0), (14, 14, 0), (14, 16, 0), (15, 15, 0), (14, 15, 1), (16, 15, 2), (17, 15, 2), (17, 16, 2)):
        b[y, x, :3] = ((236, 238, 246), (246, 200, 70), (40, 92, 48))[c]
    return np.clip(b, 0, 255).astype(np.uint8)


def run(d, *args):
    p = subprocess.run([sys.executable, str(PXW), *map(str, args)], cwd=d, capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


def on(a, bg, z):
    im = Image.new("RGBA", (a.shape[1], a.shape[0]), bg)
    im.alpha_composite(Image.fromarray(a))
    return im.resize((im.width * z, im.height * z), Image.NEAREST).convert("RGB")


def side_by_side(pics, name):
    sheet = Image.new("RGB", (sum(p.width for p in pics) + 12 * (len(pics) - 1), pics[0].height), "white")
    x = 0
    for p in pics:
        sheet.paste(p, (x, 0))
        x += p.width + 12
    sheet.save(OUT / name)


bad = 0
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    clean = lantern()
    rim = white_rim(clean)
    Image.fromarray(rim).save(d / "lantern.png")
    code, res = run(d, "halo", "lantern.png", "--fix", "clean.png")
    got = np.array(Image.open(d / "clean.png").convert("RGBA"))
    extra, lost = int(((got[..., 3] > 0) & (clean[..., 3] == 0)).sum()), int(((got[..., 3] == 0) & (clean[..., 3] > 0)).sum())
    print("halo", code, {k: res.get(k) for k in ("halo", "share", "rim_px", "halo_px", "share_after")}, "left of the rim", extra,
          "of", int((rim[..., 3] > 0).sum() - (clean[..., 3] > 0).sum()), "lost of the lantern", lost)
    bad += extra + lost > 12
    side_by_side([on(a, (30, 32, 54, 255), 6) for a in (rim, got)], "halo-two-px.png")
    g = meadow()
    Image.fromarray(g).save(d / "meadow.png")
    Image.fromarray(edited(g)).save(d / "flower.png")
    code, res = run(d, "tilevary", "meadow.png", "family", "--from", "flower.png", "--keep-colours")
    v = np.array(Image.open(d / "family/meadow_v1.png").convert("RGBA"))
    print("tilevary", code, res["family"]["tiles"], "pixels taken", int((v != g).any(-1).sum()), "of", int((edited(g) != g).any(-1).sum()))
    bad += int((v != g).any(-1).sum()) != 8

    def ground(f):
        rows = [[f if (x, y) in ((1, 0), (3, 2), (0, 2)) else g for x in range(4)] for y in range(3)]
        return on(np.concatenate([np.concatenate(r, 1) for r in rows]), (0, 0, 0, 255), 3)
    side_by_side([ground(edited(g)), ground(v)], "tile-feature.png")
sys.exit(bad > 0)
