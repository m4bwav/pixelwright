"""`tilecheck` seams on tiles that wrap and on windows that do not, and `halo` on rims one and two pixels wide.

    python ai-docs/notes/2026-12-25-leftovers-bench.py OLD_PXW.py NEW_PXW.py [--sprites DIR] [--workers 12]

tiles      nine drawn textures at 16 to 48 px, 60 seeds a size: share for which "seam" is among the faults, on a tile that
           wraps (none should) and on a window of the same texture that does not (all should where it shows)
--sprites  cut-out sprites of 14 to 128 px with hard alpha, searched in all folders below: share found as they are, and
           with a rim of 1 or 2 px of a background mixed in; then what is left after --fix
Prints one JSON object."""
import argparse, collections, importlib.util, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

MODS = {}
KINDS = ("flat0.5", "flat1", "flat2", "flat4", "sparse", "stones", "grass", "bricks", "planks")


def load(path):
    if path not in MODS:
        spec = importlib.util.spec_from_file_location(f"mod_{len(MODS)}", path)
        MODS[path] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(MODS[path])
    return MODS[path]


def texture(kind, n, r, wrap):
    size = n if wrap else 3 * n
    a, base = np.zeros((size, size, 3), np.uint8), r.integers(40, 200, 3)
    a[:] = base

    def put(y, x, h, w, step):
        a[np.ix_(np.arange(y, y + h) % size, np.arange(x, x + w) % size)] = np.clip(base + step, 0, 255)
    spot = lambda: r.integers(0, size, 2)
    if kind.startswith("flat"):
        for _ in range(max(2, int(size * size * float(kind[4:]) / 100))):
            put(*spot(), 1, int(r.integers(1, 3)), int(r.choice([-22, 18, 30])))
    elif kind == "grass":
        for _ in range(size * size // 5):
            put(*spot(), int(r.integers(1, 4)), 1, int(r.integers(-30, 30)))
    elif kind == "stones":
        for _ in range(size * size // 90):
            (h, w), (y, x) = r.integers(3, 8, 2), spot()
            put(y, x, h, w, -40)
            put(y, x, h - 1, w - 1, int(r.integers(5, 40)))
    elif kind == "sparse":
        for _ in range(max(1, size * size // 500)):
            put(*spot(), *r.integers(4, 9, 2), 45)
    elif kind == "bricks":
        for j in range(4 * size // n):
            for i in range(-1, 2 * size // n + 1):
                put(j * (n // 4), i * (n // 2) + n // 4 * (j % 2), n // 4 - 1, n // 2 - 1, 40 + int(r.integers(-10, 10)))
    else:
        for j in range(4 * size // n):
            put(j * (n // 4), 0, n // 4 - 1, size, 20 + int(r.integers(0, 30)))
            put(j * (n // 4), int(r.integers(size)), n // 4, 1, -30)
    if not wrap:
        y, x = r.integers(1, size - n, 2)
        a = a[y:y + n, x:x + n]
    return np.dstack([a, np.full((n, n), 255, np.uint8)])


def tile(t):
    kind, n, seed, wrap, mods = t
    a = texture(kind, n, np.random.default_rng(seed * 7 + n), wrap)
    return f"{kind} {'wraps' if wrap else 'broken'}", ["seam" in load(m).tile_faults(a, 2)["faults"] for m in mods]


def rim(a, n, bg, mix):
    """n px around the sprite, each the mean of the sprite's pixels beside it mixed with bg."""
    a = np.pad(a, ((n + 1,) * 2, (n + 1,) * 2, (0, 0)))
    known, col = a[..., 3] >= 128, a[..., :3] * (a[..., 3:] >= 128).astype(float)
    for _ in range(n):
        near, count = np.zeros_like(col), np.zeros(known.shape)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                m = np.roll(known, (dy, dx), (0, 1))
                near += np.roll(col, (dy, dx), (0, 1)) * m[..., None]
                count += m
        new = (count > 0) & ~known
        col[new], known = near[new] / count[new][:, None], known | new
        a[new, :3], a[new, 3] = np.round(col[new] * (1 - mix) + np.array(bg) * mix), 255
    return a


def halo(t):
    f, mods = t
    im = Image.open(f)
    if max(im.size) > 128 or min(im.size) < 14:
        return None
    a = np.array(im.convert("RGBA"))
    q = a[..., 3]
    if ((q > 0) & (q < 255)).any() or not 0.15 < (q >= 128).mean() < 0.95:
        return None
    rows = {}
    for name, b in [("as they are", a)] + [(f"{n} px rim", rim(a, n, (255, 255, 255), m)) for n in (1, 2) for m in (0.35, 0.6)]:
        rows.setdefault(name, []).append([load(m).halo_check(b)[1] >= load(m).HALO_SHARE for m in mods])
        if name == "2 px rim":
            m = load(mods[-1])
            hit = m.halo_check(b)[2]
            c = b.copy()
            c[hit] = 0
            sprite = np.pad(q >= 128, 3)
            rows.setdefault("2 px rim after --fix: rim gone, sprite kept", []).append(
                [float((c[..., 3][(b[..., 3] > 0) & ~sprite] == 0).mean()), float((c[..., 3][sprite] > 0).mean())])
    return a.tobytes(), rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old"); p.add_argument("new"); p.add_argument("--sprites"); p.add_argument("--workers", type=int, default=12)
    a = p.parse_args()
    mods, got = [str(Path(m).resolve()) for m in (a.old, a.new)], collections.defaultdict(list)
    with ProcessPoolExecutor(a.workers) as ex:
        for k, v in ex.map(tile, [(k, n, s, w, mods) for k in KINDS for w in (True, False) for n in (16, 24, 32, 48)
                                  for s in range(60)], chunksize=20):
            got[k].append(v)
        files = sorted(str(f) for f in Path(a.sprites).rglob("*.png")) if a.sprites else []
        seen = set()
        for r in filter(None, ex.map(halo, [(f, mods) for f in files], chunksize=8)):
            if r[0] not in seen:
                seen.add(r[0])
                for k, v in r[1].items():
                    got[k] += v
    print(json.dumps({k: dict(n=len(v), old=round(float(np.mean([x[0] for x in v])), 3),
                              new=round(float(np.mean([x[1] for x in v])), 3)) for k, v in got.items()}, indent=1))


if __name__ == "__main__":
    main()
