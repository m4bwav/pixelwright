"""pxfind: find pixel art in a folder (stills and animated GIF/WebP) and lay it out for technique study.

The detector is the one photowright's `pixelart` uses (same author; both repos keep a copy so neither needs the
other): edge energy on an integer k-grid or a Fourier period for fractional scales, block purity against
screentone, edge hardness against JPEG tiles and smooth upscales, colour count at art size; 1x art below 1024 px.
Pixelwright's side is --study DIR: each hit is snapped back to its native pixels with pxw's snap (one pixel per
block), up to 4 frames of an animation, and listed in study.json with scale, colour count and top palette, so a
later session can read techniques (palette size, ramps, outlines, dithering, frame counts) from the art itself.

  python pxfind.py <dir-or-file>... [--threshold 0.75] [--study DIR] [--move-to DIR --apply] [--report r.json]
"""
# harvestwright: pixelart-neon-rain local private folder - 2026-12-18 (video frames; written fresh)
import argparse
import json
import shutil
import sys
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageSequence
except ImportError as e:  # pxw.py find and tech come through here too
    print(json.dumps({"ok": False, "error": f"missing dependency: {e}; install with: python -m pip install numpy pillow"}, indent=2))
    raise SystemExit(1)

VIDEO_EXTS = {".mp4", ".webm", ".mov", ".mkv", ".m4v", ".avi"}
EXTS = {".png", ".jpg", ".jpeg", ".jfif", ".webp", ".gif", ".bmp", ".tif", ".tiff"} | VIDEO_EXTS
# Videos are read as 4 frames through ffmpeg. Codec blur smears the blocks, so a pixel-art video often scores low:
# every video is listed under "videos" in the result for a look by eye (a 2026-12 run had missed all of them).
CROP = 768          # analyse at most this many px per side (centre crop, full resolution: no resampling)
MAX_K = 16
FRAC_MIN = 0.15     # share of edge-profile power in one period's peak that counts as a grid
NATIVE_MAX = 512     # long edge above this: only the upscaled (grid) test can say yes (1x hits above it were
                     # nearly all ink drawings, comics and flags in a 32k-wallpaper run)


def _frames(im, n=4):
    count = getattr(im, "n_frames", 1)
    if count <= 1:
        yield im.convert("RGB")
        return
    idx = sorted({int(i * count / n) for i in range(n)})
    for i, fr in enumerate(ImageSequence.Iterator(im)):
        if i in idx:
            yield fr.convert("RGB")
        if i >= idx[-1]:
            break


