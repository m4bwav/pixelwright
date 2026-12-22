"""pxtech: read pixel-art techniques off finished art, one image or a whole study set.

Input is art at its native pixels (pxfind.py --study writes those; any 1x sprite works). Per image it measures
what a pixel artist would note when studying a piece:

  palette    colours, and how many cover 90% of the pixels
  ramps      colours grouped by hue family into light-to-dark ramps; ramp length; hue shift along each ramp
             (degrees from darkest to lightest: positive = shadows cooler and lights warmer, the classic shift);
             hue_step: degrees per step, each colour to its nearest darker neighbour, and the share over 20
  outline    is the silhouette edge drawn (one dark colour = black/dark outline; several darker shades of the
             fill = selective outline, "selout"); share of edge pixels that are darker than the pixel inside
  dither     share of 2x2 windows that are a two-colour checkerboard (ordered dither, texture)
  aa         share of edge steps with an in-between colour (manual anti-aliasing)
  clusters   mean size of same-colour clusters (big flat shapes vs noisy detail); single-pixel orphans share
  contrast   value range (L*) and share of very dark and very light pixels

--sheets DIR: one contact sheet per 6 animated sources (4 frames each, then a
red map of every pixel that changes); per-frame measures cannot see what
moves, so open every sheet (harvest item pixelart-motion-sheets, local folder). Provenance: hue_step from harvest item pixelart-hue-step (local study of a private pixel-art folder, 2026-12-17).

  python pxtech.py <image-or-dir>... [--json out.json] [--md out.md]

The aggregate (several images) gives medians and the spread, and lists each technique with the pieces that use
it most, so a harvest session can open the best examples first.
"""
import argparse
import colorsys
import json
import statistics as st
from pathlib import Path

try:
    import numpy as np
    from PIL import Image
except ImportError as e:  # pxw.py find and tech come through here too
    print(json.dumps({"ok": False, "error": f"missing dependency: {e}; install with: python -m pip install numpy pillow"}, indent=2))
    raise SystemExit(1)

EXTS = {".png", ".gif", ".bmp", ".webp"}


def _lum(rgb):
    return (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]) / 255.0


def _labels(codes):
    """4-connected same-colour clusters: sizes. Union-find over a small native image."""
    h, w = codes.shape
    par = np.arange(h * w)

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    flat = codes.ravel()
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if flat[i] < 0:
                continue
            for j in ((i + 1) if x + 1 < w else -1, (i + w) if y + 1 < h else -1):
                if j >= 0 and flat[j] == flat[i]:
                    a, b = find(i), find(j)
                    if a != b:
                        par[a] = b
    roots = [find(i) for i in range(h * w) if flat[i] >= 0]
    _, sizes = np.unique(roots, return_counts=True)
    return sizes


def _hue_sat(rgb):
    """hue in degrees and HSV saturation for an (..., 3) array of 0..255 values"""
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = np.where(mx - mn == 0, 1, mx - mn)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)


