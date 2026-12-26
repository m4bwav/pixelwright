"""`snap` on sprite sheets: sheets at their own size, which must come back as they are, and the same sheets enlarged, whose
size must still be found. Every version given.

    python ai-docs/notes/2026-12-25-sheet-bench.py OLD_PXW.py NEW_PXW.py [--natives DIR] [--set tune|held] [--list]
        [--pixel-bench DIR] [--only GROUP] [--workers 8]

Three groups: drawn figures with outlines, plain shapes without, and --natives.
own size   cells of 16 to 64 px on 6 layouts with 1, 4 or many different parts, 1 px apart or more, and with frames of one
           part (it bobs by a pixel, a few pixels change): share misread
enlarged   sheets of one part and of frames, 3, 4 and 5.3 times, hard, smooth and as JPEG: share with the exact size
--natives  pixel art at its own size (subfolders are not read); crops of it are the parts of a second group of sheets
--pixel-bench  a checkout of github.com/Retro-Diffusion/pixel-bench: small sheets in all of its kinds of damage
--set      other seeds, other layouts and the other half of the native files: tune on one, judge on the other
--list     one line for every sheet that the last version misreads
Prints one JSON object (after the lines of --list)."""
import argparse, collections, importlib.util, io, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

MODS = {}
LAYOUTS = {"tune": ((6, 4), (8, 2), (4, 1), (10, 8), (3, 3), (5, 2)), "held": ((5, 3), (6, 5), (12, 1), (9, 7), (4, 4), (7, 2))}
SIZES = {"tune": (16, 24, 32, 48, 64), "held": (18, 26, 36, 40, 56)}


def load(path):
    if path not in MODS:
        spec = importlib.util.spec_from_file_location(f"mod_{len(MODS)}", path)
        MODS[path] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(MODS[path])
    return MODS[path]


def lay(parts, cell, cols, rows):
    img = np.zeros((cell * rows, cell * cols, 4), np.uint8)
    for k in range(rows * cols):
        c, y, x = parts[k % len(parts)][:cell - 1, :cell - 1], k // cols * cell + 1, k % cols * cell + 1
        img[y:y + c.shape[0], x:x + c.shape[1]] = c
    return img


