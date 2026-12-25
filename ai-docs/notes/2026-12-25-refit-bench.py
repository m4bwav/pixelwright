"""How often `refit_size` finds the size of a smooth enlargement, and how often it finds one where there is none.

    python ai-docs/notes/2026-12-25-refit-bench.py PXW.py [OLD_PXW.py] [--native DIR] [--pictures DIR] [--workers 12]

fresh      drawn sprites with seeds from 7000 on (2026-12-25-snap-bench.py uses 0 to 49), 24 to 72 px, enlarged 3.7 to
           11 times in six ways: share with the exact size, `snap` of each version
--native   sprites at their own size, --pictures paintings or photos: crops for which refit_size must return nothing
Prints one JSON object."""
import argparse, collections, importlib.util, io, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

MODS = {}
WAYS = (("BILINEAR", 0), ("BILINEAR", 70), ("BICUBIC", 60), ("LANCZOS", 0), ("NEAREST", 0), ("NEAREST", 70))


def load(path):
    if path not in MODS:
        spec = importlib.util.spec_from_file_location(f"mod_{len(MODS)}", path)
        MODS[path] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(MODS[path])
    return MODS[path]


def fresh(t):
    seed, n, s, (how, q), mods = t
    z = round(n * s)
    im = load(str(Path(__file__).with_name("2026-12-25-snap-bench.py"))).drawn(seed, n)
    im = im.resize((z, z), getattr(Image, how))
    if q:
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q)
        im = Image.open(buf)
    a = np.array(im.convert("RGBA"))
    return f"{how.lower()}{' jpeg ' + str(q) if q else ''}", [load(m).snap_auto(a)[1]["native"] == [n, n] for m in mods]


def null(t):
    kind, f, n, seed, mod = t
    im, r = Image.open(f).convert("RGBA"), np.random.default_rng(seed)
    if min(im.size) < n:
        return None
    x, y = int(r.integers(0, im.width - n + 1)), int(r.integers(0, im.height - n + 1))
    return kind, load(mod).refit_size(np.array(im.crop((x, y, x + n, y + n)))) is not None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("new"); p.add_argument("old", nargs="?")
    p.add_argument("--native"); p.add_argument("--pictures"); p.add_argument("--workers", type=int, default=12)
    a = p.parse_args()
    mods = [str(Path(m).resolve()) for m in (a.old, a.new) if m]
    jobs = [(k, n, s, w, mods) for k in range(7000, 7012) for n in (24, 40, 56, 72) for s in (3.7, 5, 7.3, 11) for w in WAYS]
    nulls = [(kind, str(f), n, k, mods[-1]) for kind, d, sizes in (("native", a.native, (48, 64, 128, 200, 300)),
                                                                    ("pictures", a.pictures, (128, 256, 400, 800))) if d
             for f in sorted(Path(d).iterdir()) if f.suffix.lower() in (".png", ".jpg") for n in sizes for k in range(5)]
    got = collections.defaultdict(list)
    with ProcessPoolExecutor(a.workers) as ex:
        for name, right in ex.map(fresh, jobs, chunksize=6):
            got[name].append(right)
        empty = [r for r in ex.map(null, nulls, chunksize=8) if r]
    out = {"exact": {k: {"images": len(v), "share": np.mean(v, 0).round(3).tolist()} for k, v in got.items()}}
    for kind in dict.fromkeys(r[0] for r in empty):
        hit = [r[1] for r in empty if r[0] == kind]
        out[f"found in {kind}"] = {"crops": len(hit), "found": int(sum(hit))}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    sys.exit(main())
