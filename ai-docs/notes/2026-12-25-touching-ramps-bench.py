"""Which colour is the next step of a ramp: by lightness, hue and chroma alone (`ramp_step`), or also by what touches?

    python ai-docs/notes/2026-12-25-touching-ramps-bench.py

Drawn sprites: 3 to 6 round or boxy parts, each shaded in bands with a ramp of its own of 3 to 5 steps; half of the parts take
a hue close to an earlier part's, half of the sprites have one dark outline. For every colour the true next lighter and
darker step is known (the end of a ramp has none). Prints % of the steps right, for seeds to tune on and for others."""
import importlib.util
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("pxw", Path(__file__).resolve().parents[2] / "skills/pixelwright/scripts/pxw.py")
px = importlib.util.module_from_spec(spec)
spec.loader.exec_module(px)


def sprite(r, n=48):
    a, ramps, bases = np.zeros((n, n, 4), np.uint8), [], []
    y, x = np.mgrid[0:n, 0:n].astype(float)
    whole = np.zeros((n, n), bool)
    for _ in range(int(r.integers(3, 7))):
        if bases and r.random() < .5:
            base = np.clip(bases[int(r.integers(len(bases)))] + r.integers(-34, 35, 3), 20, 235)
        else:
            base = r.integers(50, 220, 3)
        bases.append(base)
        k = int(r.integers(3, 6))
        ramp = np.array([px.parse_rgb(px._hex(c)) for c in px.hue_ramp(base.astype(np.uint8), k, float(r.uniform(0, 35)))], np.uint8)
        cy, cx = r.uniform(12, 36, 2)
        sy, sx = r.uniform(5, 13, 2)
        v, u = (y - cy) / sy, (x - cx) / sx
        if r.random() < .6:
            m = u * u + v * v < 1
            light = -.5 * v - .4 * u + .75 * np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
        else:
            m = np.maximum(abs(u), abs(v)) < 1
            light = -.6 * v - .4 * u
        lo, hi = light[m].min(), light[m].max() + 1e-6
        a[m, :3] = ramp[((light[m] - lo) / (hi - lo) * k).astype(int)]
        a[m, 3] = 255
        whole |= m
        ramps.append([tuple(c) for c in ramp.tolist()])
    if r.random() < .5:
        p = np.pad(whole, 1)
        ring = whole & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
        a[ring, :3] = (24, 20, 30)
    return a, ramps


def truth(a, ramps):
    """{colour: (next darker or None, next lighter or None)} among the colours that are on the sprite."""
    there = set(map(tuple, px.opaque_colours(a).tolist()))
    res, seen = {}, {}
    for q in ramps:
        q = [c for c in q if c in there]
        for i, c in enumerate(q):
            seen[c] = seen.get(c, 0) + 1
            res[c] = (q[i - 1] if i else None, q[i + 1] if i + 1 < len(q) else None)
    return {c: v for c, v in res.items() if seen[c] == 1}


def touches(a, pal):
    """Share of each colour's border, transparent excluded, that it has with each other colour."""
    n, ix = len(pal), np.full(a.shape[:2], -1)
    for i, c in enumerate(pal):
        ix[(a[..., 3] > 0) & (a[..., :3] == c).all(-1)] = i
    t = np.zeros((n, n))
    for p, q in ((ix[:, :-1], ix[:, 1:]), (ix[:-1], ix[1:])):
        m = (p >= 0) & (q >= 0) & (p != q)
        np.add.at(t, (p[m], q[m]), 1)
        np.add.at(t, (q[m], p[m]), 1)
    return t / np.maximum(t.sum(1, keepdims=True), 1)


def by_touch(pal, t, i, up, bonus, stop, near):
    """`ramp_step`'s cost less a bonus for the shared border; no step when the best costs more than `stop`, or when the way
    back from there has a target better by more than `near`."""
    lab = px.oklab(pal)

    def costs(i, up):
        dl = lab[:, 0] - lab[i, 0]
        c = 3 * np.hypot(*(lab[:, 1:] - lab[i, 1:]).T) + abs(dl) - bonus * np.sqrt(t[i] * t[:, i])
        return np.where(dl > .02 if up else dl < -.02, c, np.inf)
    c = costs(i, up)
    j = int(c.argmin())
    if c[j] >= stop:
        return i
    back = costs(j, not up)
    return j if back[i] <= back.min() + near else i


def score(seeds, step, table=None):
    right = inner = ends = n_in = n_end = 0
    for s in seeds:
        a, ramps = sprite(np.random.default_rng(s))
        pal = px.opaque_colours(a)
        t, rows = (table or touches)(a, pal), {tuple(c): i for i, c in enumerate(pal.tolist())}
        for c, (dark, lite) in truth(a, ramps).items():
            i = rows[c]
            for up, want in ((True, lite), (False, dark)):
                hit = step(pal, t, i, up) == (rows[want] if want else i)
                if want:
                    inner, n_in = inner + hit, n_in + 1
                else:
                    ends, n_end = ends + hit, n_end + 1
    return round(100 * inner / n_in, 1), round(100 * ends / n_end, 1), round(100 * (inner + ends) / (n_in + n_end), 1)


def old(pal, t, i, up):
    c = px.ramp_step(pal, pal[i], 1 if up else -1)
    return int((pal == c).all(-1).argmax())


if __name__ == "__main__":
    tune, held, no = range(0, 150), range(2000, 2200), np.inf
    way = lambda *k: lambda p, t, i, up: by_touch(p, t, i, up, *k)
    print("next step right inside a ramp, no step at its end, both (%)")
    print("ramp_step: tune", score(tune, old), "held", score(held, old))
    rows = sorted(((score(tune, way(b, s, n))[2], b, s, n) for b in (.4, .8, 1.2) for s in (.25, .4, no) for n in (0, .05, .1, .2, no)),
                  reverse=True)
    print("best on tune (score, bonus, stop, near):", rows[:4])
    for k in ((0, .4, no), (1.2, no, no), (1.2, .4, no), (0, .4, .05), (1.2, .4, .05)):
        print("bonus %s stop %s near %s: held" % k, score(held, way(*k)))
    print("as shipped: held", score(held, lambda p, t, i, up: px.touch_step(p, t, i, 1 if up else -1), lambda a, p: px.colour_touches([a], p)))