def hue_steps(cols, cnt, window=60):
    """hue change per step along a ramp, in degrees: each coloured palette entry is linked to its nearest
    darker neighbour (by hue, value and saturation; at least 0.04 darker, within `window` degrees), so a step
    is not capped by a hue family. Colours under 0.1% of the pixels are ignored (stray AA and noise)."""
    keep = cnt >= max(2, cnt.sum() * 0.001)
    hsv = []
    for c in cols[keep]:
        h, s, v = colorsys.rgb_to_hsv(((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255)
        if s >= 0.12 and v >= 0.08:
            hsv.append((v, h * 360, s))
    out = []
    for v, h, s in hsv:
        best = None
        for v2, h2, s2 in hsv:
            if v - v2 < 0.04:
                continue
            dh = (h - h2 + 180) % 360 - 180
            if abs(dh) > window:
                continue
            d = abs(dh) / 60 + (v - v2) * 2 + abs(s - s2)
            if best is None or d < best[0]:
                best = (d, abs(dh))
        if best:
            out.append(best[1])
    return out


SUSPECT_COLOURS = 256      # more distinct colours than this: likely a photo, a scan or a smoothed resize


def source_of(path):
    """one key per source picture: frames saved as name.f003.native.png share name"""
    import re
    return re.sub(r"(?:[.]f[0-9]+)?(?:[.]native)?$", "", Path(path).stem)


def profile(path):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)
    if max(a.shape[:2]) > 512:                           # a study copy is small; a big file is likely not native
        im.thumbnail((512, 512), Image.NEAREST)
        a = np.asarray(im)
    rgb, al = a[..., :3].astype(np.int32), a[..., 3] > 127
    codes = np.where(al, (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2], -1)
    vis = codes[al]
    if vis.size < 16:
        return {"path": str(path), "error": "too few opaque pixels"}
    cols, cnt = np.unique(vis, return_counts=True)
    order = np.argsort(cnt)[::-1]
    cover90 = int(np.searchsorted(np.cumsum(cnt[order]) / cnt.sum(), 0.9) + 1)

    # ramps: hue families of 30 degrees, greys apart; within a family sort by value
    fam = {}
    for c, n in zip(cols, cnt):
        r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        key = "grey" if s < 0.12 else int(((h * 360 + 15) % 360) // 30)
        fam.setdefault(key, []).append((v, h * 360, int(n)))
    ramps = []
    for k, items in fam.items():
        if len(items) < 3 or k == "grey":
            continue
        items.sort()
        dh = (items[-1][1] - items[0][1] + 180) % 360 - 180
        # toward yellow (60) in the lights counts positive, whichever side of it the ramp sits on
        towards = 1 if abs(((items[-1][1] - 60 + 180) % 360) - 180) < abs(((items[0][1] - 60 + 180) % 360) - 180) else -1
        ramps.append({"family": k * 30, "length": len(items), "hue_shift": round(abs(dh) * towards, 1),
                      "pixels": sum(i[2] for i in items)})
    ramps.sort(key=lambda r: -r["pixels"])
    steps = hue_steps(cols, cnt)

    L = _lum(rgb)
    # outline: opaque pixels next to transparency (or, with no alpha, to the most common colour = background)
    bgmask = ~al
    if not bgmask.any():
        bgmask = codes == cols[order[0]]
    fg = ~bgmask
    pad = np.pad(bgmask, 1, constant_values=True)
    edge = fg & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
    inner = fg & ~edge
    outline = {"edge_pixels": int(edge.sum())}
    if edge.sum() >= 8 and inner.sum() >= 8:
        # inward neighbour: the mean of the inner pixels around each edge pixel
        Lp = np.pad(np.where(inner, L, np.nan), 1, constant_values=np.nan)
        stk = np.stack([Lp[:-2, 1:-1], Lp[2:, 1:-1], Lp[1:-1, :-2], Lp[1:-1, 2:]])
        n = (~np.isnan(stk)).sum(axis=0)
        nb = np.where(n > 0, np.nansum(stk, axis=0) / np.maximum(n, 1), np.nan)
        ok = edge & ~np.isnan(nb)
        isdark = L < nb - 0.08
        darker = float(isdark[ok].mean()) if ok.any() else 0.0
        # selout: the edge is a darker tone of the colour inside it (same hue), not one ink colour, so a lit
        # side may be lighter; count edge pixels that are darker AND within 30 degrees of their inner hue
        Cp = np.pad(np.where(inner[..., None], rgb, 0).astype(np.float64), ((1, 1), (1, 1), (0, 0)))
        csum = Cp[:-2, 1:-1] + Cp[2:, 1:-1] + Cp[1:-1, :-2] + Cp[1:-1, 2:]
        nrgb = csum / np.maximum(n, 1)[..., None]
        h1, s1 = _hue_sat(rgb.astype(np.float64))
        h2, s2 = _hue_sat(nrgb)
        dh = np.abs((h1 - h2 + 180) % 360 - 180)
        tone = isdark & (s1 > 0.12) & (s2 > 0.12) & (dh < 30)
        same_hue = float(tone[ok].mean()) if ok.any() else 0.0
        ecols, ecnt = np.unique(codes[edge], return_counts=True)
        top = ecnt.max() / ecnt.sum()
        style = "none"
        if darker > 0.6 and top > 0.6:
            style = "single dark outline"
        elif same_hue > 0.35 and top <= 0.6:
            style = "selective outline (selout)"
        elif darker > 0.3:
            style = "partial outline"
        outline.update(darker_share=round(darker, 3), same_hue_darker=round(same_hue, 3),
                       main_colour_share=round(float(top), 3), style=style)

    # dither: 2x2 windows a-b / b-a with a != b
    c = codes
    w2 = (c[:-1, :-1] == c[1:, 1:]) & (c[:-1, 1:] == c[1:, :-1]) & (c[:-1, :-1] != c[:-1, 1:]) & (c[:-1, :-1] >= 0)
    dither = float(w2.mean())

    # aa: along rows, a pixel whose value lies strictly between its two neighbours, which differ by a lot
    l0, l1, l2 = L[:, :-2], L[:, 1:-1], L[:, 2:]
    big = np.abs(l2 - l0) > 0.25
    between = big & (np.minimum(l0, l2) + 0.05 < l1) & (l1 < np.maximum(l0, l2) - 0.05) \
        & (codes[:, 1:-1] != codes[:, :-2]) & (codes[:, 1:-1] != codes[:, 2:])
    aa = float(between.sum() / max(1, big.sum()))

    sizes = _labels(np.where(fg, codes, -1))
    return {
        "path": str(path), "size": [int(a.shape[1]), int(a.shape[0])],
        "palette": {"colours": int(len(cols)), "cover90": cover90},
        "ramps": ramps[:6], "ramp_count": len(ramps),
        "mean_hue_shift": round(st.mean(r["hue_shift"] for r in ramps), 1) if ramps else None,
        "hue_step": ({"median": round(st.median(steps), 1), "max": round(max(steps), 1),
                      "over20": round(sum(x > 20 for x in steps) / len(steps), 3), "steps": len(steps)}
                     if steps else None),
        "outline": outline, "dither": round(dither, 4), "aa": round(aa, 3),
        "clusters": {"mean_size": round(float(sizes.mean()), 1) if len(sizes) else 0.0,
                     "orphans": round(float((sizes == 1).mean()), 3) if len(sizes) else 0.0},
        "contrast": {"L_range": round(float(L[fg].max() - L[fg].min()), 3) if fg.any() else 0,
                     "dark": round(float((L[fg] < 0.15).mean()), 3) if fg.any() else 0,
                     "light": round(float((L[fg] > 0.85).mean()), 3) if fg.any() else 0},
    }


def files(paths):
    for t in map(Path, paths):
        if t.is_file():
            yield t
        else:
            yield from sorted(p for p in t.rglob("*") if p.suffix.lower() in EXTS and p.is_file())


def aggregate(rows):
    """medians and best examples over sources, not frames: each animation counts once (its first frame for the
    medians, its strongest frame for a best-example list), and pictures with more than SUSPECT_COLOURS colours
    are set aside, since they are rarely native pixel art"""
    good = [r for r in rows if "error" not in r]
    if not good:
        return {}
    suspect = {source_of(r["path"]) for r in good if r["palette"]["colours"] > SUSPECT_COLOURS}
    good = [r for r in good if source_of(r["path"]) not in suspect]
    first = {}
    for r in good:
        first.setdefault(source_of(r["path"]), r)
    ok = list(first.values())
    if not ok:
        return {"images": 0, "frames": 0, "suspect_sources": len(suspect)}

    def med(get):
        v = [x for x in (get(r) for r in ok) if x is not None]
        return {"median": round(st.median(v), 3), "min": round(min(v), 3), "max": round(max(v), 3)} if v else None

    # motion: share of pixels that differ between a source's first two frames (stills have none)
    byk = {}
    for r in good:
        byk.setdefault(source_of(r["path"]), []).append(r["path"])
    motion = {}
    for k, ps in byk.items():
        if len(ps) > 1:
            ps = sorted(ps)
            a0, a1 = (np.asarray(Image.open(q).convert("RGB")) for q in ps[:2])
            if a0.shape == a1.shape:
                motion[k] = (float((a0 != a1).any(-1).mean()), Path(ps[0]).name)
    styles = {}
    for r in ok:
        styles[r["outline"].get("style", "n/a")] = styles.get(r["outline"].get("style", "n/a"), 0) + 1

    def top(key, n=5, keep=lambda r: True):
        out, seen = [], set()
        for r in sorted((r for r in good if keep(r)), key=key, reverse=True):
            k = source_of(r["path"])
            if k not in seen:
                seen.add(k)
                out.append(Path(r["path"]).name)
        return out[:n]
    return {
        "images": len(ok), "frames": len(good), "suspect_sources": len(suspect),
        "colours": med(lambda r: r["palette"]["colours"]),
        "cover90": med(lambda r: r["palette"]["cover90"]),
        "ramp_length": med(lambda r: st.mean(x["length"] for x in r["ramps"]) if r["ramps"] else None),
        "hue_shift": med(lambda r: r["mean_hue_shift"]),
        "hue_step": med(lambda r: r["hue_step"]["median"] if r.get("hue_step") else None),
        "hue_step_over20": med(lambda r: r["hue_step"]["over20"] if r.get("hue_step") else None),
        "dither": med(lambda r: r["dither"]), "aa": med(lambda r: r["aa"]),
        "cluster_size": med(lambda r: r["clusters"]["mean_size"]),
        "outline_styles": styles,
        "animated_sources": sum(1 for v, _ in motion.values() if v > 0),
        "best_examples": {
            "hue_shifted_ramps": top(lambda r: r["mean_hue_shift"] or -1e9),
            "dithering": top(lambda r: r["dither"]),
            "anti_aliasing": top(lambda r: r["aa"]),
            "tight_palette": top(lambda r: -r["palette"]["colours"], keep=lambda r: r["palette"]["colours"] >= 4),
            "selout": top(lambda r: r["outline"].get("same_hue_darker", 0),
                          keep=lambda r: "selout" in r["outline"].get("style", "")),
        },
    }


def to_md(agg, rows):
    out = ["# Pixel-art technique profile", "", (f"{agg.get('images', 0)} pictures measured by pxtech.py ({agg.get('frames', 0)} frames; "
            f"{agg.get('suspect_sources', 0)} set aside with over {SUSPECT_COLOURS} colours)."), "",
           "| Measure | Median | Range |", "|---|---|---|"]
    for k in ("colours", "cover90", "ramp_length", "hue_shift", "hue_step", "hue_step_over20", "dither", "aa", "cluster_size"):
        v = agg.get(k)
        if v:
            out.append(f"| {k} | {v['median']} | {v['min']} to {v['max']} |")
    out += ["", "Outline styles: " + ", ".join(f"{k} {v}" for k, v in agg.get("outline_styles", {}).items()), "",
            "## Best examples per technique", ""]
    for k, v in agg.get("best_examples", {}).items():
        out.append(f"- {k.replace('_', ' ')}: " + (", ".join(v) if v else "none"))
    return "\n".join(out) + "\n"


def sheets(paths, out, per=6, frames=4, cell=200):
    """contact sheets of every animated source: a row per source, `frames` frames spread over its loop"""
    byk = {}
    for f in files(paths):
        byk.setdefault(source_of(f), []).append(f)
    anim = sorted((k, sorted(v)) for k, v in byk.items() if len(v) > 1)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for n in range(0, len(anim), per):
        part = anim[n:n + per]
        sheet = Image.new("RGB", (cell * (frames + 1), cell * len(part)), (40, 40, 40))
        for r, (k, ps) in enumerate(part):
            pick = [ps[round(j * (len(ps) - 1) / max(1, frames - 1))] for j in range(frames)]
            for c, q in enumerate(pick):
                im = Image.open(q).convert("RGB")
                im.thumbnail((cell, cell), Image.NEAREST)
                sheet.paste(im, (c * cell, r * cell))
            # last column: every pixel that changes anywhere in the loop, red on a dimmed first frame, so
            # small movers (rain, lamps, stars) show even when four frames look alike
            arrs = [np.asarray(Image.open(q).convert("RGB")) for q in ps]
            if all(x.shape == arrs[0].shape for x in arrs):
                moved = np.zeros(arrs[0].shape[:2], bool)
                for x in arrs[1:]:
                    moved |= (x != arrs[0]).any(-1)
                d = (arrs[0] * 0.35).astype(np.uint8)
                d[moved] = (255, 40, 40)
                im = Image.fromarray(d)
                im.thumbnail((cell, cell), Image.NEAREST if moved.mean() > 0.02 else Image.BOX)
                sheet.paste(im, (frames * cell, r * cell))
        f = out / f"motion-{n // per + 1:02d}.png"
        sheet.save(f)
        made.append({"sheet": str(f), "sources": [k for k, _ in part]})
    return made


def main(argv=None):
    p = argparse.ArgumentParser(prog="pxtech.py", description="read pixel-art techniques off native-pixel art")
    p.add_argument("paths", nargs="+")
    p.add_argument("--json", help="write per-image profiles and the aggregate here")
    p.add_argument("--md", help="write a short markdown report here")
    p.add_argument("--sheets", help="write contact sheets of every animated source to this folder")
    a = p.parse_args(argv)
    rows = []
    for f in files(a.paths):
        try:
            rows.append(profile(f))
        except Exception as e:  # noqa: BLE001 - one bad file is reported, the rest finish
            rows.append({"path": str(f), "error": str(e)[:200]})
    agg = aggregate(rows)
    res = {"ok": True, "images": len(rows), "aggregate": agg}
    if a.json:
        Path(a.json).write_text(json.dumps({"aggregate": agg, "images": rows}, indent=1), encoding="utf-8")
    if a.md:
        Path(a.md).write_text(to_md(agg, rows), encoding="utf-8")
    if a.sheets:
        res["sheets"] = sheets(a.paths, a.sheets)
    if len(rows) == 1:
        res["profile"] = rows[0]
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
