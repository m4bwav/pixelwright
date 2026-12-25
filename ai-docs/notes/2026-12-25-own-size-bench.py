"""Counts how often two versions of `snap` return the true size, for finished sprites at their own size and for the
same sprites after 43 kinds of damage.

    git clone https://github.com/Retro-Diffusion/pixel-bench <scratch>/pixel-bench      (MIT; needs scipy, opencv)
    git show v1.48.1:skills/pixelwright/scripts/pxw.py > <scratch>/old.py
    python ai-docs/notes/2026-12-25-own-size-bench.py <scratch>/old.py skills/pixelwright/scripts/pxw.py
        --bench <scratch>/pixel-bench [--sprites DIR] [--art DIR] [--workers 14]

Always: 90 sprites drawn here and in tests/test_make.py. --sprites: whole finished sprites. --art: larger pixel art at
its own size, of which one crop of 48 and one of 80 px each are used."""
import argparse, collections, importlib.util, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tests"))
MODS = {}


def load(path):
    if path not in MODS:
        spec = importlib.util.spec_from_file_location(f"m{len(MODS)}", path)
        MODS[path] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(MODS[path])
    return MODS[path]


def job(t):
    kind, name, a, mods, bench = t
    want = [a.shape[1], a.shape[0]]
    if kind != "own size":
        sys.path.insert(0, bench)
        from pixelbench.distort import damage_native, distort, make_spec
        rgb = np.where(a[..., 3:] >= 128, a[..., :3], [92, 148, 196]).astype(np.uint8)
        spec = make_spec(kind, name, 1.0)
        img = distort(damage_native(kind, name, rgb), spec, np.random.default_rng(spec.seed))["img"]
        a = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
    return kind, name, [load(m).snap_auto(a)[1]["native"] == want for m in mods]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old"); p.add_argument("new"); p.add_argument("--bench", required=True)
    p.add_argument("--sprites"); p.add_argument("--art"); p.add_argument("--workers", type=int, default=14)
    o = p.parse_args()
    from test_make import drawn_scene
    drawn = load(str(HERE / "2026-12-25-snap-bench.py")).drawn
    pxw = load(str(Path(o.new).resolve()))
    art = [(f"d{n}_{s}", np.array(drawn(s, n).convert("RGBA"))) for n in (24, 32, 48, 64, 96) for s in range(12)]
    art += [(f"c{n}_{s}", drawn_scene(n, n, s)) for n in (24, 32, 48, 64, 96) for s in range(6)]
    for f in sorted(Path(o.sprites).glob("*.png")) if o.sprites else ():
        art.append((f.name, pxw.load_u8(str(f))))
    for i, f in enumerate(sorted(Path(o.art).glob("*.png")) if o.art else ()):
        a, r = pxw.load_u8(str(f)), np.random.default_rng(i + 100)
        for n in (48, 80):
            x, y = int(r.integers(0, a.shape[1] - n + 1)), int(r.integers(0, a.shape[0] - n + 1))
            art.append((f"{f.name}_{n}", a[y:y + n, x:x + n]))
    sys.path.insert(0, o.bench)
    from pixelbench.distort import category_names
    mods = [str(Path(m).resolve()) for m in (o.old, o.new)]
    jobs = [(k, n, a, mods, o.bench) for k in ["own size"] + category_names() for n, a in art]
    with ProcessPoolExecutor(o.workers) as ex:
        rows = list(ex.map(job, jobs, chunksize=8))
    by = collections.defaultdict(list)
    for k, _, r in rows:
        by[k].append(r)
        if k != "own size":
            by["damaged, all"].append(r)
    print(json.dumps({"right [images, old, new]": {k: [len(v), *np.sum(v, 0).tolist()] for k, v in by.items()},
                      "lost": [[k, n] for k, n, r in rows if r[0] and not r[1]]}, indent=1))


if __name__ == "__main__":
    main()
