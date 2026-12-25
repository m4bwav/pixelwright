"""Draws the picture of the wiki recipe "Hexagon tiles": a paving and a floor of boards, cut straight into a hexagon and laid
(left), and the tile that `hextile` makes from the same texture (right).
    python ai-docs/notes/2026-12-25-wiki-verify-hextile.py <folder for the picture>
Run from the repository root; exits 1 when the straight cut of the paving is not called a seam, or a tile of `hextile` is, or the ground has a hole."""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(sys.argv[1])
PXW = Path("skills/pixelwright/scripts/pxw.py").resolve()


def paving(n=96, seed=4):
    """Stones around scattered centres, dark joints, a lit upper edge."""
    r = np.random.default_rng(seed)
    gy, gx = np.mgrid[0:n + 16:9, 0:n + 16:9]
    c = np.stack([gy.ravel(), gx.ravel()], 1) + r.integers(-3, 4, (gy.size, 2)) - 8
    y, x = np.mgrid[0:n, 0:n]
    d = np.hypot(y[..., None] - c[:, 0], x[..., None] - c[:, 1])
    near, two = d.argmin(-1), np.sort(d, -1)[..., :2]
    tone = np.array([(126, 124, 134), (140, 138, 146), (112, 112, 126)])[r.integers(0, 3, len(c))]
    a = np.full((n, n, 4), 255, np.uint8)
    a[..., :3] = tone[near]
    joint = two[..., 1] - two[..., 0] < 1.3
    a[joint, :3] = (66, 64, 82)
    a[~joint & np.roll(joint, 1, 0), :3] = (170, 168, 172)
    return a


def floor(n=96, seed=2):
    """Floorboards 12 px wide with grain, nails and joints at odd places."""
    r, a = np.random.default_rng(seed), np.full((n, n, 4), 255, np.uint8)
    for j in range(0, n, 12):
        x = -int(r.integers(0, 24))
        while x < n:
            w, k = int(r.integers(22, 40)), int(r.integers(0, 3))
            lo, hi = max(x, 0), min(x + w, n)
            if hi > lo:
                a[j:j + 12, lo:hi, :3] = ((172, 116, 70), (158, 104, 62), (184, 128, 78))[k]
                a[j, lo:hi, :3] = (206, 152, 98)
                for gy, gx, gw in zip(r.integers(3, 10, 3), r.integers(lo, hi, 3), r.integers(4, 10, 3)):
                    a[j + gy, gx:min(gx + gw, hi), :3] = (140, 88, 52)
                a[j:j + 12, hi - 1, :3] = (92, 56, 38)
            x += w
        a[j + 11, :, :3] = (92, 56, 38)
    return a


def run(d, *args):
    p = subprocess.run([sys.executable, str(PXW), *map(str, args)], cwd=d, capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


bad, rows = 0, []
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    for name, a, more in (("paving", paving(), []), ("floor", floor(), [])):
        Image.fromarray(a).save(d / f"{name}.png")
        code, res = run(d, "hextile", f"{name}.png", "hex.png", "--map", "after.png", *more)
        hexagon = np.array(Image.open(d / "hex.png").convert("RGBA"))
        cut = a[:32, :32].copy()
        cut[hexagon[..., 3] == 0] = 0
        Image.fromarray(cut).save(d / "cut.png")
        was, old = run(d, "hextile", "cut.png", "--check", "--map", "before.png", *more)
        print(name, "| cut straight:", was, old["seams"], "| hextile:", code, res["seams"], res["size"], "next", res["next_tile"])
        bad += (name == "paving" and was != 1) or code != 0 or bool(res["seams"])
        row = []
        for f in ("before.png", "after.png"):
            m = np.array(Image.open(d / f).convert("RGBA"))
            y, x = m.shape[0] // 2 - 40, m.shape[1] // 2 - 60
            m = m[y:y + 80, x:x + 120]
            bad += int((m[..., 3] < 255).sum()) > 0
            row.append(Image.fromarray(m[..., :3]).resize((480, 320), Image.NEAREST))
        rows.append(row)
sheet = Image.new("RGB", (480 * 2 + 12, 320 * 2 + 12), "white")
for j, row in enumerate(rows):
    for i, p in enumerate(row):
        sheet.paste(p, (i * 492, j * 332))
sheet.save(OUT / "hextile.png")
sys.exit(bad > 0)