def _crop(a):
    h, w = a.shape[:2]
    y0, x0 = max(0, (h - CROP) // 2), max(0, (w - CROP) // 2)
    return a[y0:y0 + CROP, x0:x0 + CROP]


def grid_scale(a):
    """Best block size k and how strongly edges sit on a k-grid (0..1) for each axis, combined."""
    g = a.astype(np.float32).mean(axis=2)
    best = (1, 0.0)
    for axis in (1, 0):
        d = np.abs(np.diff(g, axis=axis))
        prof = d.sum(axis=0 if axis == 1 else 1)          # edge energy per column (axis 1) or row
        tot = prof.sum()
        if tot <= 0 or prof.size < 32:
            return 1, 0.0
        res = {}
        for k in range(2, MAX_K + 1):
            n = prof.size - prof.size % k
            if n < 8 * k:
                break
            ph = prof[:n].reshape(-1, k).sum(axis=0)       # energy at each phase of the grid
            on = ph.max() / ph.sum()                       # share on the best phase
            # rescale: 1/k (no grid) -> 0, 1 (all edges on grid) -> 1
            res[k] = (on - 1 / k) / (1 - 1 / k)
        if not res:
            return 1, 0.0
        res_axis = res
        if axis == 1:
            rx = res_axis
        else:
            ry = res_axis
    ks = [k for k in rx if k in ry]
    if not ks:
        return 1, 0.0
    comb = {k: min(rx[k], ry[k]) for k in ks}
    # divisors of the true block size catch every edge too (a 4-grid is also a 2-grid); multiples do not:
    # take the largest k within 90% of the best
    top = max(comb.values())
    k = max(k for k in ks if comb[k] >= 0.9 * top)
    return k, float(comb[k])


def fractional_scale(a):
    """Non-integer nearest-neighbour scale (2.5x, 3.33x): edges recur with a fractional period.
    Returns (period, strength) where strength is the share of the edge profile's AC power in the
    peak bin and its first harmonic, worst of the two axes."""
    g = a.astype(np.float32).mean(axis=2)
    res = []
    for axis in (1, 0):
        prof = np.abs(np.diff(g, axis=axis)).sum(axis=0 if axis == 1 else 1)
        prof = prof - prof.mean()
        n = prof.size
        if n < 64:
            return 1.0, 0.0
        P = np.abs(np.fft.rfft(prof * np.hanning(n))) ** 2
        f = np.fft.rfftfreq(n)
        band = (f > 1 / MAX_K) & (f < 1 / 1.4)
        if not band.any() or P[1:].sum() <= 0:
            return 1.0, 0.0
        i = int(np.argmax(np.where(band, P, 0)))
        peak = P[max(0, i - 1):i + 2].sum()
        res.append((1 / f[i], float(peak / P[1:].sum())))
    per = (res[0][0] + res[1][0]) / 2
    if abs(res[0][0] - res[1][0]) > 0.15 * per:            # axes disagree: not a pixel grid
        return per, 0.0
    return per, min(r[1] for r in res)


def block_purity(a, per):
    """Nearest-neighbour scaling by `per` makes at least 1 - 1/per of neighbour pairs identical (the pairs
    inside a block). Returns the share of near-equal pairs over that floor, worst axis, capped at 1.
    Upscaled pixel art is ~1 (JPEG noise lowers it a little); screentone and halftone fall well below."""
    g = a.astype(np.int16)
    need = 1 - 1 / per
    worst = 1.0
    for axis in (1, 0):
        d = np.abs(np.diff(g, axis=axis)).max(axis=2)
        worst = min(worst, float((d <= 6).mean()) / need)
    return min(1.0, worst)


def native_stats(a):
    """Colour count and edge hardness of an image read at its art resolution."""
    q = (a >> 3).astype(np.int32)
    codes = (q[..., 0] << 10) | (q[..., 1] << 5) | q[..., 2]
    vals, counts = np.unique(codes, return_counts=True)
    order = np.sort(counts)[::-1]
    cover = np.cumsum(order) / order.sum()
    colours95 = int(np.searchsorted(cover, 0.95) + 1)       # colours that cover 95% of pixels
    g = a.astype(np.int16)
    dx = np.abs(np.diff(g, axis=1)).max(axis=2)
    dy = np.abs(np.diff(g, axis=0)).max(axis=2)
    d = np.concatenate([dx.ravel(), dy.ravel()])
    equal = float((d <= 3).mean())
    soft = float(((d > 3) & (d < 24)).mean())               # small steps: gradients, AA, noise
    hard = float((d >= 24).mean())
    hardness = hard / (hard + soft + 1e-9)
    return colours95, equal, hardness


def score_array(a, full_size=None):
    a = _crop(np.asarray(a, np.uint8))
    h, w = a.shape[:2]
    if h < 16 or w < 16:
        return {"score": 0.0, "kind": "too-small"}
    k, grid = grid_scale(a)
    kind_int = True
    if k > 1 and grid >= 0.35:
        hh, ww = (h // k) * k, (w // k) * k
        y0, x0 = _grid_phase(a, k)
        small = a[y0:hh - k + y0:k, x0:ww - k + x0:k] if hh > k and ww > k else a[::k, ::k]
        colours, equal, hardness = native_stats(small)
        s = 0.55 * min(1.0, grid / 0.7) + 0.25 * _colour_term(colours) + 0.20 * hardness
        s *= _hard_gate(hardness)
        pur = block_purity(a, k if kind_int else per)
        s *= 1.0 if pur >= 0.6 else max(0.0, pur / 0.6)
        return {"score": round(s, 3), "kind": "upscaled", "scale": k, "grid": round(grid, 3),
                "colours95": colours, "flat": round(equal, 3), "hardness": round(hardness, 3), "purity": round(pur, 3)}
    kind_int = False
    per, fstr = fractional_scale(a)
    if fstr >= FRAC_MIN:
        ys = np.floor(np.arange(per / 2, h, per)).astype(int)
        xs = np.floor(np.arange(per / 2, w, per)).astype(int)
        small = a[np.ix_(ys, xs)]
        colours, equal, hardness = native_stats(small)
        s = 0.55 * min(1.0, fstr / (2 * FRAC_MIN)) + 0.25 * _colour_term(colours) + 0.20 * hardness
        s *= _hard_gate(hardness)
        pur = block_purity(a, k if kind_int else per)
        s *= 1.0 if pur >= 0.6 else max(0.0, pur / 0.6)
        return {"score": round(s, 3), "kind": "upscaled", "scale": round(per, 2), "grid": round(fstr, 3),
                "colours95": colours, "flat": round(equal, 3), "hardness": round(hardness, 3), "purity": round(pur, 3)}
    colours, equal, hardness = native_stats(a)
    if max(full_size or (w, h)) > NATIVE_MAX:          # 1x pixel art this large is rare; photos and flat
        return {"score": round(min(0.3, grid), 3), "kind": "none", "scale": 1, "grid": round(grid, 3),
                "colours95": colours}                  # vector art would swamp the hits
    s = 0.40 * _colour_term(colours) + 0.30 * hardness + 0.30 * min(1.0, equal / 0.6)
    if hardness < 0.6:                                 # soft steps everywhere: anti-aliased or painted
        s *= 0.6
    if hardness < 0.85 or colours > 64:               # 1x needs crisp edges and a small palette to count
        s *= 0.75
    return {"score": round(s * 0.95, 3), "kind": "native", "scale": 1, "grid": round(grid, 3),
            "colours95": colours, "flat": round(equal, 3), "hardness": round(hardness, 3)}


def _grid_phase(a, k):
    g = a.astype(np.float32).mean(axis=2)
    out = []
    for axis in (0, 1):
        d = np.abs(np.diff(g, axis=axis)).sum(axis=1 - axis)
        n = d.size - d.size % k
        ph = d[:n].reshape(-1, k).sum(axis=0)
        out.append((int(ph.argmax()) + 1) % k)              # block starts just after an edge
    return out[0], out[1]


def _hard_gate(h):
    """Blocks with soft insides are JPEG 8x8 tiles or a smooth upscale of a painting, not pixel art."""
    return 1.0 if h >= 0.35 else 0.5 + h / 0.7


def _colour_term(c):
    if c <= 32:
        return 1.0
    if c >= 512:
        return 0.0
    return float(1 - (np.log2(c) - 5) / 4)


def video_frames(path, n=4):
    """n RGB frames spread over a video, via ffmpeg/ffprobe on PATH. Raises RuntimeError without them."""
    import subprocess
    import tempfile
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        raise RuntimeError("video needs ffmpeg and ffprobe on PATH")
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip()
    dur = float(out) if out.replace(".", "", 1).isdigit() else 1.0
    frames = []
    with tempfile.TemporaryDirectory() as td:
        for i in range(n):
            o = Path(td, f"f{i}.png")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * (i + 0.5) / n:.3f}", "-i", str(path),
                            "-frames:v", "1", str(o)], capture_output=True, stdin=subprocess.DEVNULL)
            if o.exists():
                with Image.open(o) as im:
                    frames.append(im.convert("RGB"))
    if not frames:
        raise RuntimeError("ffmpeg read no frames")
    return frames


