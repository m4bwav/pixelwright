"""`snap` on single sprites that are cut out and have few colours: at their own size, which must come back as they are, and
enlarged, whose size must still be found. Every version given.

    python ai-docs/notes/2026-12-25-single-bench.py OLD_PXW.py NEW_PXW.py [--natives DIR] [--seeds 40] [--first 1000]
        [--workers 12]

own size  plain shapes, frames of a flag that waves much or a little (ripple) and outlined figures of 16 to 96 px: share misread
hard      the same, enlarged 2 to 9 times with hard edges: share with the exact size
bent      the same along bent lines (`bend` of 2026-12-25-bent-bench.py): share with the exact size
render    the same with cell edges that waver and 16 colours, as a model's picture that was cut out and reduced: share exact
--natives pixel art at its own size: every picture with transparency, whole and enlarged 2 to 5.3 times with hard edges
--first   the first seed; 0 to 59 were used for tuning
Prints one JSON object."""
import argparse, collections, importlib.util, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

MODS, HERE = {}, Path(__file__).resolve().parent


def load(path):
    if path not in MODS:
        spec = importlib.util.spec_from_file_location(f"one_{len(MODS)}", path)
        MODS[path] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(MODS[path])
    return MODS[path]


def flag(n, seed):
    r = np.random.default_rng(seed)
    w, h = n, int(n * 0.8)
    a, c = np.zeros((h, w, 4), np.uint8), r.integers(60, 200, (3, 3))
    amp, f, ph, bands = r.uniform(0.05, 0.12) * n, r.uniform(0.8, 1.6), r.uniform(0, 6), r.integers(2, 5)
    for x in range(w):
        top, t = int(round(amp * (1 + np.sin(ph + 2 * np.pi * f * x / w)))), int(h * 0.6)
        shade = int(-30 * np.cos(ph + 2 * np.pi * f * x / w) // 15 * 15)
        for y in range(min(t, h - top)):
            a[top + y, x] = [*np.clip(c[y * bands // t % 3] + shade, 0, 255), 255]
    return a


def ripple(n, seed):
    """A flag on a pole that waves by only 1 to 3 px: all its steps go one way, and there are few of them."""
    r, im = np.random.default_rng(seed), Image.new("RGBA", (n, n))
    d, x0 = ImageDraw.Draw(im), n // 8
    d.rectangle([x0, 2, x0 + n // 20, n - 4], fill=(122, 88, 62))
    high, long, ph, h = r.uniform(1, 3), r.uniform(0.6, 1.4) * n, r.uniform(0, 6), int(n * r.uniform(0.3, 0.5))
    for x in range(x0 + n // 20 + 1, n - 2):
        y = n // 8 + 1 + round(high * np.sin(ph + 2 * np.pi * x / long))
        d.line([x, y, x, y + h], fill=(66, 98, 178) if x < n * 0.6 else (52, 78, 150))
    return np.array(im)


def hard(a, s):
    return np.array(Image.fromarray(a).resize((round(a.shape[1] * s), round(a.shape[0] * s)), Image.NEAREST))


def render(a, s, seed):
    r = np.random.default_rng(seed)
    big, (h, w) = hard(a, s), a.shape[:2]
    (H, W), wave = big.shape[:2], (h // 2 + 2, w // 2 + 2)
    push = lambda: np.array(Image.fromarray(r.normal(0, 1, wave).astype(np.float32)).resize((W, H), Image.BILINEAR)) * 0.18 * s
    y, x = np.mgrid[0:H, 0:W]
    a = big[(y + push()).round().astype(int).clip(0, H - 1), (x + push()).round().astype(int).clip(0, W - 1)]
    m = a[..., 3] >= 128
    rgb = np.array(Image.fromarray(a[..., :3]).quantize(16, dither=Image.Dither.NONE).convert("RGB"))
    return np.dstack([np.where(m[..., None], rgb, 0), np.where(m, 255, 0)]).astype(np.uint8)


def job(t):
    kind, src, seed, n, s, mods = t
    sheets, bent = load(str(HERE / "2026-12-25-sheet-bench.py")), load(str(HERE / "2026-12-25-bent-bench.py"))
    if n:
        a = {"plain": sheets.plain, "flag": flag, "ripple": ripple, "figure": lambda n, q: sheets.figure(n, n, q)}[src](n, seed)
    else:
        a, src = np.array(Image.open(src).convert("RGBA")), "real"
        if (a[..., 3] >= 128).all() or not a[..., 3].any() or max(a.shape) * s > 1600:
            return None
    img = {"own size": lambda: a, "hard": lambda: hard(a, s), "bent": lambda: bent.bend(a, s, 0.4, 0.05, seed),
           "render": lambda: render(a, s, seed)}[kind]()
    right = [load(m).snap_auto(img)[1]["native"] == [a.shape[1], a.shape[0]] for m in mods]
    return kind, src, [not v for v in right] if kind == "own size" else right


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("versions", nargs="+")
    p.add_argument("--natives")
    p.add_argument("--seeds", type=int, default=40)
    p.add_argument("--first", type=int, default=1000)
    p.add_argument("--workers", type=int, default=12)
    o = p.parse_args()
    mods, seeds = [str(Path(v).resolve()) for v in o.versions], range(o.first, o.first + o.seeds)
    kinds = {"hard": (2, 2.5, 3, 5.3, 7.7), "bent": (3.5, 5.3, 7.7), "render": (2.5, 3.5, 5.3, 7.7)}
    jobs = [("own size", c, q, n, 1, mods) for c in ("plain", "flag", "ripple", "figure") for q in seeds for n in (16, 20, 28, 40, 56, 80, 96)]
    jobs += [(k, c, q, n, s, mods) for k, sizes in kinds.items() for c in ("plain", "flag", "ripple", "figure") for q in seeds
             for n in (18, 28, 44) for s in sizes]
    files = sorted(str(f) for f in Path(o.natives).iterdir() if f.suffix.lower() == ".png") if o.natives else []
    jobs += [("own size" if s == 1 else "hard", f, 0, 0, s, mods) for f in files for s in (1, 2, 3, 5.3)]
    rows = collections.defaultdict(list)
    with ProcessPoolExecutor(o.workers) as ex:
        for r in ex.map(job, jobs, chunksize=8):
            if r:
                rows[r[:2]].append(r[2])
    out = {}
    for (kind, src), v in rows.items():
        out.setdefault(kind, {})[src] = {"images": len(v), ("misread" if kind == "own size" else "exact"):
                                         [round(float(m), 3) for m in np.mean(v, axis=0)]}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
