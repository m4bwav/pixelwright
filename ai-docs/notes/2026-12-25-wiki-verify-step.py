"""Draws the picture of the wiki recipe "One step lighter or darker": a king with gold, skin, a red robe and fur, one ramp step
lighter and darker with `swap --step`, by touching colours (the default) and by hue and chroma alone (`--by colour`).
    python ai-docs/notes/2026-12-25-wiki-verify-step.py <folder for the picture>
Run from the repository root; exits 1 when the default sends more than one of the 13 colours into another material."""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(sys.argv[1])
PXW = Path("skills/pixelwright/scripts/pxw.py").resolve()
RAMPS = {"gold": ["7a4c1e", "b8802a", "e8b83c", "fce078"], "skin": ["8e4e3a", "c47e5a", "e8b088"],
         "robe": ["4c1430", "84203c", "b83a40"], "fur": ["8a8494", "bcb6be", "ece6de"]}
RGB = {k: [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in v] for k, v in RAMPS.items()}


def ball(a, name, cy, cx, ry, rx, where=None):
    """A round part in the bands of its ramp, light from the upper left."""
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(float)
    v, u = (y - cy) / ry, (x - cx) / rx
    m = u * u + v * v < 1
    if where is not None:
        m &= where(y, x)
    t = -.5 * v - .45 * u + .7 * np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    k = len(RGB[name])
    i = np.clip(((t + .35) / 1.25 * k).astype(int), 0, k - 1)
    a[m, :3], a[m, 3] = np.array(RGB[name], np.uint8)[i[m]], 255


def king():
    a = np.zeros((48, 40, 4), np.uint8)
    ball(a, "robe", 42, 20, 17, 15, lambda y, x: y < 46)
    ball(a, "fur", 28, 20, 5, 11)
    ball(a, "skin", 19, 20, 9, 8)
    ball(a, "gold", 13, 20, 7, 9, lambda y, x: (y < 14) & (y > 5 + 3 * (np.abs((x - 20 + 40) % 6 - 3) < 1.5)))
    ball(a, "gold", 37, 20, 4, 4)
    for x in (17, 23):
        a[19:21, x] = (40, 22, 30, 255)
    return a


def run(d, *args):
    p = subprocess.run([sys.executable, str(PXW), *map(str, args)], cwd=d, capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


home = {c: k for k, v in RGB.items() for c in v}
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    a = king()
    Image.fromarray(a).save(d / "king.png")
    pics, strays = [a], {}
    for by in ("colour", "touch"):
        for n in (1, -1):
            code, res = run(d, "swap", "king.png", "o.png", "--step", n, "--by", by)
            o = np.array(Image.open(d / "o.png").convert("RGBA"))
            moved = {(tuple(p), tuple(q)) for p, q in zip(a[a[..., 3] > 0][:, :3].tolist(), o[a[..., 3] > 0][:, :3].tolist())}
            strays[by, n] = sorted(f"{home[p]} to {home.get(q, 'eyes')}" for p, q in moved if p in home and home.get(q) != home[p])
            pics.append(o)
    print({f"{k[0]} {k[1]:+d}": v for k, v in strays.items()})
sheet = Image.new("RGB", (5 * 200 + 4 * 8, 240), "white")
for i, p in enumerate(pics):
    im = Image.new("RGBA", (40, 48), (58, 62, 80, 255))
    im.alpha_composite(Image.fromarray(p))
    sheet.paste(im.convert("RGB").resize((200, 240), Image.NEAREST), (i * 208, 0))
sheet.save(OUT / "swap-step.png")
sys.exit(len([s for n in (1, -1) for s in strays["touch", n] if not s.endswith("eyes")]) > 1)
