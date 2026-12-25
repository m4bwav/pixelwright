"""Hexagon tiles: does the outline cover the plane once, and how visible is the ground's repeat?

    python ai-docs/notes/2026-12-25-hextile-bench.py [PXW.py]

outline  share of a field covered by no tile and by more than one, for a polygon drawn with Pillow and for `hex_mask`
ground   six drawn textures, 20 seeds each, 32 x 32 tiles from a 64 px window (not repeating) and from a 32 px tile that
         repeats as a square: 4 x 4 patches on the laid
         ground that the texture does not have, and how often the seam check speaks up; for a tile cut straight out,
         for joins crossed with a dither pattern as `tile` does, and for `hex_ground`
Prints one JSON object."""
import collections, importlib.util, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


here = Path(__file__).resolve().parent
pxw = load(sys.argv[1] if len(sys.argv) > 1 else here.parents[1] / "skills/pixelwright/scripts/pxw.py", "pxw")
texture = load(here / "2026-12-25-leftovers-bench.py", "leftovers").texture


def polygon(w, h):
    im = Image.new("1", (w, h))
    ImageDraw.Draw(im).polygon([(w / 2, 0), (w - 1, h / 4), (w - 1, h * 3 / 4), (w / 2, h - 1), (0, h * 3 / 4), (0, h / 4)], fill=1)
    return np.array(im)


def cover(m):
    h, w = m.shape
    times = np.zeros((h * 9, w * 9), int)
    for r in range(12):
        for c in range(9):
            y, x = r * h * 3 // 4, c * w + (r % 2) * (w // 2) - w
            if x >= 0 and y + h <= h * 9 and x + w <= w * 9:
                times[y:y + h, x:x + w] += m
    f = times[2 * h:6 * h, 2 * w:6 * w]
    return [round(100 * float((f == 0).mean()), 2), round(100 * float((f > 1).mean()), 2)]


def dithered(src, w, h, band):
    step = h * 3 // 4
    src = np.tile(src, (2, 2, 1))[:step + band, :w + band]
    thr = np.tile((np.array(pxw.BAYER[4], float) + 0.5) / 16, (step, w))
    fade = 1 - (np.arange(band) + 0.5) / band
    g = src[:, :w].copy()
    g[:, :band] = np.where((fade[None] > thr[:step + band, :band])[..., None], src[:, w:], src[:, :band])
    under = np.roll(g[step:], -(w // 2), 1)
    g[:band] = np.where((fade[:, None] > thr[:band, :w])[..., None], under, g[:band])
    return g[:step]


def tile(g, w, h):
    y, x = np.mgrid[0:h, 0:w]
    step = h * 3 // 4
    t = g[y % step, (x - (y // step) * (w // 2)) % w].copy()
    t[~pxw.hex_mask(w, h)] = 0
    return t


def foreign(ground, src):
    """Share of the laid ground's 4 x 4 patches that the texture has nowhere."""
    cut = lambda a: np.lib.stride_tricks.sliding_window_view(pxw._key(a), (4, 4)).reshape(-1, 16)
    have = {v.tobytes() for v in cut(src)}
    return float(np.mean([v.tobytes() not in have for v in cut(ground)]))



res = {"outline: % uncovered, % covered twice": {f"{w}x{h}": dict(polygon=cover(polygon(w, h)), hex_mask=cover(pxw.hex_mask(w, h)))
                                                  for w, h in ((16, 16), (24, 28), (32, 32), (48, 56), (64, 64))}}
W = H = 32
for kind in ("flat4", "sparse", "stones", "grass", "bricks", "planks"):
    for n, wraps in ((64, False), (32, True)):
        rows = collections.defaultdict(list)
        for seed in range(20):
            a = texture(kind, n, np.random.default_rng(seed), wraps)
            src = np.tile(a, (3, 3, 1)) if wraps else a
            straight = a[:H, :W].copy()
            straight[~pxw.hex_mask(W, H)] = 0
            for how, g in (("cut straight", a[:H * 3 // 4, :W]), ("dithered", dithered(a, W, H, 8)), ("hextile", pxw.hex_ground(a, W, H, 8))):
                t = straight if how == "cut straight" else tile(g, W, H)
                laid = pxw.hex_lay(t, 4, 5)[0][H:-H, W:-W]
                rows[how].append((foreign(laid, src), any(r["seam"] for r in pxw.hex_check(t)[2].values())))
        res[f"{kind}, {'square tile' if wraps else 'window'}: % foreign patches, % called a seam"] = {
            k: [round(100 * float(np.mean([x[i] for x in v])), 1) for i in (0, 1)] for k, v in rows.items()}
print(json.dumps(res, indent=1))