def figure(w, h, seed):
    """A small sprite with the marks of its size: outlined head and body, a light and a dark side, eyes, belt and feet."""
    r = np.random.default_rng(seed)
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    skin, cloth = (tuple(int(v) for v in r.integers(70, 210, 3)) for _ in "ab")
    tone = lambda c, k: tuple(max(0, min(255, v + k)) for v in c) + (255,)
    ink, top, mid = (26, 20, 34, 255), int(h * r.uniform(0.4, 0.55)), w // 2
    side = int(w * r.uniform(0.05, 0.25))
    d.rectangle([side, top - 1, w - 1 - side, h - 3], fill=tone(cloth, 0), outline=ink)
    d.line([side + 1, top, side + 1, h - 4], fill=tone(cloth, 45))
    d.line([w - 2 - side, top, w - 2 - side, h - 4], fill=tone(cloth, -40))
    d.line([side + 1, (top + h) // 2, w - 2 - side, (top + h) // 2], fill=tone(cloth, -70))
    d.ellipse([w // 6, 0, w - 1 - w // 6, top], fill=tone(skin, 0), outline=ink)
    d.line([w // 3, 2, mid, 2], fill=tone(skin, 50))
    for x in (mid - max(1, w // 8), mid + max(1, w // 8)):
        d.point([x, top // 2], fill=ink)
        d.rectangle([x - 1, h - 2, x, h - 1], fill=ink)
    if r.random() < 0.6:
        d.line([w - 1, int(h * r.uniform(0.1, 0.4)), w - 1 - side, h - 4], fill=tone((190, 190, 205), 0))
    return np.array(im)


def sheet(src, files, cell, cols, rows, sorts, seed):
    r = np.random.default_rng(seed)
    if src == "drawn":
        w, h = int(cell * r.uniform(0.4, 0.95)), int(cell * r.uniform(0.6, 0.95))
        return lay([figure(w, h, seed + i) for i in range(min(sorts, cols * rows))], cell, cols, rows)
    if src == "plain":
        return lay([plain(int(cell * r.uniform(0.7, 0.95)), seed + i) for i in range(min(sorts, cols * rows))], cell, cols, rows)
    parts = []
    for f in r.integers(0, len(files), min(sorts, 12)):
        for _ in range(60):  # a flat crop looks the same at every size: take a crop with something in it
            a = np.array(Image.open(files[f]).convert("RGBA"))
            z = min(cell - int(r.integers(1, 5)), *a.shape[:2])
            y, x = (int(r.integers(0, m - z + 1)) for m in a.shape[:2])
            a, f = a[y:y + z, x:x + z], int(r.integers(len(files)))
            most = np.unique(a.reshape(-1, 4), axis=0, return_counts=True)[1]
            if len(most) >= 4 and most.max() < 0.8 * z * z:
                parts.append(a)
                break
    return lay(parts, cell, cols, rows)


def frames(src, files, cell, cols, rows, seed):
    r = np.random.default_rng(seed)
    a, out = sheet(src, files, cell, 1, 1, 1, seed), np.zeros((cell * rows, cell * cols, 4), np.uint8)
    for k in range(cols * rows):
        c = a.copy()
        if k % 2:
            c[1:cell // 2] = a[0:cell // 2 - 1]
        if k % 4 > 1:
            (y, x), z = (int(v) for v in r.integers(1, cell - cell // 5 - 1, 2)), max(2, cell // 6)
            c[y:y + z, x:x + z] = np.roll(c[y:y + z, x:x + z], 1, axis=1)
        y, x = k // cols * cell, k % cols * cell
        out[y:y + cell, x:x + cell] = c
    return out


def plain(n, seed):
    """A potion, a shield or a hill: a few flat shades, round and slanting, with no outline and no fine detail."""
    r = np.random.default_rng(seed)
    im = Image.new("RGBA", (n, n))
    d, c = ImageDraw.Draw(im), r.integers(60, 190, 3)
    tone = lambda k: tuple(int(v) for v in np.clip(c + k, 0, 255)) + (255,)
    top = int(n * r.uniform(0.05, 0.3))
    if seed % 3 == 0:
        d.rectangle([int(n * 0.38), top, int(n * 0.62), n // 2], fill=tone(60))
        d.ellipse([int(n * 0.1), int(n * 0.35), int(n * 0.9), n - 2], fill=tone(0))
        d.chord([int(n * 0.1), int(n * 0.35), int(n * 0.9), n - 2], 10, 170, fill=tone(-45))
    elif seed % 3 == 1:
        d.polygon([(1, top), (n - 2, top), (n - 3, n // 2), (n // 2, n - 1), (2, n // 2)], fill=tone(0))
        d.polygon([(1, top), (n // 2, top), (n // 2, n - 1), (2, n // 2)], fill=tone(40))
    else:
        d.pieslice([0, top, n - 1, 2 * n - top], 180, 360, fill=tone(0))
        d.polygon([(n // 5, n - 1), (n // 2, top + 3), (n * 3 // 4, n - 1)], fill=tone(-40))
    x, y = (int(v) for v in r.integers(n // 3, n * 2 // 3, 2))
    d.ellipse([x, y, x + max(2, n // 8), y + max(2, n // 7)], fill=tone(80))
    return np.array(im)


def damage(a, kind, key, bench):
    sys.path.insert(0, bench)
    from pixelbench.distort import damage_native, distort, make_spec
    rgb = np.where(a[..., 3:] >= 128, a[..., :3], [92, 148, 196]).astype(np.uint8)
    spec = make_spec(kind, key, 1.0)
    rgb = distort(damage_native(kind, key, rgb), spec, np.random.default_rng(spec.seed))["img"]
    return np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])


def enlarge(a, scale, how):
    h, w = a.shape[:2]
    rgb = np.where(a[..., 3:] >= 128, a[..., :3], [92, 148, 196]).astype(np.uint8)
    im = Image.fromarray(rgb).resize((round(w * scale), round(h * scale)), Image.BILINEAR if how == "smooth" else Image.NEAREST)
    if how == "jpeg":
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=75)
        im = Image.open(buf)
    return np.array(im.convert("RGBA"))


def job(t):
    kind, arg, scale, how, mods = t
    a = frames(*arg[:5], arg[6]) if arg[5] == "frames" else sheet(*arg)
    want = [a.shape[1], a.shape[0]]
    img = damage(a, how, str(arg[2:]), scale) if isinstance(scale, str) else enlarge(a, scale, how) if scale else a
    if max(img.shape) > 1600:
        return None
    return kind, arg, want, [load(m).snap_auto(img)[1] for m in mods]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old"); p.add_argument("new"); p.add_argument("--natives"); p.add_argument("--set", default="tune")
    p.add_argument("--pixel-bench"); p.add_argument("--only", default="", help="one group, such as damaged or jpeg")
    p.add_argument("--seeds", type=int, default=1, help="rounds with other seeds")
    p.add_argument("--list", action="store_true"); p.add_argument("--workers", type=int, default=8)
    a = p.parse_args()
    mods = [str(Path(m).resolve()) for m in (a.old, a.new)]
    files = sorted(str(f) for f in Path(a.natives).iterdir() if f.suffix.lower() == ".png") if a.natives else []
    files, first = files[a.set == "held"::2], 20000 if a.set == "tune" else 50000
    sheets = [(src, fs, cell, cols, rows, sorts, first + 1000 * i + 10 * cell + (sorts if sorts != "frames" else 1) + 100000 * v)
              for v in range(a.seeds) for src, fs in (("drawn", None), ("plain", None), ("natives", files)) if fs != [] for cell in SIZES[a.set]
              for i, (cols, rows) in enumerate(LAYOUTS[a.set]) for sorts in (1, 4, 12, "frames")]
    alike = [s for s in sheets if s[5] in (1, "frames")]
    jobs = [((s[0], "own size"), s, 0, "", mods) for s in sheets]
    jobs += [((s[0], how), s, scale, how, mods) for s in alike[::2] + alike[1::4] for scale in (3, 4, 5.3) for how in ("hard", "smooth", "jpeg")]
    if a.pixel_bench:
        sys.path.insert(0, a.pixel_bench)
        from pixelbench.distort import category_names
        jobs += [((s[0], "damaged"), s, str(Path(a.pixel_bench).resolve()), kind, mods) for kind in category_names()
                 for s in alike if s[2] <= 26 and s[3] * s[4] <= 16 and s[3] < 12]
    jobs = [j for j in jobs if a.only in ("", j[0][1])]
    got = collections.defaultdict(list)
    with ProcessPoolExecutor(a.workers) as ex:
        for kind, arg, want, res in filter(None, ex.map(job, jobs, chunksize=2)):
            got[kind].append([i["native"] == want for i in res])
            if a.list and (kind[1] == "own size" and res[-1]["native"] != want or res[0]["native"] == want != res[-1]["native"]):
                i = res[-1]
                print(*kind, arg[2:], want, i["native"], i["scale"], i.get("pitch_source"), i.get("coherence"), i.get("contrast"))
    out = {}
    for (src, kind), v in got.items():
        v = np.array(v, float).mean(axis=0)
        if kind == "own size":
            v = 1 - v
        out.setdefault(src, {})["misread" if kind == "own size" else f"exact {kind}"] = dict(
            n=len(got[src, kind]), old=round(float(v[0]), 3), new=round(float(v[1]), 3))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
