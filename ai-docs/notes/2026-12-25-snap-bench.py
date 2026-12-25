"""Compares two versions of `snap` on images whose answer is known.

    git show v1.48.0:skills/pixelwright/scripts/pxw.py > <scratch>/old.py
    python ai-docs/notes/2026-12-25-snap-bench.py <scratch>/old.py skills/pixelwright/scripts/pxw.py
        [--natives DIR] [--pictures DIR] [--workers 12]

drawn     900 plain sprites of 4 to 9 shapes, drawn here, enlarged smoothly 4.4, 6.4 and 9 times, half of them JPEG:
          share with the exact native size (higher is better)
--natives a folder of real sprites at their native size (subfolders are not read): crops of 16 to 64 px that `snap`
          must leave alone (misread: lower is better)
--pictures a folder of paintings or photos: crops of 128 to 400 px where no grid should be found (lower is better)
Prints one JSON object. The 43 kinds of damage come from https://github.com/Retro-Diffusion/pixel-bench (MIT), run apart."""
import argparse, importlib.util, io, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

MODS = {}


def load(path):
    if path not in MODS:
        spec = importlib.util.spec_from_file_location(f"pxw_{len(MODS)}", path)
        MODS[path] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(MODS[path])
    return MODS[path]


def drawn(seed, n):
    r = np.random.default_rng(seed)
    colour = lambda: tuple(int(v) for v in r.integers(0, 256, 3))
    im = Image.new("RGB", (n, n), colour())
    d = ImageDraw.Draw(im)
    for _ in range(int(r.integers(4, 10))):
        w, h = (int(v) for v in r.integers(3, n * 2 // 3, 2))
        x, y = (int(v) for v in r.integers(1, n - 2, 2))
        c = colour()
        shape = d.ellipse if r.random() < 0.6 else d.rectangle
        box = [x - w // 2, y - h // 2, x - w // 2 + w, y - h // 2 + h]
        shape(box, fill=c, outline=(20, 16, 30) if r.random() < 0.5 else None)
    return im


def job(t):
    kind, src, n, arg, quality, mods = t
    if kind == "drawn":
        size = round(n * arg)
        im = drawn(src, n).resize((size, size), Image.BILINEAR)
        if quality:
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=quality)
            im = Image.open(buf)
        a = np.array(im.convert("RGBA"))
    else:
        im = Image.open(src).convert("RGBA")
        r = np.random.default_rng(arg)
        if kind == "pictures":
            k = (1, 0.5, 0.75)[arg % 3]
            im = im.convert("RGB").resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).convert("RGBA")
        if min(im.size) < n:
            return None
        x, y = int(r.integers(0, im.width - n + 1)), int(r.integers(0, im.height - n + 1))
        a = np.array(im.crop((x, y, x + n, y + n)))
        if (a[..., 3] > 127).mean() < 0.3:
            return None
    found = [load(m).snap_auto(a)[1] for m in mods]
    if kind == "pictures":
        return kind, n, [i.get("pitch_source") in ("spectrum", "refit", "bent") for i in found]
    return kind, n, [(i["native"] == [n, n]) == (kind == "drawn") for i in found]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old"); p.add_argument("new")
    p.add_argument("--natives"); p.add_argument("--pictures")
    p.add_argument("--workers", type=int, default=12)
    a = p.parse_args()
    mods = (str(Path(a.old).resolve()), str(Path(a.new).resolve()))
    jobs = [("drawn", k, n, s, q, mods) for k in range(50) for n in (32, 48, 64) for s in (4.4, 6.4, 9) for q in (0, 70)]
    for kind, folder, sizes, per in (("natives", a.natives, (16, 24, 32, 48, 64), 4),
                                     ("pictures", a.pictures, (128, 256, 400), 3)):
        files = sorted(f for f in Path(folder).iterdir() if f.suffix.lower() in (".png", ".jpg")) if folder else []
        jobs += [(kind, str(f), n, k, 0, mods) for f in files for n in sizes for k in range(per)]
    with ProcessPoolExecutor(a.workers) as ex:
        rows = [r for r in ex.map(job, jobs, chunksize=8) if r]
    out = {}
    for kind, n in dict.fromkeys(r[:2] for r in rows):
        v = np.array([r[2] for r in rows if r[:2] == (kind, n)])
        name = {"drawn": "exact", "natives": "misread", "pictures": "false_grid"}[kind]
        out.setdefault(kind, {})[str(n)] = {"images": len(v), f"{name}_old": round(float(v[:, 0].mean()), 3),
                                            f"{name}_new": round(float(v[:, 1].mean()), 3)}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    sys.exit(main())