def score_file(path):
    if Path(path).suffix.lower() in VIDEO_EXTS:
        frs = video_frames(path)
        best = None
        for fr in frs:
            r = score_array(fr, fr.size)
            if best is None or r["score"] > best["score"]:
                best = r
        best["frames"] = len(frs)
        best["video"] = True
        return best
    with Image.open(path) as im:
        frames = getattr(im, "n_frames", 1)
        best = None
        for fr in _frames(im):
            r = score_array(fr, im.size)
            if best is None or r["score"] > best["score"]:
                best = r
    best["frames"] = frames
    return best


def iter_files(paths, exclude=()):
    ex = [Path(e).resolve() for e in exclude if e]
    for t in map(Path, paths):
        files = [t] if t.is_file() else sorted(t.rglob("*"))
        for p in files:
            if p.is_file() and p.suffix.lower() in EXTS:
                rp = p.resolve()
                if not any(e == rp or e in rp.parents for e in ex):
                    yield (t if t.is_dir() else t.parent), p


class _Null:
    def __enter__(self):
        return None

    def __exit__(self, *a):
        return False


def study(path, dest, info):
    """Native-pixel copies of a hit: up to 4 frames, snapped with pxw's snap at the detected scale."""
    sys.path.insert(0, str(Path(__file__).parent))
    import pxw
    dest.mkdir(parents=True, exist_ok=True)
    outs = []
    if Path(path).suffix.lower() in VIDEO_EXTS:
        sc = info.get("scale", 1) or 1
        frs = video_frames(path)
        for i, fr in enumerate(frs):
            a = np.asarray(fr.convert("RGBA"), np.uint8)
            img = pxw.snap_with_fallback(a, float(sc))[0] if sc > 1 else a
            o = dest / f"{path.stem}.f{i:03d}.native.png"
            Image.fromarray(img).save(o)
            outs.append(o)
        n = len(frs)
    else:
        n = None
    with (Image.open(path) if n is None else _Null()) as im:
        n = n if n is not None else getattr(im, "n_frames", 1)
        idx = sorted({int(i * n / 4) for i in range(min(4, n))})
        for i, fr in enumerate(ImageSequence.Iterator(im) if im is not None else ()):
            if i in idx:
                a = np.asarray(fr.convert("RGBA"), np.uint8)
                sc = info.get("scale", 1) or 1
                img = pxw.snap_with_fallback(a, float(sc))[0] if sc > 1 else a
                o = dest / f"{path.stem}{'' if n == 1 else f'.f{i:03d}'}.native.png"
                Image.fromarray(img).save(o)
                outs.append(o)
            if i >= idx[-1]:
                break
    with Image.open(outs[0]) as im0:
        size = list(im0.size)
        flat = np.asarray(im0.convert("RGB")).reshape(-1, 3)
    cols, cnt = np.unique(flat, axis=0, return_counts=True)
    top = cols[np.argsort(cnt)[::-1][:32]]
    return {"native": [str(o) for o in outs], "native_size": size, "frames_total": n,
            "colours": int(len(cols)), "palette_top32": ["#%02x%02x%02x" % tuple(int(v) for v in c) for c in top]}


