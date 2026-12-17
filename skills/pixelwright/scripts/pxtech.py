"""pxtech: read pixel-art techniques off finished art, one image or a whole study set.

Input is art at its native pixels (pxfind.py --study writes those; any 1x sprite works). Per image it measures
what a pixel artist would note when studying a piece:

  palette    colours, and how many cover 90% of the pixels
  ramps      colours grouped by hue family into light-to-dark ramps; ramp length; hue shift along each ramp
             (degrees from darkest to lightest: positive = shadows cooler and lights warmer, the classic shift)
  outline    is the silhouette edge drawn (one dark colour = black/dark outline; several darker shades of the
             fill = selective outline, "selout"); share of edge pixels that are darker than the pixel inside
  dither     share of 2x2 windows that are a two-colour checkerboard (ordered dither, texture)
  aa         share of edge steps with an in-between colour (manual anti-aliasing)
  clusters   mean size of same-colour clusters (big flat shapes vs noisy detail); single-pixel orphans share
  contrast   value range (L*) and share of very dark and very light pixels

  python pxtech.py <image-or-dir>... [--json out.json] [--md out.md]

The aggregate (several images) gives medians and the spread, and lists each technique with the pieces that use
it most, so a harvest session can open the best examples first.
"""
import argparse
import colorsys
import json
import statistics as st
from pathlib import Path

import numpy as np
from PIL import Image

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
        darker = float((L[ok] < nb[ok] - 0.08).mean()) if ok.any() else 0.0
        ecols, ecnt = np.unique(codes[edge], return_counts=True)
        top = ecnt.max() / ecnt.sum()
        style = "none"
        if darker > 0.6:
            style = "single dark outline" if top > 0.6 else "selective outline (selout)"
        elif darker > 0.3:
            style = "partial outline"
        outline.update(darker_share=round(darker, 3), main_colour_share=round(float(top), 3), style=style)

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
        "outline": outline, "dither": round(dither, 4), "aa": round(aa, 3),
        "clusters": {"mean_size": round(float(sizes.mean()), 1), "orphans": round(float((sizes == 1).mean()), 3)},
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
    ok = [r for r in rows if "error" not in r]
    if not ok:
        return {}

    def med(get):
        v = [x for x in (get(r) for r in ok) if x is not None]
        return {"median": round(st.median(v), 3), "min": round(min(v), 3), "max": round(max(v), 3)} if v else None

    styles = {}
    for r in ok:
        styles[r["outline"].get("style", "n/a")] = styles.get(r["outline"].get("style", "n/a"), 0) + 1

    def top(key, n=5):
        return [Path(r["path"]).name for r in sorted(ok, key=key, reverse=True)[:n]]
    return {
        "images": len(ok),
        "colours": med(lambda r: r["palette"]["colours"]),
        "cover90": med(lambda r: r["palette"]["cover90"]),
        "ramp_length": med(lambda r: st.mean(x["length"] for x in r["ramps"]) if r["ramps"] else None),
        "hue_shift": med(lambda r: r["mean_hue_shift"]),
        "dither": med(lambda r: r["dither"]), "aa": med(lambda r: r["aa"]),
        "cluster_size": med(lambda r: r["clusters"]["mean_size"]),
        "outline_styles": styles,
        "best_examples": {
            "hue_shifted_ramps": top(lambda r: r["mean_hue_shift"] or -1e9),
            "dithering": top(lambda r: r["dither"]),
            "anti_aliasing": top(lambda r: r["aa"]),
            "tight_palette": top(lambda r: -r["palette"]["colours"]),
            "selout": [Path(r["path"]).name for r in ok if "selout" in r["outline"].get("style", "")][:5],
        },
    }


def to_md(agg, rows):
    out = ["# Pixel-art technique profile", "", f"{agg.get('images', 0)} images measured by pxtech.py.", "",
           "| Measure | Median | Range |", "|---|---|---|"]
    for k in ("colours", "cover90", "ramp_length", "hue_shift", "dither", "aa", "cluster_size"):
        v = agg.get(k)
        if v:
            out.append(f"| {k} | {v['median']} | {v['min']} to {v['max']} |")
    out += ["", "Outline styles: " + ", ".join(f"{k} {v}" for k, v in agg.get("outline_styles", {}).items()), "",
            "## Best examples per technique", ""]
    for k, v in agg.get("best_examples", {}).items():
        out.append(f"- {k.replace('_', ' ')}: " + (", ".join(v) if v else "none"))
    return "\n".join(out) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(prog="pxtech.py", description="read pixel-art techniques off native-pixel art")
    p.add_argument("paths", nargs="+")
    p.add_argument("--json", help="write per-image profiles and the aggregate here")
    p.add_argument("--md", help="write a short markdown report here")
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
    if len(rows) == 1:
        res["profile"] = rows[0]
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
