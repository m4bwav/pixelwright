"""`snap` on enlargements whose grid lines wave or drift, and on sheets of native sprites, which have a rhythm but no
such grid: each version given.

    python ai-docs/notes/2026-12-25-bent-bench.py OLD_PXW.py NEW_PXW.py [--natives DIR] [--pixel-bench DIR]
        [--kinds warp,mush_warp,drift,block_reset] [--workers 12]

fresh          drawn sprites with seeds from 8000 on, 32 to 64 px, enlarged 3.6 to 9 times along bent lines: share with
               the exact size
sheets         drawn sprites at their own size on a regular layout: how many come back changed (none should)
--natives      pixel art at its own size; crops of it are put on the same layouts
--pixel-bench  a checkout of github.com/Retro-Diffusion/pixel-bench: two crops of every native file (48 and 80 px),
               damaged in the kinds listed, share with the exact size
Prints one JSON object."""
import argparse, collections, importlib.util, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

MODS = {}
BENDS = (("wave", 0.5, 0), ("drift", 0, 0.12), ("wave and drift", 0.4, 0.05), ("straight", 0, 0))


def load(path):
    if path not in MODS:
        spec = importlib.util.spec_from_file_location(f"mod_{len(MODS)}", path)
        MODS[path] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(MODS[path])
    return MODS[path]


def drawn(seed, n):
    return np.array(load(str(Path(__file__).with_name("2026-12-25-snap-bench.py"))).drawn(seed, n).convert("RGBA"))


def bend(a, scale, wave, drift, seed):
    """a enlarged by scale; rows and columns slide by up to wave cells, cells are up to drift wider or narrower."""
    r, (h, w) = np.random.default_rng(seed), a.shape[:2]

    def line(n):
        size = 1 + drift * np.sin(2 * np.pi * 1.3 * np.arange(n) / n + r.uniform(0, 6))
        return np.concatenate([[0], np.cumsum(size)]) * n * scale / size.sum()
    y, x = np.mgrid[0:round(h * scale), 0:round(w * scale)] + 0.5
    u = x + wave * scale * np.sin(2 * np.pi * r.uniform(1, 2.5) * y / y.max() + r.uniform(0, 6))
    v = y + wave * scale * np.sin(2 * np.pi * r.uniform(1, 2.5) * x / x.max() + r.uniform(0, 6))
    cell = lambda t, e, n: np.clip(np.searchsorted(e, t, "right") - 1, 0, n - 1)
    return a[cell(v, line(h), h), cell(u, line(w), w)]


def crop(f, n, seed):
    a, r = np.array(Image.open(f).convert("RGBA")), np.random.default_rng(seed)
    if min(a.shape[:2]) < n:
        return None
    y, x = (int(r.integers(0, m - n + 1)) for m in a.shape[:2])
    return a[y:y + n, x:x + n]


def job(t):
    kind, name, arg, mods = t
    if kind == "fresh":
        seed, n, s, wave, drift = arg
        a = drawn(seed, n)
        img, want = bend(a, s, wave, drift, seed), [n, n]
    elif kind == "sheets":
        files, cell, cols, rows, sorts, seed = arg
        r = np.random.default_rng(seed)
        z = int(cell * r.uniform(0.5, 0.95))
        parts = [crop(files[int(r.integers(len(files)))], z, seed + i) if files else drawn(seed + i, z) for i in range(sorts)]
        parts = [p for p in parts if p is not None]
        if not parts:
            return None
        img = np.zeros((cell * rows, cell * cols, 4), np.uint8)
        for k in range(rows * cols):
            y, x = k // cols * cell + 1, k % cols * cell + 1
            img[y:y + z, x:x + z] = parts[k % len(parts)]
        want = [img.shape[1], img.shape[0]]
    else:
        bench, f, n, seed = arg
        sys.path.insert(0, bench)
        from pixelbench.distort import damage_native, distort, make_spec
        a = crop(f, n, seed)
        if a is None:
            return None
        rgb = np.where(a[..., 3:] >= 128, a[..., :3], [92, 148, 196]).astype(np.uint8)
        key = f"{Path(f).name}_{n}"
        spec = make_spec(name, key, 1.0)
        rgb = distort(damage_native(name, key, rgb), spec, np.random.default_rng(spec.seed))["img"]
        img, want = np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)]), [n, n]
    return kind, name, [load(m).snap_auto(img)[1]["native"] == want for m in mods]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old"); p.add_argument("new"); p.add_argument("--natives"); p.add_argument("--pixel-bench")
    p.add_argument("--kinds", default="warp,mush_warp,drift,block_reset"); p.add_argument("--workers", type=int, default=12)
    a = p.parse_args()
    mods = [str(Path(m).resolve()) for m in (a.old, a.new)]
    files = sorted(str(f) for f in Path(a.natives).iterdir() if f.suffix.lower() == ".png") if a.natives else []
    jobs = [("fresh", b, (k, n, s, wave, drift), mods) for k in range(8000, 8010) for n in (32, 48, 64)
            for s in (3.6, 5.3, 9) for b, wave, drift in BENDS]
    jobs += [("sheets", src, (fs, cell, cols, rows, sorts, 9000 + 100 * i), mods)
             for src, fs in (("drawn", None), ("natives", files)) if fs != [] for cell in (18, 24, 32, 48, 64)
             for i, (cols, rows) in enumerate(((5, 3), (6, 4), (12, 1), (9, 7))) for sorts in (1, 4, 12)]
    if a.pixel_bench:
        jobs += [("damaged", kind, (str(Path(a.pixel_bench).resolve()), f, n, i + 100), mods)
                 for kind in a.kinds.split(",") for i, f in enumerate(files) for n in (48, 80)]
    got = collections.defaultdict(list)
    with ProcessPoolExecutor(a.workers) as ex:
        for r in filter(None, ex.map(job, jobs, chunksize=2)):
            got[r[:2]].append(r[2])
    print(json.dumps({" ".join(k): dict(n=len(v), old=round(float(np.mean([x[0] for x in v])), 3),
                                        new=round(float(np.mean([x[1] for x in v])), 3)) for k, v in got.items()}, indent=1))


if __name__ == "__main__":
    main()