def main(argv=None):
    p = argparse.ArgumentParser(prog="pxfind.py", description="find pixel art in a folder; study copies at native size")
    p.add_argument("paths", nargs="+")
    p.add_argument("--threshold", type=float, default=0.75)
    p.add_argument("--study", help="write native-pixel copies of the hits and study.json here")
    p.add_argument("--move-to", help="move hits here (subfolders kept); dry run unless --apply")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--report", help="every file's score and signals as JSON")
    a = p.parse_args(argv)
    rows, hits = [], []
    for root, f in iter_files(a.paths, [a.move_to, a.study]):
        try:
            r = score_file(f)
        except Exception as e:  # noqa: BLE001 - a bad file is reported, the rest finish
            r = {"score": 0.0, "kind": "error", "error": str(e)[:200]}
        r["score"] = float(r["score"])
        r.update(path=str(f), root=str(root))
        rows.append(r)
        if r["score"] >= a.threshold:
            hits.append(r)
    if a.study:
        sd = Path(a.study)
        for r in hits:
            try:
                r["study"] = study(Path(r["path"]), sd / Path(r["path"]).relative_to(r["root"]).parent, r)
            except Exception as e:  # noqa: BLE001
                r["study"] = {"error": str(e)[:200]}
        sd.mkdir(parents=True, exist_ok=True)
        (sd / "study.json").write_text(json.dumps(hits, indent=1), encoding="utf-8")
    moves = []
    if a.move_to:
        for r in hits:
            src = Path(r["path"])
            moves.append({"from": str(src), "to": str(Path(a.move_to) / src.relative_to(r["root"]))})
        if a.apply:
            for m in moves:
                if not Path(m["to"]).exists():
                    Path(m["to"]).parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(m["from"], m["to"])
            Path(a.move_to, "pixelart-moves.json").write_text(json.dumps({"moves": moves}, indent=1), encoding="utf-8")
    if a.report:
        Path(a.report).write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(json.dumps({"ok": True, "scanned": len(rows), "hits": len(hits), "threshold": a.threshold,
                      ("moved" if a.apply else "would_move"): len(moves),
                      "items": [{"score": r["score"], "scale": r.get("scale"), "path": r["path"],
                                 "study": r.get("study", {}).get("native_size")} for r in hits],
                      "videos": [{"score": r["score"], "path": r["path"]} for r in rows
                                 if r.get("video") and r["score"] < a.threshold],
                      "videos_note": "codec blur lowers video scores: look at these by eye"}, indent=1))


if __name__ == "__main__":
    main()
