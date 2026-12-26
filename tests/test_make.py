# harvestwright: luckystrike-marks-place https://www.theluckystrike.co.uk/writing/marks-place blog - 2026-12-22 (TestIsoOrder)
# harvestwright: 1yj8lh0 https://www.reddit.com/r/ClaudeGameDev/comments/1yj8lh0/how_im_building_my_game_with_claude_code_and_my/ tier - 2026-12-14 (TouchupTest)
# Provenance: harvested from https://www.slynyrd.com/pixelblog-catalogue (items slynyrd-color-light, slynyrd-projection, slynyrd-scene-studies, slynyrd-tiles-env, slynyrd-animation, slynyrd-sprites-scale), methods written fresh
# harvestwright: sg-chroma-alpha https://github.com/aldegad/sprite-gen/blob/main/docs/chroma-alpha.md tier - 2026-12-03 (TestMeasuredKey)
# harvestwright: sg-pixel-unfake https://github.com/aldegad/sprite-gen/blob/main/docs/pixel-unfake.md tier - 2026-12-03 (TestRunLength)
# harvestwright: grimoire-antialias https://medium.com/pixel-grimoire/how-to-start-making-pixel-art-4-ff4bfcd2d085 blog - 2026-12-05 (TestGrimoire)
# harvestwright: palette-snapper https://github.com/Hugo-Dz/spritefusion-palette-snapper repo - 2026-12-11 (merge_reduce tests)
# harvestwright: xikhar-pixelcore https://github.com/xikhar/pixelcore tier - 2026-12-15 (TestSnapShift)
# harvestwright: grimoire-color https://medium.com/pixel-grimoire/how-to-start-making-pixel-art-6-a74f562a4056 blog - 2026-12-05 (TestGrimoire)
# harvestwright: grimoire-lines https://medium.com/pixel-grimoire/how-to-start-making-pixel-art-7-e504bfa4ddf2 blog - 2026-12-05 (TestGrimoire)
"""Offline tests for pxw.py's make commands (snap, bg, palette, clean, crop, tile, make). Fixtures are drawn in code;
nothing is downloaded and no image is committed.

Run from the repository root: python tests/test_make.py
"""
import io
import json
import math
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import unittest.mock
import warnings
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PXW = ROOT / "skills" / "pixelwright" / "scripts" / "pxw.py"
SHIM = ROOT / "skills" / "pixelwright-animate" / "scripts" / "sw.py"
sys.path.insert(0, str(PXW.parent))
import pxw  # noqa: E402

INK = [24, 20, 37]
RED = [190, 38, 51]
PINK = [224, 111, 139]
GLASS = [178, 220, 239]
CORK = [164, 100, 34]
SKY = [120, 170, 230]


def draw_sprite():
    """A 16x16 potion: cork, glass neck, round red body with a pink highlight, a one-pixel dark outline, clear
    background. No orphan pixels, so cleaning leaves it alone."""
    a = np.zeros((16, 16, 4), np.uint8)
    yy, xx = np.mgrid[0:16, 0:16]
    body = (yy - 10) ** 2 + (xx - 7.5) ** 2 <= 30
    a[body] = INK + [255]
    a[((yy - 10) ** 2 + (xx - 7.5) ** 2 <= 18)] = RED + [255]
    a[8:10, 4:6] = PINK + [255]
    a[2:6, 5:11] = INK + [255]
    a[3:6, 6:10] = GLASS + [255]
    a[1:3, 6:10] = CORK + [255]
    a[0, 6:10] = INK + [255]
    return a


def upscale(a, s, offset=0, bg=None, pad=0):
    """Nearest upscale by s on a canvas, shifted by offset, on a solid background (or transparent)."""
    big = np.repeat(np.repeat(a, s, 0), s, 1)
    h, w = big.shape[:2]
    c = np.zeros((h + offset + pad, w + offset + pad, 4), np.uint8)
    if bg is not None:
        c[...] = bg + [255]
    m = big[..., 3] > 0
    view = c[offset:offset + h, offset:offset + w]
    view[m] = big[m]
    return c


def tight(a):
    ys, xs = np.nonzero(a[..., 3])
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def save(a, path):
    Image.fromarray(a.astype(np.uint8), "RGBA").save(path)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.sprite = draw_sprite()
        save(self.sprite, self.dir / "potion.png")

    def tearDown(self):
        self.tmp.cleanup()

    def run_pxw(self, *args, script=PXW):
        r = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True,
                           cwd=self.dir)
        return r.returncode, json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stdout + r.stderr

    def load(self, name):
        return np.array(Image.open(self.dir / name).convert("RGBA"))


class TestErrors(Base):
    def test_missing_input_prints_one_json_object(self):
        code, res = self.run_pxw("snap", "nowhere.png", "s.png")
        self.assertEqual(code, 1)
        self.assertFalse(res["ok"])
        self.assertIn("nowhere.png", res["error"])

    def test_a_value_may_start_with_a_minus(self):
        """`stack --shift -1,-1`: Python before 3.14 asked for an equals sign, so the command got no further than its options."""
        code, res = self.run_pxw("stack", "nowhere.png", "s.png", "--shift", "-1,-1")
        self.assertEqual(code, 1)
        self.assertIn("nowhere.png", str(res))
        self.assertNotIn("expected one argument", str(res))

    def test_find_aw_looks_in_claude_config_dir_first(self):
        aw = self.dir / "cfg" / "plugins" / "cache" / "artwright" / "scripts" / "aw.py"
        aw.parent.mkdir(parents=True)
        aw.write_text("")
        old = {k: pxw.os.environ.pop(k, None) for k in ("PIXELWRIGHT_AW", "SPRITEWRIGHT_AW", "CLAUDE_CONFIG_DIR")}
        try:
            pxw.os.environ["CLAUDE_CONFIG_DIR"] = str(self.dir / "cfg")
            self.assertEqual(pxw.find_aw(), aw)
        finally:
            pxw.os.environ.pop("CLAUDE_CONFIG_DIR", None)
            pxw.os.environ.update({k: v for k, v in old.items() if v is not None})

class TestSnap(Base):
    def test_clean_integer_upscale_comes_back_exactly(self):
        save(upscale(self.sprite, 4), self.dir / "big.png")
        code, res = self.run_pxw("snap", "big.png", "s.png")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["scale"], [4, 4])
        self.assertTrue(np.array_equal(self.load("s.png"), self.sprite))

    def test_blurred_noisy_offset_render_snaps_back_after_make(self):
        """The AI-render case: scale 5, a 3 px offset, a solid sky, a blur and noise. The make pipeline (snap,
        background, palette from the original's colours, binary alpha, tight crop) must return the sprite exactly."""
        big = upscale(self.sprite, 5, offset=3, bg=SKY, pad=2)
        img = Image.fromarray(big, "RGBA").filter(ImageFilter.GaussianBlur(1.0))
        a = np.array(img).astype(np.int16)
        rng = np.random.default_rng(7)
        a[..., :3] += rng.integers(-6, 7, a[..., :3].shape).astype(np.int16)
        save(np.clip(a, 0, 255), self.dir / "render.png")
        rec = {"id": "potion", "input": "render.png", "palette": {"name": "from:potion.png"},
               "clean": {"alpha": 128}, "crop": {"pad": 0}}
        (self.dir / "r.json").write_text(json.dumps(rec))
        code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
        self.assertEqual(code, 0, res)
        self.assertAlmostEqual(res["steps"]["snap"]["scale"][0], 5, places=1)
        self.assertTrue(np.array_equal(self.load("out/potion.png"), tight(self.sprite)))

    def test_real_model_render_comes_back_exactly(self):
        """outcome-make-3's input: a Z-Image img2img render with the model's own off-grid shading at about 29.25 px
        per art pixel. make must return the sprite check_make_real.py holds, pixel for pixel."""
        subprocess.run([sys.executable, str(ROOT / "evals" / "fixtures" / "outcome3_fixture.py"), str(self.dir)],
                       check=True, capture_output=True)
        rec = {"id": "potion-clean", "input": "render.png", "palette": "from:ref.png", "crop": {"pad": 0}}
        (self.dir / "r.json").write_text(json.dumps(rec))
        code, res = self.run_pxw("make", "r.json", ".", "--no-aw")
        self.assertEqual(code, 0, res)
        r = subprocess.run([sys.executable, str(ROOT / "evals" / "check_make_real.py"), str(self.dir)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_fractional_scale_is_found(self):
        n = int(round(16 * 5.35))
        big = np.array(Image.fromarray(self.sprite, "RGBA").resize((n, n), Image.NEAREST))
        out, info = pxw.snap_grid(big)
        self.assertAlmostEqual(info["scale"][0], 5.35, delta=0.06)
        self.assertEqual(info["native"], [16, 16])
        self.assertTrue(np.array_equal(out, self.sprite))

    def test_native_pixel_art_is_left_alone(self):
        out, info = pxw.snap_grid(self.sprite)
        self.assertEqual(info["scale"], [1, 1])
        self.assertTrue(np.array_equal(out, self.sprite))

    def test_given_scale_and_offset(self):
        save(upscale(self.sprite, 3, offset=2, pad=1), self.dir / "big.png")
        code, res = self.run_pxw("snap", "big.png", "s.png", "--scale", 3, "--offset", "2,2")
        self.assertEqual(code, 0, res)
        self.assertTrue(np.array_equal(tight(self.load("s.png")), tight(self.sprite)))


class TestPalette(Base):
    def gradient(self):
        a = np.zeros((8, 64, 4), np.uint8)
        a[..., 0] = np.linspace(0, 255, 64)[None].astype(np.uint8)
        a[..., 1] = 40
        a[..., 3] = 255
        return a

    def test_named_palette_only_uses_its_colours(self):
        save(self.gradient(), self.dir / "g.png")
        code, res = self.run_pxw("palette", "g.png", "q.png", "--palette", "pico-8")
        self.assertEqual(code, 0, res)
        pico = {tuple(pxw.parse_rgb(h)) for h in pxw.PALETTES["pico-8"]}
        used = {tuple(c) for c in pxw.opaque_colours(self.load("q.png")).tolist()}
        self.assertTrue(used <= pico, used - pico)

    def test_extract_n_colours_is_deterministic(self):
        save(self.gradient(), self.dir / "g.png")
        self.run_pxw("palette", "g.png", "a.png", "--colours", 4, "--gpl", "a.gpl")
        self.run_pxw("palette", "g.png", "b.png", "--colours", 4)
        self.assertLessEqual(len(pxw.opaque_colours(self.load("a.png"))), 4)
        self.assertTrue(np.array_equal(self.load("a.png"), self.load("b.png")))
        self.assertEqual(len(pxw.load_palette(str(self.dir / "a.gpl"))), 4)

    def test_ordered_dither_mixes_neighbours_and_stays_in_palette(self):
        g = self.gradient()
        pal = np.array([[0, 40, 0], [255, 40, 0]], np.uint8)
        flat = pxw.quantise(g, pal)
        dith = pxw.quantise(g, pal, "bayer4")
        mid = dith[:, 24:40, 0]
        self.assertEqual(len(np.unique(flat[:, 24:40, 0][:, :4])), 1)
        self.assertGreater(len(np.unique(mid)), 1)
        self.assertTrue(set(np.unique(dith[..., 0])) <= {0, 255})

    def test_palette_files(self):
        (self.dir / "p.hex").write_text("ff0000\n00ff00\n#0000ff\n")
        (self.dir / "p.gpl").write_text("GIMP Palette\nName: t\nColumns: 2\n#\n255   0   0\tred\n  0 255   0\tgreen\n")
        self.assertEqual(len(pxw.load_palette(str(self.dir / "p.hex"))), 3)
        self.assertEqual(len(pxw.load_palette(str(self.dir / "p.gpl"))), 2)
        self.assertEqual(len(pxw.load_palette("from:potion.png", str(self.dir))), 5)

    def test_usage_error_without_a_palette(self):
        code, _ = self.run_pxw("palette", "potion.png", "q.png")
        self.assertEqual(code, 2)


class TestSnapShift(Base):
    """A palette snap that cannot hold a hue is named as an area (after pixelcore's lamp-ramps reading, MIT)."""
    COLD = ["1d2b53", "28365a", "3b4a78", "5f6f9e", "8a96bd", "c2c3c7", "fff1e8", "000000"]
    WARM = COLD + ["7a5a48", "b37a4a", "e8a050", "ffb560"]

    def lamp(self):
        """A cool wall with a warm pool round a lamp, 64x64."""
        yy, xx = np.mgrid[0:64, 0:64]
        t = np.clip(1 - np.hypot(xx - 32, yy - 28) / 26.0, 0, 1)[..., None] ** 1.5
        rgb = np.array([40, 52, 90]) * (1 - t) + np.array([255, 170, 70]) * t
        return np.dstack([np.round(rgb), np.full((64, 64), 255)]).astype(np.uint8)

    def snap(self, colours, *extra):
        save(self.lamp(), self.dir / "lamp.png")
        (self.dir / "p.hex").write_text("\n".join(colours) + "\n")
        return self.run_pxw("palette", "lamp.png", "q.png", "--palette", "p.hex", *extra)

    def test_a_cold_palette_turns_the_pool_grey_and_names_it(self):
        code, res = self.snap(self.COLD)
        self.assertEqual(code, 0, res)  # reported, not gated, without --hue-gate
        sh = res["shift"]
        self.assertEqual(sh["hue_areas"], 1, sh)
        area = sh["areas"][0]
        self.assertGreater(area["px"], 500)
        x, y, w, h = area["box"]
        self.assertTrue(x < 32 < x + w and y < 28 < y + h, area)  # round the lamp
        self.assertEqual(area["now"], "5f6f9e")

    def test_hue_gate_fails_the_cold_palette_and_passes_the_warm_one(self):
        code, res = self.snap(self.COLD, "--hue-gate")
        self.assertEqual(code, 1, res)
        self.assertFalse(res["ok"])
        code, res = self.snap(self.WARM, "--hue-gate")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["shift"]["hue_areas"], 0, res["shift"])

    def test_identical_images_move_nothing_and_a_missing_black_lifts_the_darks(self):
        a = self.lamp()
        sh = pxw.snap_shift(a, a)
        self.assertEqual((sh["mean_de"], sh["moved_px"], sh["hue_areas"]), (0.0, 0, 0))
        dark = np.zeros((16, 16, 4), np.uint8)
        dark[..., :3], dark[..., 3] = 12, 255
        lifted = pxw.quantise(dark, np.array([[60, 60, 60], [200, 200, 200]], np.uint8))
        lo, hi = pxw.snap_shift(dark, lifted)["l_p5"]
        self.assertGreater(hi - lo, 20)

    def test_make_reports_the_shift_and_gates_it_on_request(self):
        save(self.lamp(), self.dir / "lamp.png")
        (self.dir / "p.hex").write_text("\n".join(self.COLD) + "\n")
        rec = {"id": "l", "input": "lamp.png", "snap": False, "background": False, "clean": False,
               "palette": {"name": "p.hex"}}
        (self.dir / "r.json").write_text(json.dumps(rec))
        code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["steps"]["palette"]["shift"]["hue_areas"], 1)
        self.assertNotIn("hue_kept", res["gates"])
        rec["palette"]["hue_gate"] = True
        (self.dir / "r.json").write_text(json.dumps(rec))
        code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
        self.assertEqual(code, 1, res)
        self.assertFalse(res["gates"]["hue_kept"])


class TestClean(Base):
    def test_background_clears_only_what_touches_the_border(self):
        a = np.zeros((12, 12, 4), np.uint8)
        a[...] = SKY + [255]
        a[3:9, 3:9] = INK + [255]
        a[5:7, 5:7] = SKY + [255]  # a window of sky colour inside the outline stays
        b, info = pxw.remove_background(a)
        self.assertEqual(info["colour"], SKY)
        self.assertEqual(b[0, 0, 3], 0)
        self.assertEqual(b[5, 5, 3], 255)
        self.assertEqual(int((b[..., 3] > 0).sum()), 36)

    def test_orphans_take_their_neighbours_colour_and_lone_specks_go(self):
        a = np.zeros((10, 10, 4), np.uint8)
        a[2:7, 2:7] = RED + [255]
        a[4, 4] = PINK + [255]
        a[9, 9] = INK + [255]
        b, n = pxw.remove_orphans(a)
        self.assertEqual(n, 2)
        self.assertEqual(list(b[4, 4]), RED + [255])
        self.assertEqual(b[9, 9, 3], 0)

    def test_outline_auto_and_selective(self):
        a = np.zeros((10, 10, 4), np.uint8)
        a[2:8, 2:8] = RED + [255]
        pal = np.array([RED, PINK, INK, [120, 20, 30], [150, 30, 40]], np.uint8)
        b, n = pxw.outline(a, "auto", pal)
        self.assertEqual(n, 20)
        self.assertEqual(list(b[2, 4, :3]), INK)
        self.assertEqual(list(b[4, 4, :3]), RED)
        s, _ = pxw.outline(a, "selective", pal, "top-left")
        L = lambda c: pxw.oklab(c)[0]
        lit, shade = s[2, 4, :3], s[7, 4, :3]
        self.assertLess(L(lit), L(RED))
        self.assertLess(L(shade), L(lit))

    def test_thin_removes_the_inner_pixel_of_a_doubled_outline(self):
        a = np.zeros((12, 12, 4), np.uint8)
        a[1:11, 1:11] = INK + [255]
        a[3:9, 3:9] = RED + [255]
        b, n = pxw.thin_outline(a)
        self.assertEqual(n, 28)  # the inner ring of a 10 px square
        self.assertEqual(list(b[1, 5, :3]), INK)
        self.assertEqual(list(b[2, 5, :3]), RED)

    def test_clean_command_binarises_alpha(self):
        a = self.sprite.copy()
        a[0, 0] = [10, 10, 10, 90]
        a[15, 15] = [10, 10, 10, 200]
        save(a, self.dir / "soft.png")
        code, res = self.run_pxw("clean", "soft.png", "c.png")
        self.assertEqual(code, 0, res)
        al = self.load("c.png")[..., 3]
        self.assertTrue(np.isin(al, (0, 255)).all())
        self.assertEqual(al[0, 0], 0)
        self.assertEqual(al[15, 15], 255)


class TestCropTile(Base):
    def test_crop_sizes(self):
        code, res = self.run_pxw("crop", "potion.png", "c.png", "--size", "pow2", "--pad", 1)
        self.assertEqual(code, 0, res)
        self.assertEqual(res["canvas"], [32, 32])  # 16 px tall plus a pad each side
        self.assertEqual(self.load("c.png")[-1].sum(), 0)  # bottom anchor keeps the pad row clear
        code, res = self.run_pxw("crop", "potion.png", "c2.png", "--size", "24x20")
        self.assertEqual(res["canvas"], [24, 20])
        self.assertTrue(np.array_equal(tight(self.load("c2.png")), tight(self.sprite)))
        code, res = self.run_pxw("crop", "potion.png", "c3.png", "--size", "8x8")
        self.assertEqual(code, 1)

    def test_crop_stray_alpha(self):
        a = np.zeros((64, 64, 4), np.uint8)
        a[20:40, 24:40] = [200, 40, 40, 255]
        a[19, 24:40] = [200, 40, 40, 90]                       # a soft edge stays
        Image.fromarray(a).save(self.dir / "clean.png")
        a[2, 3] = [255, 255, 255, 5]
        a[60, 61] = [255, 255, 255, 1]
        Image.fromarray(a).save(self.dir / "stray.png")
        code, clean = self.run_pxw("crop", "clean.png", "a.png")
        self.assertEqual((code, clean["sprite"]), (0, [16, 21]))
        self.assertNotIn("stray_alpha", clean)
        code, res = self.run_pxw("crop", "stray.png", "b.png")  # no floor: unchanged box, but named
        self.assertEqual((code, res["sprite"]), (0, [59, 59]))
        self.assertEqual(res["stray_alpha"]["sprite_without"], [16, 21])
        code, res = self.run_pxw("crop", "stray.png", "c.png", "--floor", 16)
        self.assertEqual((code, res["sprite"], res["cleared"]), (0, [16, 21], 2))
        self.assertTrue(np.array_equal(self.load("a.png"), self.load("c.png")))
        a[..., 3] = np.minimum(a[..., 3], 5)                   # nothing above the floor
        Image.fromarray(a).save(self.dir / "faint.png")
        self.assertEqual(self.run_pxw("crop", "faint.png", "d.png")[0], 0)
        self.assertEqual(self.run_pxw("crop", "faint.png", "d.png", "--floor", 16)[0], 1)
        self.assertEqual(self.run_pxw("crop", "clean.png", "d.png", "--floor", -1)[0], 2)

    def test_crop_glow_is_not_stray(self):
        y, x = np.mgrid[:64, :64]
        a = np.zeros((64, 64, 4), np.uint8)
        a[..., :3] = [255, 220, 80]
        a[..., 3] = 255 * np.exp(-(np.hypot(x - 32, y - 32) / 12) ** 2)
        Image.fromarray(a).save(self.dir / "glow.png")
        code, glow = self.run_pxw("crop", "glow.png", "g.png")
        self.assertEqual(code, 0)
        self.assertNotIn("stray_alpha", glow)
        d = np.hypot(x - 32, y - 32)
        for al in (255 * np.exp(-d / 5), 255 * (1 - d / 28), np.maximum((d < 8) * 255, 20 * np.exp(-(d / 14) ** 2))):
            b = a.copy()
            b[..., 3] = np.clip(al, 0, 255)
            Image.fromarray(b).save(self.dir / "shape.png")
            self.assertNotIn("stray_alpha", self.run_pxw("crop", "shape.png", "s.png")[1])
        a[0, 0, 3] = 3
        Image.fromarray(a).save(self.dir / "both.png")
        code, res = self.run_pxw("crop", "both.png", "b.png")
        self.assertEqual(res["stray_alpha"]["sprite_without"], glow["sprite"])
        self.assertIn("also cuts the faint end", res["stray_alpha"]["fix"])

    def test_crop_haze_round_a_sprite_is_named(self):
        y, x = np.mgrid[:128, :128]
        d = np.hypot(x - 64, y - 64)
        r = np.random.default_rng(4)
        for name, body in (("hard", (d < 20) * 255.0), ("soft", np.clip(20.5 - d, 0, 1) * 255)):
            size = {}
            for share in (0, 0.02, 0.1, 0.35, 1):          # alpha 1 to 5 over that share of the empty area
                a = np.zeros((128, 128, 4), np.uint8)
                haze = np.where(r.random(d.shape) < share, r.integers(1, 6, d.shape), 0)
                a[..., 3] = np.maximum(body, haze)
                Image.fromarray(a).save(self.dir / "haze.png")
                code, res = self.run_pxw("crop", "haze.png", "h.png")
                self.assertEqual(code, 0)
                size[share] = res["stray_alpha"]["sprite_without"] if share else res["sprite"]
                if share:
                    self.assertIn("if they are a glow", res["stray_alpha"]["fix"], (name, share))
                else:
                    self.assertNotIn("stray_alpha", res)
            self.assertEqual(set(map(tuple, size.values())), {tuple(size[0])}, name)

    def test_crop_faint_picture_is_named(self):
        a = np.zeros((32, 32, 4), np.uint8)
        a[10:20, 8:24] = [1, 2, 3, 7]
        Image.fromarray(a).save(self.dir / "faint.png")
        code, res = self.run_pxw("crop", "faint.png", "f.png")
        self.assertEqual((code, res["sprite"]), (0, [16, 10]))
        self.assertIn("all but invisible", res["faint"])

    def test_recipe_floor_is_checked(self):
        def make(floor):
            (self.dir / "r.json").write_text(json.dumps({"id": "p", "input": "potion.png", "crop": {"floor": floor}}))
            return self.run_pxw("make", "r.json", "o")
        for bad in ("16", None, [16], -1, 256, 1.5, True):
            code, res = make(bad)
            self.assertEqual((code, res["ok"]), (1, False), bad)
            self.assertIn("crop floor must be a whole number", res["error"])
        for good in (0, 16, 255):
            self.assertNotIn("error", make(good)[1])

    def test_tile_wraps_without_new_colours(self):
        rng = np.random.default_rng(3)
        a = np.zeros((16, 16, 4), np.uint8)
        a[..., 3] = 255
        a[..., :3] = [[RED, PINK, INK][v] for v in rng.integers(0, 3, 16)]  # stripes across x
        a[:, :8, :3] = np.array(GLASS)  # a hard seam at the wrap edge
        save(a, self.dir / "t.png")
        code, res = self.run_pxw("tile", "t.png", "w.png")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["new_colours"], 0)
        self.assertLess(res["seam_ratio"], res["seam_ratio_before"])
        self.assertLessEqual(res["seam_ratio"], 1.5)

    def test_fit_counts_tiles_flips_and_colours(self):
        cell = np.zeros((8, 8, 4), np.uint8)
        cell[..., 3] = 255
        cell[:, :4, :3] = RED  # left half red, right half black: its mirror is a new tile without --flip
        a = np.concatenate([cell, cell[:, ::-1]], axis=1)
        save(a, self.dir / "f.png")
        code, res = self.run_pxw("fit", "f.png", "--target", "gb")
        self.assertEqual((code, res["unique_tiles"], res["max_colours_per_cell"]), (0, 2, 2), res)
        code, res = self.run_pxw("fit", "f.png", "--tiles", 1)
        self.assertEqual(code, 1, res)
        code, res = self.run_pxw("fit", "f.png", "--tiles", 1, "--flip")
        self.assertEqual((code, res["unique_tiles"]), (0, 1), res)
        a[0, 0, :3], a[0, 1, :3], a[0, 2, :3] = PINK, INK, GLASS  # five colours in one cell
        save(a, self.dir / "g.png")
        code, res = self.run_pxw("fit", "g.png", "--target", "nes")
        self.assertEqual((code, res["cells_over"], res["areas_over"]), (1, [[0, 0]], [[0, 0]]), res)
        code, res = self.run_pxw("fit", "g.png", "--cell", 5)
        self.assertEqual(code, 1, res)


class TestPadDirs(Base):
    def test_pad_unpad_round_trip(self):
        code, res = self.run_pxw("pad", "potion.png", "p.png")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["scale"], 60)  # (1024 - 64) // 16
        x0, y0, x1, y1 = res["box"]
        can = self.load("p.png")
        self.assertEqual(can.shape[:2], (1024, 1024))
        self.assertEqual(can[0, 0, :3].tolist(), [0, 0, 0])
        # a stand-in edit model: blur, then halve the canvas size
        Image.open(self.dir / "p.png").convert("RGB").filter(ImageFilter.GaussianBlur(2)).resize(
            (512, 512), Image.BILINEAR).save(self.dir / "e.png")
        code, res = self.run_pxw("unpad", "e.png", "u.png", "--box", "p.json")
        self.assertEqual(code, 0, res)
        u = self.load("u.png")
        self.assertEqual(u.shape[:2], (16, 16))
        op = self.sprite[..., 3] > 0
        diff = np.abs(u[..., :3].astype(int) - self.sprite[..., :3].astype(int)).sum(-1)
        self.assertGreater((diff[op] < 30).mean(), 0.85)
        self.assertTrue((u[~op, 3] == 0).all())  # the border went back to transparent
        code, res = self.run_pxw("pad", "potion.png", "q.png", "--canvas", 40)
        self.assertEqual(code, 1)

    def ring(self, bad=None):
        im = Image.new("RGB", (768, 768), (255, 255, 255))
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        for i in range(9):
            x, y = (i % 3) * 256, (i // 3) * 256
            if i == 4 and bad != "centre":
                continue
            d.ellipse((x + 90, y + 40, x + 166, y + 216), fill=(40, 120, 60))
            if bad == "two" and i == 0:
                d.ellipse((x + 10, y + 10, x + 40, y + 40), fill=(40, 120, 60))
            if bad == "edge" and i == 8:
                d.rectangle((x + 200, y + 100, x + 256, y + 140), fill=(40, 120, 60))
        im.save(self.dir / f"ring-{bad}.png")
        return f"ring-{bad}.png"

    def test_dirs_gate(self):
        code, res = self.run_pxw("dirs", self.ring(), "f")
        self.assertEqual(code, 0, res)
        self.assertEqual(sorted(Path(p).stem for p in res["frames"]),
                         sorted(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]))
        for bad, cell in (("centre", "centre"), ("two", "NW"), ("edge", "SE")):
            code, res = self.run_pxw("dirs", self.ring(bad), "g" + bad)
            self.assertEqual(code, 1, bad)
            self.assertEqual(res["failed"], [cell])


    def quad(self, same=False):
        im = Image.new("RGB", (512, 512), (230, 20, 20))
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        for i in range(4):
            x, y = (i % 2) * 256, (i // 2) * 256
            if i == 2 and not same:  # back view: a different silhouette from the front
                d.polygon([(x + 128, y + 30), (x + 200, y + 220), (x + 56, y + 220)], fill=(40, 120, 60))
            elif i == 0 or same:
                d.ellipse((x + 90, y + 40, x + 166, y + 216), fill=(40, 120, 60))
            else:  # side views: a different silhouette
                d.rectangle((x + 60, y + 100, x + 200, y + 160), fill=(40, 120, 60))
        im.save(self.dir / f"quad-{same}.png")
        return f"quad-{same}.png"

    def test_dirs_2x2(self):
        code, res = self.run_pxw("dirs", self.quad(), "q", "--grid", "2x2")
        self.assertEqual(code, 0, res)
        self.assertEqual(sorted(Path(p).stem for p in res["frames"]), ["E", "N", "S", "W"])
        self.assertIn(["E", "W", 1.0], res["repeated"])  # the side pair
        self.assertNotIn("S", sum((r[:2] for r in res["repeated"]), []))
        code, res = self.run_pxw("dirs", self.quad(True), "q2", "--grid", "2x2", "--names", "a,b,c,d")
        self.assertEqual(code, 0, res)
        self.assertIn("a", sum((r[:2] for r in res["repeated"]), []))
        code, res = self.run_pxw("dirs", self.quad(), "q3", "--grid", "2x2", "--names", "a,b")
        self.assertEqual(code, 1)

    def test_dirs_6x4_sheet(self):
        from PIL import ImageDraw
        im = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i in range(24):
            x, y = (i % 6) * 32, (i // 6) * 48
            d.rectangle((x + 10, y + 6, x + 21, y + 40 + (i % 6 == 1)), fill=(40, 120, 60, 255))
        im.save(self.dir / "sheet.png")
        code, res = self.run_pxw("dirs", "sheet.png", "s", "--grid", "6x4")
        self.assertEqual(code, 0, res)
        self.assertEqual(len(res["frames"]), 24)
        self.assertEqual(res["cell"], [32, 48])
        self.assertEqual(res["walk_baselines"]["down"], [40, 41, 40])
        self.assertIn("up_hurt", res["cells"])
        d.rectangle((32 * 5 + 20, 48 * 3 + 10, 32 * 6 - 1, 48 * 3 + 20), fill=(40, 120, 60, 255))
        im.save(self.dir / "sheet2.png")
        code, res = self.run_pxw("dirs", "sheet2.png", "s2", "--grid", "6x4")
        self.assertEqual(code, 1)
        self.assertEqual(res["failed"], ["up_hurt"])


class TestMake(Base):
    def test_gate_fails_over_budget_and_writes_the_report(self):
        rec = {"id": "p", "input": "potion.png", "budget": 3, "crop": {"pad": 1, "size": "pow2"}}
        (self.dir / "r.json").write_text(json.dumps(rec))
        code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
        self.assertEqual(code, 1)
        self.assertFalse(res["gates"]["within_budget"])
        self.assertTrue((self.dir / "out" / "p.make.json").is_file())
        self.assertTrue((self.dir / "out" / "p.gpl").is_file())
        prev = Image.open(self.dir / "out" / "p.x4.png")
        self.assertEqual(prev.size, (128, 128))

    def test_selective_outline_recipe_passes_its_gates(self):
        rec = {"id": "p", "input": "potion.png", "palette": "pico-8",
               "clean": {"orphans": True, "outline": "selective"}, "crop": {"pad": 1, "size": "32x32"}}
        (self.dir / "r.json").write_text(json.dumps(rec))
        code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["gates"]["colours_outside_palette"], 0)
        self.assertTrue(res["gates"]["size_ok"])

    def test_several_sprites_in_one_recipe(self):
        recs = {"sprites": [{"id": "a", "input": "potion.png"}, {"id": "b", "input": "potion.png", "palette": 4}]}
        (self.dir / "r.json").write_text(json.dumps(recs))
        code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
        self.assertEqual(code, 0, res)
        self.assertEqual([s["id"] for s in res["sprites"]], ["a", "b"])

    def test_artwright_verdict_fails_the_make(self):
        """aw.py pixel nests its verdict under items; a 'not clean' verdict must fail the gate."""
        stub = self.dir / "aw.py"
        stub.write_text('import json\nprint(json.dumps({"items": [{"clean_pixel_art": False, '
                        '"problems": ["blend pixels"]}], "ok": False}))\n')
        (self.dir / "r.json").write_text(json.dumps({"id": "p", "input": "potion.png"}))
        r = subprocess.run([sys.executable, str(PXW), "make", "r.json", "out"], capture_output=True, text=True,
                           cwd=self.dir, env=dict(__import__("os").environ, PIXELWRIGHT_AW=str(stub)))
        res = json.loads(r.stdout)
        self.assertEqual(r.returncode, 1, res)
        self.assertEqual(res["gates"]["aw_pixel"]["problems"], ["blend pixels"])

    def test_artwright_is_told_the_output_is_native(self):
        """make writes one pixel per art pixel; aw.py must judge at scale 1, not search a small sprite for a grid."""
        stub = self.dir / "aw.py"
        stub.write_text('import json, sys\nok = sys.argv[sys.argv.index("--scale") + 1] == "1" '
                        'if "--scale" in sys.argv else False\n'
                        'print(json.dumps({"items": [{"clean_pixel_art": ok, "problems": [] if ok else '
                        '["false grid"]}], "ok": ok}))\n')
        (self.dir / "r.json").write_text(json.dumps({"id": "p", "input": "potion.png"}))
        r = subprocess.run([sys.executable, str(PXW), "make", "r.json", "out"], capture_output=True, text=True,
                           cwd=self.dir, env=dict(__import__("os").environ, PIXELWRIGHT_AW=str(stub)))
        res = json.loads(r.stdout)
        self.assertEqual(r.returncode, 0, res)
        self.assertIs(res["gates"]["aw_pixel"]["clean_pixel_art"], True)

    def test_median_cut_spends_no_colours_on_twins(self):
        """A big near-black area with noise must not take several of the N colours."""
        rng = np.random.default_rng(1)
        black = np.clip(rng.integers(0, 4, (900, 3)), 0, 255)
        px = np.concatenate([black, np.tile([[190, 40, 50]], (60, 1)), np.tile([[160, 100, 40]], (20, 1)),
                             np.tile([[230, 230, 230]], (20, 1))]).astype(np.uint8)
        pal = pxw.median_cut(px, 6)
        lab = pxw.oklab(pal)
        d = np.linalg.norm(lab[:, None] - lab[None], axis=2) + np.eye(len(pal))
        self.assertGreaterEqual(d.min(), 0.03)
        self.assertTrue(any(np.abs(pal.astype(int) - [160, 100, 40]).max(1) < 8))  # the small brown survives

    def _noisy_six(self):
        truth = np.array([[20, 20, 30], [190, 40, 50], [160, 100, 40], [230, 230, 230], [60, 140, 70],
                          [70, 90, 200]], np.uint8)
        rng = np.random.default_rng(3)
        lab = (np.arange(24)[:, None] // 4 + np.arange(24)[None] // 6) % 6
        img = truth[lab].repeat(4, 0).repeat(4, 1).astype(float)
        img = np.clip(img + rng.normal(0, 6, img.shape), 0, 255).astype(np.uint8)
        return truth, img

    def test_merge_reduce_invents_no_colours_and_recovers_truth(self):
        """palette-snapper merge: every output colour occurs in the input; at least 5 of 6 true colours found."""
        truth, img = self._noisy_six()
        px = img.reshape(-1, 3)
        pal = pxw.merge_reduce(px, 6)
        src = {tuple(c) for c in px}
        self.assertTrue(all(tuple(c) in src for c in pal))
        d = np.linalg.norm(pxw.oklab(truth)[:, None] - pxw.oklab(pal)[None], axis=2).min(1)
        self.assertGreaterEqual(int((d < 0.04).sum()), 5)
        a = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
        a[0, 0, 3], a[0, 1, 3] = 0, 128
        save(a, self.dir / "n.png")
        code, res = self.run_pxw("palette", "n.png", "m.png", "--colours", 6, "--reduce", "merge")
        self.assertEqual(code, 0, res)
        q = self.load("m.png")
        self.assertTrue(all(tuple(c) in src for c in q[q[..., 3] > 0][:, :3]))
        self.assertEqual(q[0, 1, 3], 128)
        self.assertTrue(np.array_equal(q[0, 0], a[0, 0]) or q[0, 0, 3] == 0)

    def test_merge_reduce_keeps_flat_sixteen(self):
        cols = np.array([[i * 16, 255 - i * 15, (i * 37) % 256] for i in range(16)], np.uint8)
        img = cols[np.arange(256).reshape(16, 16) % 16]
        pal = pxw.merge_reduce(img.reshape(-1, 3), 16)
        self.assertTrue(np.array_equal(pal, np.unique(cols, axis=0)))
        a = np.dstack([img, np.full((16, 16), 255, np.uint8)])
        save(a, self.dir / "f.png")
        self.run_pxw("palette", "f.png", "f2.png", "--colours", 16, "--reduce", "merge")
        self.assertTrue(np.array_equal(self.load("f2.png"), a))

    def shaded(self):
        """A shaded figure in five hues with some noise, a small red gem and two green ones."""
        rng = np.random.default_rng(5)
        img = np.zeros((64, 64, 3), float)
        for k, c in enumerate(((70, 92, 200), (60, 140, 70), (150, 96, 50), (200, 200, 204), (120, 60, 140))):
            img[k * 13:k * 13 + 13] = np.array(c) * np.linspace(0.35, 1.15, 8).round(2)[np.arange(64) // 8][None, :, None]
        img = np.clip(img + rng.normal(0, 3, img.shape), 0, 255)
        img[30:33, 30:33] = (226, 30, 40)
        img[5:7, 50:53] = (90, 240, 120)
        return img.astype(np.uint8)

    def test_cluster_reduce_stays_nearer_and_keeps_the_gem(self):
        img = self.shaded()
        px, lab = img.reshape(-1, 3), pxw.oklab(img.reshape(-1, 3))
        src = {tuple(c) for c in px}
        for n in (12, 16, 24):
            far = {}
            for how in ("median", "cluster"):
                pal = pxw.reduce_colours(px, n, how)
                self.assertLessEqual(len(pal), n)
                far[how] = np.linalg.norm(lab - pxw.oklab(pal)[pxw._nearest(px, pxw.oklab(pal))[:, 0]], axis=1).mean()
            self.assertTrue(all(tuple(c) in src for c in pal))
            self.assertLess(far["cluster"], 0.85 * far["median"], n)
            self.assertLess(np.abs(pal.astype(int) - [226, 30, 40]).max(1).min(), 24, n)
            self.assertTrue(np.array_equal(pal, pxw.reduce_colours(px[::-1], n, "cluster")))  # order does not matter

    def test_cluster_reduce_keeps_skin_apart_from_grey(self):
        cols = [((232, 194, 170), 100), ((204, 204, 204), 100), ((60, 60, 64), 100), ((78, 78, 83), 100)]
        px = np.concatenate([np.tile(np.array(c, np.uint8), (k, 1)) for c, k in cols])
        pal = pxw.reduce_colours(px, 3, "cluster")
        self.assertIn((232, 194, 170), {tuple(int(v) for v in c) for c in pal})
        self.assertIn((204, 204, 204), {tuple(int(v) for v in c) for c in pal})
        px = np.array([[60, 60, 64]] * 900 + [[170, 170, 170], [180, 180, 180], [190, 190, 190]], np.uint8)
        self.assertEqual(pxw.reduce_colours(px, 1, "cluster").tolist(), [[60, 60, 64]])  # pixels count, not colours

    def test_cluster_reduce_on_many_colours_and_by_name(self):
        yy, xx = np.mgrid[0:160, 0:160]
        img = np.dstack([xx, yy, (xx + yy) // 2]).astype(np.uint8)  # 25,600 colours
        pal = pxw.reduce_colours(img.reshape(-1, 3), 16, "cluster")
        self.assertEqual(len(pal), 16)
        save(np.dstack([self.shaded(), np.full((64, 64), 255, np.uint8)]), self.dir / "g.png")
        code, res = self.run_pxw("palette", "g.png", "c.png", "--colours", 12, "--reduce", "cluster")
        self.assertEqual((code, len(res["palette"])), (0, 12))
        for how, want in (("cluster", 0), ("clutser", 1)):
            (self.dir / "r.json").write_text(json.dumps({"id": "g", "input": "g.png", "snap": False, "background": "none",
                                                         "palette": {"colours": 12, "reduce": how}}))
            code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
            self.assertEqual(code, want, res)

    def test_default_reduce_is_median_cut(self):
        _, img = self._noisy_six()
        save(np.dstack([img, np.full(img.shape[:2], 255, np.uint8)]), self.dir / "n.png")
        self.run_pxw("palette", "n.png", "d.png", "--colours", 6)
        self.run_pxw("palette", "n.png", "m.png", "--colours", 6, "--reduce", "median")
        self.assertTrue(np.array_equal(self.load("d.png"), self.load("m.png")))
        self.assertTrue(np.array_equal(pxw.reduce_colours(img.reshape(-1, 3), 6), pxw.median_cut(img.reshape(-1, 3), 6)))

    def test_old_sw_name_still_runs(self):
        code, res = self.run_pxw("doctor", script=SHIM)
        self.assertEqual(res["version"], pxw.VERSION)


class TestRound2(Base):
    """Fixes and steps from the 2026-10-25 book pass (grid significance, enclosed holes, linear dither, contrast cap,
    swap, pixel-perfect corners, fog)."""

    def test_smooth_jpeg_has_no_grid(self):
        """A smooth render saved as JPEG has one or two strong edges; a period through them is chance, not a grid
        (it used to snap at scale 17 or 57 into mush)."""
        import io
        src = np.random.default_rng(0).integers(0, 256, (96, 96, 3), dtype=np.uint8)
        im = Image.fromarray(src).resize((768, 768), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=55)
        buf.seek(0)
        out, info = pxw.snap_grid(np.array(Image.open(buf).convert("RGBA")))
        self.assertEqual(info["scale"], [1, 1])
        self.assertEqual(out.shape[:2], (768, 768))

    def test_a_dozen_random_edges_are_no_grid(self):
        """Twelve colour bands at random places: some period always lines a few of them up (coherence above the old
        0.5 line), but not above 2.8/sqrt(12)."""
        rng = np.random.default_rng(3)
        a = np.zeros((40, 300, 4), np.uint8)
        a[..., 3] = 255
        for i, x in enumerate(sorted(rng.choice(np.arange(5, 295), 12, replace=False))):
            a[:, x:, :3] = (i * 40 % 256, 255 - i * 20, 90)
        self.assertEqual(pxw.snap_grid(a)[1]["scale"], [1, 1])

    def test_enclosed_background_cleared_only_when_asked(self):
        r = np.zeros((32, 32, 4), np.uint8)
        r[...] = [255, 0, 255, 255]
        r[8:24, 8:24] = [40, 60, 200, 255]
        r[12:20, 12:20] = [255, 0, 255, 255]  # the hole of a ring
        r[9, 9] = [255, 0, 255, 255]  # a one-pixel highlight of the background colour
        b, info = pxw.remove_background(r)
        self.assertEqual(int(b[15, 15, 3]), 255)
        b, info = pxw.remove_background(r, holes=4)
        self.assertEqual(int(b[15, 15, 3]), 0)
        self.assertEqual(int(b[9, 9, 3]), 255)
        self.assertEqual(info["enclosed_cleared"], 64)

    def ramp(self):
        g = np.zeros((16, 64, 4), np.uint8)
        g[..., 3] = 255
        for i in range(16):
            g[:, i * 4:(i + 1) * 4, :3] = i * 17
        return g

    def test_linear_dither_keeps_the_light(self):
        """Each grey step dithered on black and white must average to its own linear light (within a Bayer step)."""
        g, pal = self.ramp(), np.array([[0, 0, 0], [255, 255, 255]], np.uint8)
        for space, ok in (("linear", True), ("srgb", False)):
            q = pxw.quantise(g, pal, "bayer4", space)
            err = max(abs((q[:, i * 4:(i + 1) * 4, 0] == 255).mean() - pxw._linear(np.array([i * 17]))[0])
                      for i in range(16))
            self.assertEqual(err < 0.04, ok, (space, err))

    def test_dither_cap_keeps_far_pairs_apart(self):
        g = self.ramp()
        bw = np.array([[0, 0, 0], [255, 255, 255]], np.uint8)
        self.assertTrue(np.array_equal(pxw.quantise(g, bw, "bayer4", max_step=0.12), pxw.quantise(g, bw)))
        greys = np.array([[110, 110, 110], [128, 128, 128]], np.uint8)  # about 0.05 apart in OKLab lightness
        flat = np.full((8, 8, 4), 119, np.uint8)
        flat[..., 3] = 255
        q = pxw.quantise(flat, greys, "bayer4", "linear", max_step=0.12)
        self.assertEqual(len(pxw.opaque_colours(q)), 2)

    def test_swap_round_trip_and_unmapped_colour(self):
        save(draw_sprite(), self.dir / "p.png")
        cols = [pxw._hex(c) for c in pxw.opaque_colours(draw_sprite())]
        fwd = {c: "%06x" % (int(c, 16) ^ 0x0f0f0f) for c in cols}
        (self.dir / "f.json").write_text(json.dumps(fwd))
        (self.dir / "b.json").write_text(json.dumps({v: k for k, v in fwd.items()}))
        code, res = self.run_pxw("swap", "p.png", "q.png", "--map", "f.json")
        self.assertEqual(code, 0, res)
        self.assertFalse(np.array_equal(self.load("q.png"), draw_sprite()))
        self.run_pxw("swap", "q.png", "r.png", "--map", "b.json")
        self.assertTrue(np.array_equal(self.load("r.png"), draw_sprite()))
        (self.dir / "part.json").write_text(json.dumps(dict(list(fwd.items())[:2])))
        code, res = self.run_pxw("swap", "p.png", "s.png", "--map", "part.json")
        self.assertEqual(code, 1)
        self.assertEqual(len(res["unmapped"]), len(cols) - 2)

    def test_swap_by_palette_index_keeps_file_order(self):
        a = np.zeros((2, 2, 4), np.uint8)
        a[0, 0], a[1, 1] = [250, 0, 0, 255], [0, 0, 250, 255]
        save(a, self.dir / "a.png")
        (self.dir / "from.hex").write_text("fa0000\n0000fa\n")
        (self.dir / "to.hex").write_text("00fa00\n101010\n")
        code, _ = self.run_pxw("swap", "a.png", "b.png", "--from", "from.hex", "--to", "to.hex")
        b = self.load("b.png")
        self.assertEqual(code, 0)
        self.assertEqual(b[0, 0, :3].tolist(), [0, 250, 0])
        self.assertEqual(b[1, 1, :3].tolist(), [16, 16, 16])

    def test_corners_fix_stair_steps_but_not_real_corners(self):
        a = np.zeros((10, 14, 4), np.uint8)
        for i in range(6):  # a diagonal drawn with doubled steps: two pixels a row, each row one to the right
            a[i, i:i + 2] = INK + [255]
        line = (a[..., 3] > 0).sum()
        b, n = pxw.fix_corners(a)
        self.assertGreater(n, 0)
        on = b[..., 3] > 0
        self.assertTrue(on[0, 0] and on[5, 6])  # both ends kept
        ys, xs = np.nonzero(on)
        for y, x in zip(ys, xs):  # still one 8-connected line with no L-corner left
            self.assertFalse(on[y, x + 1] and y + 1 < 10 and on[y + 1, x + 1] and not on[y + 1, x]
                             if x + 1 < 14 else False)
        self.assertEqual(int(on.sum()), line - n)
        sq = np.zeros((8, 8, 4), np.uint8)
        sq[1:7, 1:7] = INK + [255]
        sq[2:6, 2:6] = RED + [255]
        self.assertEqual(pxw.fix_corners(sq)[1], 0)
        clean = np.zeros((6, 6, 4), np.uint8)
        for i in range(6):
            clean[i, i] = INK + [255]
        self.assertEqual(pxw.fix_corners(clean)[1], 0)

    def test_fog_lowers_contrast_and_stays_in_palette(self):
        save(draw_sprite(), self.dir / "p.png")
        rec = {"id": "far", "input": "p.png", "snap": False, "palette": "pico-8",
               "fog": {"colour": "194,195,199", "amount": 0.8}}
        (self.dir / "r.json").write_text(json.dumps(rec))
        code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["gates"]["colours_outside_palette"], 0)
        lum = lambda a: (a[a[..., 3] > 0][:, :3] @ [0.2126, 0.7152, 0.0722]).std()
        self.assertLess(lum(self.load("out/far.png")), 0.5 * lum(draw_sprite()))

    def test_heavy_fog_can_collapse_a_sparse_palette_without_failing(self):
        a = np.zeros((8, 8, 4), np.uint8)
        a[1:7, 1:4] = [255, 0, 77, 255]
        a[1:7, 4:7] = [0, 228, 54, 255]
        save(a, self.dir / "p.png")
        rec = {"id": "far", "input": "p.png", "snap": False, "background": "none", "clean": False,
               "palette": "pico-8", "fog": {"colour": "255,241,232", "amount": 0.99}}
        (self.dir / "r.json").write_text(json.dumps(rec))
        code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["gates"]["colours"], 1)
        self.assertTrue(res["gates"]["within_budget"])
        self.assertEqual(res["gates"]["colours_outside_palette"], 0)
        self.assertTrue(np.array_equal(self.load("out/far.png")[..., 3], a[..., 3]))


class TestFont(Base):
    """pxw.py font: a 3x1 atlas of 5x5 glyphs drawn at 4x, the third cell empty (a skipped letter)."""

    def atlas(self):
        A = ["01110", "10001", "11111", "10001", "10001"]
        I = ["111", "010", "010", "010", "111"]
        im = np.zeros((20, 60, 3), np.uint8)
        for col, g in ((0, A), (1, I)):
            for y, row in enumerate(g):
                for x, b in enumerate(row):
                    if b == "1":
                        im[y * 4:(y + 1) * 4, col * 20 + x * 4:col * 20 + (x + 1) * 4] = 255
        Image.fromarray(im).save(self.dir / "atlas.png")

    def test_atlas_to_ttf(self):
        try:
            from fontTools.ttLib import TTFont
        except ImportError:
            self.skipTest("fontTools not installed")
        self.atlas()
        code, res = self.run_pxw("font", "atlas.png", "f.ttf", "--grid", "3x1", "--chars", "AIB", "--px", "5x5")
        self.assertEqual(code, 1)
        self.assertEqual(res["missing"], ["B"])
        self.assertEqual(res["glyphs"], 2)
        f = TTFont(self.dir / "f.ttf")
        cmap = f.getBestCmap()
        self.assertIn(ord("A"), cmap)
        glyf = f["glyf"]
        a = glyf[cmap[ord("A")]]
        self.assertEqual(a.numberOfContours, 8)  # one contour per row run: 1+2+1+2+2
        self.assertEqual(f["hmtx"][cmap[ord("I")]][0], 4 * 200)  # trimmed to 3 px ink + 1 gap
        self.assertEqual(glyf[cmap[ord("B")]].numberOfContours, 0)
        code, res = self.run_pxw("font", "atlas.png", "g.ttf", "--grid", "3x1", "--chars", "AI ", "--px", "5x5")
        self.assertEqual(code, 0, res)

    def test_too_many_chars(self):
        self.atlas()
        code, res = self.run_pxw("font", "atlas.png", "f.ttf", "--grid", "3x1", "--chars", "ABCD")
        self.assertEqual(code, 1)


class TestNormals(Base):
    def disc(self):
        y, x = np.mgrid[:20, :20]
        a = np.zeros((20, 20, 4), np.uint8)
        a[(x - 9.5) ** 2 + (y - 9.5) ** 2 < 64] = [200, 60, 60, 255]
        return a

    def test_disc_reads_as_a_dome_and_keeps_alpha(self):
        save(self.disc(), self.dir / "d.png")
        code, res = self.run_pxw("normals", "d.png", "out", "--relit")
        self.assertEqual(code, 0, res)
        self.assertTrue(0.5 < res["mean_normal_z"] < 0.97, res)
        n = self.load("out/d_n.png")
        self.assertTrue(np.array_equal(n[..., 3], self.disc()[..., 3]))
        self.assertEqual(n[0, 0, :3].tolist(), [128, 128, 255])
        self.assertLess(n[10, 3, 0], 100)   # left rim faces left
        self.assertGreater(n[10, 16, 0], 156)
        self.assertGreater(n[3, 10, 1], 156)  # top rim faces up (OpenGL green)
        self.assertTrue((self.dir / "out/d_relit.png").exists())
        code, res = self.run_pxw("normals", "d.png", "dx", "--green-down")
        self.assertLess(self.load("dx/d_n.png")[3, 10, 1], 100)

    def test_sheet_cells_are_independent(self):
        d = self.disc()
        save(np.concatenate([d, d], axis=1), self.dir / "s.png")
        code, res = self.run_pxw("normals", "s.png", "out", "--frame-size", "20x20")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["cells"], 2)
        n = self.load("out/s_n.png")
        self.assertTrue(np.array_equal(n[:, :20], n[:, 20:]))
        code, res = self.run_pxw("normals", "s.png", "out", "--frame-size", "15x20")
        self.assertEqual(code, 1)


class OverlapTest(unittest.TestCase):
    """overlap: repaint silhouette vs the guide render; raw and bbox-fitted IoU, warn 0.85, fail 0.70."""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.dir = Path(self.td.name)
        g = np.zeros((80, 80, 4), np.uint8)
        g[20:60, 25:55] = [150, 150, 150, 255]  # clay crate with alpha
        save(g, self.dir / "guide.png")

    def tearDown(self):
        self.td.cleanup()

    def paint(self, name, box):
        a = np.zeros((80, 80, 4), np.uint8)
        a[...] = [250, 250, 250, 255]  # flat background, no alpha: keyed from the border
        y0, y1, x0, x1 = box
        a[y0:y1, x0:x1] = [140, 80, 30, 255]
        a[y0 + 8:y0 + 12, x0 + 4:x1 - 4] = [250, 250, 250, 255]  # a light plank stripe: a hole the fill closes
        save(a, self.dir / name)

    def run_overlap(self, *names):
        r = subprocess.run([sys.executable, str(PXW), "overlap", str(self.dir / "guide.png")] +
                           [str(self.dir / n) for n in names], capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)

    def test_pass_warn_fail(self):
        self.paint("same.png", (20, 60, 25, 55))
        self.paint("thin.png", (20, 60, 25, 47))      # IoU 0.73: warn band
        self.paint("moved.png", (2, 22, 2, 17))       # half size, off-centre: fails raw, fits back
        code, res = self.run_overlap("same.png", "thin.png", "moved.png")
        self.assertEqual(code, 1)
        v = {r["file"]: r for r in res["results"]}
        self.assertEqual(v["same.png"]["verdict"], "pass")
        self.assertGreater(v["same.png"]["iou"], 0.97)
        self.assertEqual(v["thin.png"]["verdict"], "warn")
        self.assertEqual(v["moved.png"]["verdict"], "fail")
        self.assertGreater(v["moved.png"]["iou_fit"], 0.9)
        self.assertIn("fitted", v["moved.png"]["note"])
        self.assertEqual(res["failed"], ["moved.png"])
        code, res = self.run_overlap("same.png")
        self.assertEqual(code, 0)
        self.assertTrue(res["ok"])


class ShadowTest(unittest.TestCase):
    """shadow: feet anchor on the lowest opaque row's centre, shadow centred under it, engine pivots."""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.dir = Path(self.td.name)
        a = np.zeros((40, 30, 4), np.uint8)
        a[5:30, 8:22] = [120, 70, 30, 255]   # a post
        a[30:34, 10:16] = [90, 50, 20, 255]  # an off-centre foot: the lowest row is x 10..15
        save(a, self.dir / "prop.png")

    def tearDown(self):
        self.td.cleanup()

    def run_shadow(self, *args, src="prop.png"):
        r = subprocess.run([sys.executable, str(PXW), "shadow", str(self.dir / src), str(self.dir / "out")] +
                           list(args), capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)

    def test_anchor_and_soft_shadow(self):
        code, res = self.run_shadow()
        self.assertEqual(code, 0, res)
        self.assertEqual(res["pixel"], [13.0, 34.0])
        j = json.loads((self.dir / "out" / "prop_anchor.json").read_text())
        self.assertEqual(j["engines"]["unity"]["pivot"], [round(13 / 30, 4), round(1 - 34 / 40, 4)])
        self.assertEqual(j["engines"]["phaser"]["setOrigin"], [round(13 / 30, 4), 0.85])
        self.assertEqual(j["engines"]["godot"]["offset"], [2.0, -14.0])
        al = np.array(Image.open(self.dir / "out" / "prop_shadow.png"))[..., 3].astype(float)
        self.assertGreater(len(np.unique(al)), 3)  # soft
        ys, xs = np.mgrid[0:al.shape[0], 0:al.shape[1]]
        cx = (al * xs).sum() / al.sum() + 0.5 + j["shadow"]["offset"][0]
        cy = (al * ys).sum() / al.sum() + 0.5 + j["shadow"]["offset"][1]
        self.assertAlmostEqual(cx, 13.0, delta=0.5)
        self.assertAlmostEqual(cy, 34.0, delta=0.5)

    def test_pixel_cast_and_guide(self):
        code, res = self.run_shadow("--style", "pixel", "--shape", "cast", "--opacity", "0.5")
        self.assertEqual(code, 0, res)
        al = np.array(Image.open(self.dir / "out" / "prop_shadow.png"))[..., 3]
        self.assertEqual(set(np.unique(al)) - {0}, {128})
        flat = np.zeros((40, 30, 4), np.uint8)
        flat[...] = [250, 250, 250, 255]
        flat[10:36, 4:12] = [20, 20, 20, 255]
        save(flat, self.dir / "guide.png")
        code, res = self.run_shadow("--guide", str(self.dir / "guide.png"))
        self.assertEqual(res["pixel"], [8.0, 36.0])

    def test_empty_fails(self):
        save(np.zeros((8, 8, 4), np.uint8), self.dir / "empty.png")
        code, res = self.run_shadow(src="empty.png")
        self.assertEqual(code, 1)
        self.assertFalse(res["ok"])


class TestPa20(Base):
    """Technique harvest pa20: JASC palettes, RotSprite, FS dither, ramps, palette sort, tilesets, sheet tags,
    thick outlines, onion skin."""

    def test_jasc_pal_header_is_skipped(self):
        (self.dir / "t.pal").write_text("JASC-PAL\n0100\n3\n255 0 0\n0 255 0\n0 0 255\n", encoding="utf-8")
        pal = pxw.load_palette(str(self.dir / "t.pal"), ordered=True)
        self.assertEqual(pal.tolist(), [[255, 0, 0], [0, 255, 0], [0, 0, 255]])

    def diag(self):
        a = np.zeros((24, 24, 4), np.uint8)
        yy, xx = np.mgrid[:24, :24]
        a[(abs(xx - yy) <= 2) & (xx > 3) & (xx < 20)] = [200, 200, 220, 255]
        a[(abs(xx - yy) == 3) & (xx > 2) & (xx < 21)] = INK + [255]
        return a

    @staticmethod
    def orphans(a):
        k = pxw._key(a)
        p = np.pad(k, 1, constant_values=-1)
        same = sum((p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] == k) for dy, dx in pxw.N4)
        return int(((same == 0) & (a[..., 3] > 0)).sum())

    def test_scale2x_keeps_colours_and_doubles(self):
        a = self.diag()
        b = pxw.scale2x(a)
        self.assertEqual(b.shape, (48, 48, 4))
        self.assertEqual(len(pxw.opaque_colours(b)), len(pxw.opaque_colours(a)))
        self.assertTrue((pxw.scale2x(np.full((3, 3, 4), 7, np.uint8)) == 7).all())

    def test_rotsprite_leaves_fewer_orphans_than_nearest(self):
        a = self.diag()
        save(a, self.dir / "d.png")
        code, res = self.run_pxw("rotate", "d.png", "r.png", "--deg", "30")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["new_colours"], 0)
        near = pxw.rotate_sprite(a, 30, method="nearest")
        self.assertLess(self.orphans(self.load("r.png")), self.orphans(near))
        self.assertTrue((pxw.rotate_sprite(a, 0) == a).all())

    def test_fs_dither_stays_in_palette_and_strength_zero_is_plain(self):
        g = np.zeros((8, 32, 4), np.uint8)
        g[..., :3] = np.linspace(0, 255, 32)[None, :, None].astype(np.uint8)
        g[..., 3] = 255
        g[0, 0, 3] = 0
        pal = np.array([[0, 0, 0], [128, 128, 128], [255, 255, 255]], np.uint8)
        fs = pxw.quantise(g, pal, "fs")
        self.assertTrue(set(map(tuple, pxw.opaque_colours(fs).tolist())) <= set(map(tuple, pal.tolist())))
        self.assertEqual(fs[0, 0, 3], 0)
        self.assertFalse((fs == pxw.quantise(g, pal)).all())
        self.assertTrue((pxw.quantise(g, pal, "fs", strength=0) == pxw.quantise(g, pal)).all())
        # mean tone tracks the gradient better than plain nearest
        err = lambda q: abs(q[1:, :, 0].astype(float).mean(0) - g[1:, :, 0].mean(0)).mean()
        self.assertLess(err(fs), err(pxw.quantise(g, pal)))

    def test_atkinson_dither_is_quieter_than_fs(self):
        g = np.zeros((16, 64, 4), np.uint8)
        g[..., :3] = np.linspace(0, 255, 64)[None, :, None].astype(np.uint8)
        g[..., 3] = 255
        pal = np.array([[0, 0, 0], [64, 64, 64], [128, 128, 128], [192, 192, 192], [255, 255, 255]], np.uint8)
        at, fs = pxw.quantise(g, pal, "atkinson"), pxw.quantise(g, pal, "fs")
        self.assertTrue(set(map(tuple, pxw.opaque_colours(at).tolist())) <= set(map(tuple, pal.tolist())))
        self.assertFalse((at == fs).all())
        lone = lambda q: sum(int(all((q[y, x, 0] != q[y + dy, x + dx, 0]) for dy, dx in pxw.N4))
                             for y in range(1, 15) for x in range(1, 63))
        self.assertLess(lone(at), lone(fs))
        save(g, self.dir / "g.png")
        code, res = self.run_pxw("palette", "g.png", "a.png", "--palette", "pico-8", "--dither", "atkinson")
        self.assertEqual(code, 0, res)

    def test_swap_ramp_and_step(self):
        (self.dir / "ramp.hex").write_text("101010\n505050\n909090\nd0d0d0\nffffff\n", encoding="utf-8")
        code, res = self.run_pxw("swap", "potion.png", "g.png", "--ramp", "ramp.hex")
        self.assertEqual(code, 0, res)
        g = self.load("g.png")
        self.assertEqual(tuple(g[g[..., 3] > 0][:, :3][np.argmin(pxw.oklab(g[g[..., 3] > 0][:, :3])[:, 0])]),
                         (16, 16, 16))
        self.assertTrue((g[..., 3] == self.sprite[..., 3]).all())
        mask = np.zeros_like(self.sprite)
        mask[8:16] = 255
        save(mask, self.dir / "m.png")
        pal = np.array([INK, [100, 20, 30], RED, PINK, GLASS, CORK], np.uint8)
        (self.dir / "p.hex").write_text("\n".join(pxw._hex(c) for c in pal), encoding="utf-8")
        code, res = self.run_pxw("swap", "potion.png", "s.png", "--step", "-1", "--mask", "m.png", "--palette", "p.hex")
        s = self.load("s.png")
        red = (self.sprite[..., :3] == RED).all(-1)
        self.assertTrue((s[8:][red[8:]][:, :3] == [100, 20, 30]).all())
        self.assertTrue((s[:8] == self.sprite[:8]).all())
        self.assertEqual(pxw.ramp_step(pal, np.array(RED, np.uint8), 1).tolist(), PINK)

    def two_materials(self):
        """A gold coin and a face whose tones lie close: by hue and chroma gold steps up into skin."""
        gold, skin = [[120, 84, 30], [176, 128, 44], [226, 178, 62]], [[150, 92, 66], [204, 142, 104], [238, 188, 150]]
        a = np.zeros((20, 40, 4), np.uint8)
        for x0, ramp in ((0, gold), (20, skin)):
            for i, c in enumerate(ramp):
                a[2 + 3 * i:18 - 2 * i, x0 + 2 + 2 * i:x0 + 18 - 2 * i] = c + [255]
        a[1, 2:38] = a[18, 2:38] = [24, 20, 30, 255]
        return a, gold, skin

    def test_swap_step_keeps_to_the_material(self):
        a, gold, skin = self.two_materials()
        save(a, self.dir / "two.png")
        code, res = self.run_pxw("swap", "two.png", "up.png", "--step", 1)
        self.assertEqual((code, res["by"]), (0, "touch"), res)
        up = self.load("up.png")
        for ramp in (gold, skin):
            for c, want in zip(ramp, ramp[1:] + ramp[-1:]):  # the lightest has no next step and stays
                self.assertTrue((up[(a[..., :3] == c).all(-1)][:, :3] == want).all(), (c, want, res))
        self.run_pxw("swap", "two.png", "down.png", "--step", -1)
        down = self.load("down.png")
        for ramp in (gold, skin):
            for want, c in zip(ramp, ramp[1:]):
                self.assertTrue((down[(a[..., :3] == c).all(-1)][:, :3] == want).all(), (c, want))
        self.run_pxw("swap", "two.png", "old.png", "--step", 1, "--by", "colour")  # as before 1.53.0
        old, pal = self.load("old.png"), pxw.opaque_colours(a)
        self.assertTrue((old != up).any())
        for c in pal.tolist():
            self.assertTrue((old[(a[..., :3] == c).all(-1) & (a[..., 3] > 0)][:, :3] == pxw.ramp_step(pal, np.array(c, np.uint8), 1)).all())

    def test_swap_step_is_the_same_in_every_frame(self):
        a, gold, skin = self.two_materials()
        b = a.copy()
        b[:, 20:] = 0  # the face is gone, and with it what touches what
        (self.dir / "fr").mkdir()
        save(a, self.dir / "fr" / "0.png")
        save(b, self.dir / "fr" / "1.png")
        code, res = self.run_pxw("swap", "fr", "fo", "--step", 1)
        self.assertEqual(code, 0, res)
        x, y = self.load("fo/0.png"), self.load("fo/1.png")
        self.assertTrue((x[:, :20] == y[:, :20]).all())

    def test_palette_sort(self):
        pal = np.array([[255, 255, 255], [255, 0, 0], [0, 0, 0], [0, 0, 255]], np.uint8)
        self.assertEqual(pxw.sort_palette(pal, "luma")[0].tolist(), [0, 0, 0])
        hue = pxw.sort_palette(pal, "hue").tolist()
        self.assertEqual(hue[:2], [[0, 0, 0], [255, 255, 255]])  # greys first
        self.assertEqual(pxw.sort_palette(pal, "sat")[-1].tolist() in ([255, 0, 0], [0, 0, 255]), True)
        code, res = self.run_pxw("palette", "potion.png", "q.png", "--palette", "pico-8", "--gpl", "q.gpl")
        labs = pxw.oklab(np.array([pxw.parse_rgb(h) for h in res["palette"]]))[:, 0]
        self.assertTrue((np.diff(labs) >= 0).all())

    def test_tileset_dedupes_with_flips(self):
        rng = np.random.default_rng(3)
        base = [rng.integers(0, 255, (8, 8, 4)).astype(np.uint8) for _ in range(4)]
        for b in base:
            b[..., 3] = 255
        img = np.zeros((32, 32, 4), np.uint8)
        for i in range(16):
            t = base[i % 4]
            t = t[:, ::-1] if i % 3 == 1 else t[::-1] if i % 3 == 2 else t
            img[(i // 4) * 8:(i // 4 + 1) * 8, (i % 4) * 8:(i % 4 + 1) * 8] = t
        save(img, self.dir / "map.png")
        code, res = self.run_pxw("tileset", "map.png", "ts", "--cell", "8", "--flip")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["tiles"], 4)
        m = json.loads((self.dir / "ts" / "tilemap.json").read_text())
        tiles = self.load("ts/tiles.png")
        for i, (t, fx, fy) in enumerate(m["map"]):  # rebuild the map from tiles + flags
            tile = tiles[(t // m["columns"]) * 8:(t // m["columns"] + 1) * 8, (t % m["columns"]) * 8:(t % m["columns"] + 1) * 8]
            tile = tile[:, ::-1] if fx else tile
            tile = tile[::-1] if fy else tile
            self.assertTrue((tile == img[(i // 4) * 8:(i // 4 + 1) * 8, (i % 4) * 8:(i % 4 + 1) * 8]).all())
        code, res = self.run_pxw("tileset", "map.png", "ts2", "--cell", "8")
        self.assertGreater(res["tiles"], 4)

    def test_tags_extrude_and_sequence(self):
        self.assertEqual(pxw.tag_sequence([pxw.parse_tag("idle:0-3:pingpong", 4)], 4), [0, 1, 2, 3, 2, 1])
        self.assertEqual(pxw.tag_sequence([pxw.parse_tag("a:1-2:reverse:2", 4)], 4), [2, 1, 2, 1])
        self.assertEqual(pxw.tag_sequence([pxw.parse_tag("b:0-2:pingpong_reverse", 3)], 3), [2, 1, 0, 1])
        self.assertEqual(pxw.tag_sequence([], 3), [0, 1, 2])
        f = [np.full((4, 4, 4), v, np.uint8) for v in (10, 200)]
        sheet, rects = pxw.extrude_sheet(f, 2)
        self.assertEqual(sheet.shape, (8, 16, 4))
        self.assertEqual(rects[1], dict(x=10, y=2, w=4, h=4))
        self.assertTrue((sheet[:, 8:] == 200).all() and (sheet[:, :8] == 10).all())
        frames = []
        for i in range(4):
            a = np.zeros((16, 16, 4), np.uint8)
            a[..., :3] = [255, 0, 255]
            a[..., 3] = 255
            a[4:12, 4 + i % 2:12 + i % 2] = RED + [255]
            save(a, self.dir / f"f{i}.png")
            frames.append(f"f{i}.png")
        code, res = self.run_pxw("anim", *frames, "an", "--scale", "1", "--extrude", "1", "--tag", "loop:0-3:pingpong:2",
                                 "--name", "x")
        self.assertEqual(code, 0, res)
        meta = json.loads((self.dir / "an" / "x_sheet.json").read_text())
        self.assertEqual(meta["meta"]["frameTags"][0], {"name": "loop", "from": 0, "to": 3, "direction": "pingpong",
                                                        "repeat": "2"})
        self.assertEqual(meta["frames"][1]["x"], 19)
        self.assertEqual(self.load("an/x_sheet.png").shape[:2], (18, 72))

    def test_thick_outline_shapes(self):
        a = np.zeros((16, 20, 4), np.uint8)
        a[4:12, 4:16] = RED + [255]
        n = {s: int(pxw.outline_band(a, 2, s).sum()) for s in ("square", "circle", "diamond")}
        self.assertEqual(n["square"], 96)
        self.assertLess(n["diamond"], n["square"])
        self.assertEqual(int(pxw.outline_band(a, 2, "square", inside=True).sum()), 64)
        save(a, self.dir / "b.png")
        code, res = self.run_pxw("clean", "b.png", "o.png", "--outline", "0,0,0", "--outline-width", "2")
        o = self.load("o.png")
        self.assertEqual(res["outlined"], n["diamond"])
        self.assertTrue((o[4:12, 4:16, :3] == RED).all())  # outside band leaves the sprite alone
        self.assertEqual(tuple(o[2, 8]), (0, 0, 0, 255))
        code, res = self.run_pxw("clean", "potion.png", "p.png", "--outline", "auto")
        self.assertEqual(code, 0)  # default 1 px path unchanged

    def test_review_page_has_onion_and_tag_player(self):
        (self.dir / "review-extra.json").write_text(json.dumps([dict(key="k", title="t", sheet_json="an/x_sheet.json",
                                                                     images=[])]), encoding="utf-8")
        r = subprocess.run([sys.executable, str(PXW), "review", str(self.dir), "--print-page"], capture_output=True,
                           text=True)
        self.assertIn("class=player", r.stdout)
        self.assertIn("onion", r.stdout)
        self.assertIn("globalAlpha = 0.3", r.stdout)
        self.assertIn("pingpong", r.stdout)
        self.assertIn("an/x_sheet.json", r.stdout)


def _drifting_upscale(kind, n=32, seed=7):
    """A 32x32 sprite on 16 colours, upscaled with cells of varying width: random 7-9 px (jitter) or 8 +- 0.9
    on a slow sine (drift). A uniform grid cannot fit either."""
    rng = np.random.default_rng(seed)
    pal = rng.integers(0, 256, (16, 3)).astype(np.uint8)
    f = np.kron(rng.random((n // 4, n // 4)), np.ones((4, 4))) + rng.random((n, n)) * 0.35
    gt = np.dstack([pal[(f * 37).astype(int) % 16], np.full((n, n), 255, np.uint8)])
    if kind == "jitter":
        wx, wy = rng.integers(7, 10, n), rng.integers(7, 10, n)
    else:
        wx = wy = np.diff(np.round(np.cumsum(np.r_[0, 8 + 0.9 * np.sin(np.arange(n) / 5)]))).astype(int)
    cx, cy = np.r_[0, np.cumsum(wx)], np.r_[0, np.cumsum(wy)]
    xi = np.searchsorted(cx, np.arange(cx[-1]), side="right") - 1
    yi = np.searchsorted(cy, np.arange(cy[-1]), side="right") - 1
    return gt, gt[yi][:, xi]


class TestElastic(Base):
    def check(self, kind):
        gt, big = _drifting_upscale(kind, seed=4)
        out, info = pxw.snap_grid(big)
        self.assertEqual(info["grid"], "elastic")  # auto: the uniform fit is weak
        self.assertEqual(info["native"], [32, 32])
        match = (np.abs(out[..., :3].astype(int) - gt[..., :3]).max(-1) <= 24).mean()
        self.assertGreaterEqual(match, 0.98)
        off, oi = pxw.snap_grid(big, elastic=False)
        self.assertEqual(oi["grid"], "uniform")
        self.assertTrue(oi["native"] != [32, 32] or
                        (np.abs(off[..., :3].astype(int) - gt[..., :3]).max(-1) <= 24).mean() < match)

    def test_jitter(self):
        self.check("jitter")

    def test_drift(self):
        self.check("drift")

    def test_uniform_grid_stays_uniform_and_cli_flag(self):
        save(upscale(self.sprite, 4), self.dir / "big.png")
        code, res = self.run_pxw("snap", "big.png", "s.png")
        self.assertEqual((code, res["grid"]), (0, "uniform"))
        code, res = self.run_pxw("snap", "big.png", "e.png", "--elastic", "on")
        self.assertEqual((code, res["grid"], res["native"]), (0, "elastic", [16, 16]))
        self.assertTrue(np.array_equal(self.load("e.png"), self.load("s.png")))


class TestStack(Base):
    def test_stack_turns_slices_without_new_colours(self):
        sl = np.zeros((4 * 8, 8, 4), np.uint8)
        cols = [[200, 40, 40], [40, 200, 40], [40, 40, 200], [230, 230, 60]]
        for z in range(4):
            sl[z * 8 + 2:z * 8 + 6, 1:7] = cols[z] + [255]
        save(sl, self.dir / "slices.png")
        code, res = self.run_pxw("stack", "slices.png", "sheet.png", "--angles", 8, "--gif", "t.gif")
        self.assertEqual(code, 0, res)
        self.assertEqual((res["slices"], res["new_colours"]), (4, 0))
        fw, fh = res["frame"]
        self.assertEqual((fw, fh), (12, 15))  # ceil(hypot(8, 8)) wide, + 3 layers of 1 px up
        sheet = self.load("sheet.png")
        self.assertEqual(sheet.shape[:2], (fh, fw * 8))
        f0, f2 = sheet[:, :fw], sheet[:, 2 * fw:3 * fw]
        # the top slice is drawn last and highest; a quarter turn makes the long bar stand upright
        top = np.argwhere((f0[..., :3] == cols[3]).all(-1))
        self.assertEqual(top[:, 0].min(), 2 + 2)
        bar = np.argwhere((f2[..., :3] == cols[3]).all(-1))
        self.assertGreater(np.ptp(bar[:, 0]), np.ptp(bar[:, 1]))
        self.assertTrue((self.dir / "t.gif").exists())


    def test_carve_keeps_only_what_all_four_views_cover(self):
        # a 6 wide, 10 long, 4 tall box with a 2 tall cabin over its middle; views on white with gaps
        W, L, H = 6, 10, 6
        red, blue = [200, 40, 40], [40, 80, 220]
        top = np.full((L, W, 3), 255, np.uint8); top[:] = red; top[3:7, 1:5] = blue
        side = np.full((H, L, 3), 255, np.uint8); side[2:6] = red; side[0:2, 3:7] = blue
        fr = np.full((H, W, 3), 255, np.uint8); fr[2:6] = red; fr[0:2, 1:5] = blue
        gap = np.full((H + 4, 3, 3), 255, np.uint8)
        def pad(v):
            p = np.full((H + 4, v.shape[1], 3), 255, np.uint8); p[:v.shape[0]] = v; return p
        sheet = np.concatenate([gap, pad(top), gap, pad(side), gap, pad(fr), gap, pad(fr), gap], 1)
        save(np.dstack([sheet, np.full(sheet.shape[:2], 255, np.uint8)]), self.dir / "views.png")
        code, res = self.run_pxw("carve", "views.png", "slices.png")
        self.assertEqual(code, 0, res)
        self.assertEqual((res["slices"], res["slice"]), (H, [W, L]))
        vol = self.load("slices.png")[..., 3].reshape(H, L, W) > 0
        self.assertEqual(int(vol.sum()), 4 * W * L + 2 * 4 * 4)  # body plus cabin, nothing else
        self.assertFalse(vol[5, 0].any())  # the cabin layer is empty over the bonnet
        code, res = self.run_pxw("stack", "slices.png", "sheet.png", "--count", H, "--angles", 4,
                                 "--squash", 0.75, "--outline", "101010")
        self.assertEqual((code, res["new_colours"]), (0, 0), res)
        f0 = self.load("sheet.png")[:, :res["frame"][0]]
        ring = (f0[..., :3] == 16).all(-1) & (f0[..., 3] > 0)
        body = f0[..., 3] > 0
        # one ring outside the body, none inside it
        self.assertTrue(ring.any())
        inner = body & ~ring
        self.assertFalse((ring[1:-1, 1:-1] & inner[:-2, 1:-1] & inner[2:, 1:-1] & inner[1:-1, :-2] & inner[1:-1, 2:]).any())

    def test_carve_overhang_hides_footing_from_top(self):
        # wide red roof slab over a narrower grey post with a grey footing under the eave
        roof, grey = [200, 40, 40], [120, 120, 120]
        top = np.zeros((10, 10, 4), np.uint8); top[:] = roof + [255]
        side = np.zeros((8, 10, 4), np.uint8)
        side[0:2] = roof + [255]; side[2:7, 3:7] = grey + [255]; side[7, 1:9] = grey + [255]
        sl, vol = pxw.carve_views(top, side, side, side)
        foot = sl[0]
        self.assertTrue((foot[..., 3] > 0).any())
        opaque = foot[foot[..., 3] > 0][:, :3]
        self.assertFalse((opaque == roof).all(-1).any())  # the footing is never painted with the roof

    def test_carve_bevel_cuts_box_corners_but_keeps_walls_and_a_thin_antenna(self):
        vol = np.zeros((14, 12, 12), bool)
        vol[0:10, 1:11, 1:11] = True        # 10x10x10 box
        vol[10:14, 5:7, 5:7] = True         # 2x2 antenna on top
        out = pxw._bevel_corners(vol, 1)
        self.assertFalse(out[0, 1, 1] or out[9, 10, 10])   # outer corners gone
        self.assertTrue(out[5, 1, 5] and out[0, 5, 5])     # wall middles stay
        self.assertTrue(out[13, 5:7, 5:7].all())           # antenna tip stays
        self.assertEqual(int((vol & ~out).sum()), 8)       # only the eight corners

    def test_carve_strip_outline_drops_dark_border_not_dark_solid(self):
        img = np.zeros((12, 20, 4), np.uint8)
        img[1:11, 1:9] = [30, 20, 30, 255]; img[2:10, 2:8] = [200, 180, 150, 255]  # outlined light part
        img[1:11, 11:19] = [35, 35, 40, 255]                                         # solid dark tyre
        out, n = pxw._strip_outline(img)
        self.assertEqual(n, 32)                                                      # the light part's whole ring
        self.assertFalse(out[1, 1:9, 3].any() or out[1:11, 1, 3].any())
        self.assertTrue((out[1:11, 11:19, 3] == 255).all())                          # tyre intact

    def test_carve_round_leaves_a_square_base_square(self):
        # square base 8x8 two tall, round-able 4x4 column above it
        top = np.full((8, 8, 3), 255, np.uint8); top[:] = [90, 90, 90]
        side = np.full((6, 8, 3), 255, np.uint8); side[4:6] = [90, 90, 90]; side[0:4, 2:6] = [200, 200, 60]
        gap = np.full((8, 3, 3), 255, np.uint8)
        def pad(v):
            p = np.full((8, v.shape[1], 3), 255, np.uint8); p[:v.shape[0]] = v; return p
        sheet = np.concatenate([gap, pad(top), gap, pad(side), gap, pad(side), gap, pad(side), gap], 1)
        save(np.dstack([sheet, np.full(sheet.shape[:2], 255, np.uint8)]), self.dir / "v.png")
        code, res = self.run_pxw("carve", "v.png", "s.png", "--round")
        self.assertEqual(code, 0, res)
        vol = self.load("s.png")[..., 3].reshape(6, 8, 8) > 0
        self.assertEqual(int(vol[0].sum()), 64)       # base keeps its corners
        self.assertLess(int(vol[5].sum()), 16)        # the column is clipped round

class TestRamp(Base):
    def test_hue_ramp_leans_and_is_not_chalky(self):
        for base in ([190, 38, 51], [74, 154, 58], [42, 91, 215], [224, 192, 64]):
            ramp = pxw.hue_ramp(base, 5)
            lab = pxw.oklab(ramp.astype(float))
            self.assertTrue((np.diff(lab[:, 0]) > 0).all(), base)  # dark to light
            self.assertFalse(pxw.ramp_report(ramp)["ramp_chalky"], base)
        ramp = pxw.hue_ramp([74, 154, 58], 5)  # green: lights lean toward yellow, darks toward blue
        self.assertGreater(ramp[-1][0], ramp[-1][2])
        self.assertGreater(ramp[0][2], ramp[0][0])

    def test_check_flags_a_chalky_ramp_and_passes_a_good_one(self):
        (self.dir / "chalky.hex").write_text("3a1020\n8a2030\nc84050\nf0d8dc\n", encoding="utf-8")
        code, res = self.run_pxw("ramp", "--check", "chalky.hex")
        self.assertEqual(code, 1, res)
        self.assertTrue(res["ramp_chalky"])
        code, res = self.run_pxw("ramp", "--base", "4a9a3a", "--steps", 4, "--gpl", "g.gpl")
        self.assertEqual(code, 0, res)
        (self.dir / "good.hex").write_text("\n".join(res["steps"]), encoding="utf-8")
        code, res = self.run_pxw("ramp", "--check", "good.hex")
        self.assertEqual(code, 0, res)
        self.assertFalse(res["ramp_chalky"])
        self.assertTrue((self.dir / "g.gpl").exists())


def draw_fighter(sword=False, colour=(40, 90, 200)):
    """A 10x20 standing figure: head, body, two legs with feet at the bottom row; with sword=True a blade raised on
    the right widens the box without moving the feet."""
    w = 16 if sword else 10
    a = np.zeros((20, w, 4), np.uint8)
    a[1:6, 3:7] = [230, 190, 150, 255]
    a[6:14, 2:8] = list(colour) + [255]
    a[14:20, 2:4] = INK + [255]
    a[14:20, 6:8] = INK + [255]
    if sword:
        a[0:12, 12:14] = [200, 200, 210, 255]
        a[8:10, 8:12] = [200, 200, 210, 255]
    return a


class TestActionInputs(Base):
    def setUp(self):
        super().setUp()
        save(draw_fighter(), self.dir / "stance.png")
        save(draw_fighter(sword=True), self.dir / "swing.png")

    def test_stance_on_strip_loop_closed(self):
        code, res = self.run_pxw("action-inputs", "stance.png", "out")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["size"], [1056, 608])
        self.assertEqual(res["scale"], 16)  # 304 // 19 opaque rows
        self.assertTrue(res["loop_closed"])
        f, l = self.load("out/action_first.png"), self.load("out/action_last.png")
        self.assertEqual(f.shape[:2], (608, 1056))
        self.assertTrue((f == l).all())
        g, k = res["ground_y"], res["scale"]
        x0, y0, x1, y1 = res["boxes"][0]
        self.assertEqual(y1, g)  # feet on the ground line
        self.assertEqual((x0 + x1) / 2, 528)  # symmetric feet at the centre
        self.assertEqual(f[g - k:g, x0:x0 + 2 * k, :3].reshape(-1, 3).tolist(), [INK] * (2 * k * k))  # whole-number scale
        self.assertEqual(f[g - 1, x0 + 2 * k, :3].tolist(), f[g - 1, 0, :3].tolist())  # strip shows between the legs
        bgc, flc = f[5, 5, :3].tolist(), f[g, 5, :3].tolist()
        self.assertEqual(bgc, [255, 0, 255])
        self.assertEqual(flc, [204, 0, 204])  # strip darker than the background, across the width
        self.assertEqual(f[g, 1050, :3].tolist(), flc)
        self.assertEqual(len(np.unique(f[..., :3].reshape(-1, 3), axis=0)), 5)  # bg, strip, 3 sprite colours: nothing new
        side = json.loads((self.dir / "out" / "action_inputs.json").read_text())
        self.assertIn("only the character moves", side["prompt"])

    def test_end_pose_keeps_scale_ground_and_feet(self):
        code, res = self.run_pxw("action-inputs", "stance.png", "out", "--last", "swing.png", "--size", "h3-768")
        self.assertEqual(code, 0, res)
        self.assertFalse(res["loop_closed"])
        (a0, _, a1, ay), (b0, _, b1, by) = res["boxes"]
        self.assertEqual(ay, by)
        self.assertEqual(a0, b0)  # feet at the same x although the sword widens the box
        self.assertGreater(b1, a1)
        f, l = self.load("out/action_first.png"), self.load("out/action_last.png")
        self.assertEqual(f.shape[:2], (768, 1344))
        self.assertFalse((f == l).all())

    def test_key_overlap_gate_and_sizes(self):
        save(draw_fighter(colour=(250, 10, 240)), self.dir / "pink.png")
        code, res = self.run_pxw("action-inputs", "pink.png", "out")
        self.assertEqual(code, 1, res)
        self.assertGreater(res["key_overlap"][0], 0.02)
        code, res = self.run_pxw("action-inputs", "pink.png", "out", "--bg", "00ff00", "--size", "1000x600")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["size"], [992, 576])
        self.assertEqual(res["rounded_from"], [1000, 600])
        code, res = self.run_pxw("action-inputs", "stance.png", "out", "--size", "h3-608-portrait")
        self.assertEqual(res["size"], [608, 1056])
        code, res = self.run_pxw("action-inputs", "stance.png", "out", "--size", "40x32")
        self.assertEqual(code, 1, res)


def keyed_render(key):
    """A 32x32 render on a key colour: a blob (disc plus a block) in brown, slate blue and ink by region, with a
    2 px blended edge (the inner ring 30 % key, the outer ring 70 % key) as a renderer's antialiasing leaves it.
    Returns the render and the source silhouette."""
    yy, xx = np.mgrid[0:32, 0:32]
    m = ((yy - 14) ** 2 + (xx - 13) ** 2 <= 64) | ((yy >= 16) & (yy < 27) & (xx >= 15) & (xx < 25))
    col = np.where((xx < 14)[..., None], np.array(CORK, float), np.array([60, 70, 150], float))
    col[yy > 22] = INK
    k = np.array(key, float)
    grow = np.zeros_like(m)
    shrink = np.ones_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        r = np.roll(np.roll(m, dy, 0), dx, 1)
        grow |= r
        shrink &= r
    inner, outer = m & ~shrink, grow & ~m
    img = np.repeat(k[None, None], 32, 0).repeat(32, 1)
    img[m] = col[m]
    img[inner] = col[inner] * 0.7 + k * 0.3
    img[outer] = col[outer] * 0.3 + k * 0.7
    a = np.dstack([np.round(img), np.full((32, 32), 255.0)]).astype(np.uint8)
    return a, m


def within_one_px(got, m):
    """True when got holds the source silhouette eroded by one pixel and stays inside it grown by one pixel."""
    grow, shrink = m.copy(), m.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        r = np.roll(np.roll(m, dy, 0), dx, 1)
        grow |= r
        shrink &= r
    return bool((got <= grow).all() and (shrink <= got).all())


class TestChromaKey(Base):
    def check(self, b, m, key):
        rgb = b[..., :3].astype(int)
        kept = b[..., 3] > 0
        if key == "green":
            fringe = rgb[..., 1] > np.maximum(rgb[..., 0], rgb[..., 2])
        else:
            fringe = np.minimum(rgb[..., 0], rgb[..., 2]) > rgb[..., 1]
        self.assertEqual(int((fringe & kept).sum()), 0, f"{key} fringe pixels survived")
        self.assertTrue(within_one_px(b[..., 3] >= 128, m), "silhouette moved by more than 1 px")

    def test_green_and_magenta_binary_and_ramp(self):
        for key, rgb in (("green", [0, 255, 0]), ("magenta", [255, 0, 255])):
            a, m = keyed_render(rgb)
            for ramp in (None, (35, 90)):
                b, info = pxw.chroma_key(a, key, ramp)
                self.check(b, m, key)
                self.assertEqual(b[0, 0, 3], 0)
                self.assertGreater(info["despilled"], 0)
                if ramp is None:
                    self.assertEqual(set(np.unique(b[..., 3])) - {0, 255}, set())
                else:
                    self.assertGreater(info["partial"], 0)

    def test_without_the_clamp_the_fringe_would_stay(self):
        a, m = keyed_render([0, 255, 0])
        rgb = a[..., :3].astype(int)
        b, _ = pxw.chroma_key(a, "green")
        green = (rgb[..., 1] > np.maximum(rgb[..., 0], rgb[..., 2])) & (b[..., 3] > 0)
        self.assertGreater(int(green.sum()), 0, "fixture has no green-tinted kept pixels to clamp")

    def test_custom_rgb_key_matches_the_named_one(self):
        a, _ = keyed_render([0, 255, 0])
        self.assertTrue(np.array_equal(pxw.chroma_key(a, "0,255,0")[0], pxw.chroma_key(a, "green")[0]))
        with self.assertRaises(ValueError):
            pxw.chroma_key(a, "128,128,128")

    def test_cli_and_usage_errors(self):
        a, m = keyed_render([255, 0, 255])
        save(a, self.dir / "k.png")
        code, res = self.run_pxw("bg", "k.png", "o.png", "--key", "magenta", "--ramp", "35,90")
        self.assertEqual(code, 0, res)
        self.assertTrue(res["soft"])
        self.check(self.load("o.png"), m, "magenta")
        self.assertEqual(self.run_pxw("bg", "k.png", "o.png", "--ramp", "35,90")[0], 2)
        self.assertEqual(self.run_pxw("bg", "k.png", "o.png", "--key", "green", "--colour", "1,2,3")[0], 2)
        self.assertEqual(self.run_pxw("bg", "k.png", "o.png", "--key", "green", "--ramp", "90,35")[0], 2)

    def test_make_recipe_takes_a_key(self):
        a, m = keyed_render([0, 255, 0])
        save(a, self.dir / "k.png")
        (self.dir / "r.json").write_text(json.dumps(dict(input="k.png", snap=False, background=dict(key="green"),
                                                         palette=False)))
        code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
        self.assertEqual(code, 0, res)
        self.assertGreater(res["steps"]["background"]["despilled"], 0)
        self.check(self.load("out/k.png"), m, "green")


# harvestwright: sg-chroma-alpha https://github.com/aldegad/sprite-gen/blob/main/docs/chroma-alpha.md tier - 2026-12-03 (bg --key measured|auto tests)
# harvestwright: sg-pixel-unfake https://github.com/aldegad/sprite-gen/blob/main/docs/pixel-unfake.md tier - 2026-12-03 (snap runlen fallback tests)
def key_disk(subj, bg, shade=None, n=120, r=30, ss=4):
    """An antialiased disk of one colour on a key background (shade: the background darkens to this share at the
    bottom), with its true coverage."""
    yy, xx = np.mgrid[:n * ss, :n * ss] / ss
    cov = (np.hypot(yy - n / 2, xx - n / 2) < r).reshape(n, ss, n, ss).mean((1, 3))
    B = np.array(bg, float)[None, None] * np.ones((n, n, 1))
    if shade:
        B = B * np.linspace(1.0, shade, n)[:, None, None]
    img = cov[..., None] * np.array(subj, float) + (1 - cov[..., None]) * B
    return np.dstack([np.round(img), np.full((n, n), 255)]).astype(np.uint8), cov


class TestMeasuredKey(Base):
    def score(self, o, cov, subj):
        al = o[..., 3] / 255.0
        e = (cov > 0.02) & (cov < 0.98) & (al > 0)
        return (int(((cov >= 0.999) & (al < 0.5)).sum()), int(((cov <= 0.001) & (al >= 0.5)).sum()),
                float(np.linalg.norm(o[..., :3][e] - np.array(subj), axis=1).mean()) if e.any() else 0.0)

    def test_pink_on_magenta_keeps_the_subject(self):
        img, cov = key_disk((255, 105, 180), (255, 0, 255))
        lost, _, _ = self.score(pxw.chroma_key(img, "magenta")[0], cov, (255, 105, 180))
        self.assertGreater(lost, 1000)  # the fixed key erases the subject
        lost, left, _ = self.score(pxw.measured_key(img)[0], cov, (255, 105, 180))
        self.assertEqual((lost, left), (0, 0))

    def test_shaded_background_and_clean_edge(self):
        img, cov = key_disk((220, 30, 40), (10, 70, 15), shade=0.6)
        self.assertGreater(self.score(pxw.chroma_key(img, "green")[0], cov, (220, 30, 40))[1], 1000)
        o, info = pxw.measured_key(img)
        self.assertEqual(self.score(o, cov, (220, 30, 40))[:2], (0, 0))
        img, cov = key_disk((220, 30, 40), (0, 255, 0))
        lost, left, err = self.score(pxw.measured_key(img)[0], cov, (220, 30, 40))
        self.assertEqual((lost, left), (0, 0))
        self.assertLess(err, 10)
        self.assertGreater(self.score(pxw.chroma_key(img, "green")[0], cov, (220, 30, 40))[2], 30)

    def test_cli_measured_and_auto_refusal(self):
        img, _ = key_disk((220, 30, 40), (0, 255, 0))
        save(img, self.dir / "ok.png")
        code, res = self.run_pxw("bg", "ok.png", "o.png", "--key", "auto")
        self.assertEqual((code, res["background"], res["check"]["best_key"]), (0, [0, 255, 0], "green"))
        img, _ = key_disk((20, 230, 30), (0, 255, 0))
        save(img, self.dir / "close.png")
        code, res = self.run_pxw("bg", "close.png", "o2.png", "--key", "auto")
        self.assertEqual(code, 1)
        self.assertIn("re-render on magenta", res["error"])
        blank = np.zeros((30, 30, 4), np.uint8); blank[...] = (255, 0, 255, 255)
        save(blank, self.dir / "blank.png")
        code, res = self.run_pxw("bg", "blank.png", "o4.png", "--key", "auto")
        self.assertEqual(code, 1)
        self.assertIn("no subject", res["error"])
        code, res = self.run_pxw("bg", "close.png", "o3.png", "--key", "measured", "--ramp", "1,2")
        self.assertEqual(code, 2)


def jittered_upscale(n=40, seed=3):
    """Fake pixel art whose cells are 5 to 9 px wide at random (mostly 7): the edge coherence finds no grid."""
    rng = np.random.default_rng(seed)
    g = rng.integers(0, 256, (6, 3))[rng.integers(0, 6, (n, n))]
    cut = lambda s: np.repeat(np.arange(n), np.random.default_rng(s).choice([5, 6, 7, 7, 7, 8, 9], n))
    img = g[cut(1)][:, cut(2)].astype(np.uint8)
    return np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])


def drawn_scene(w, h, seed=1):
    """Native pixel art of about 12 colours: outlined, shaded ellipses and boxes on a flat ground."""
    rng = np.random.default_rng(seed)
    im = Image.new("RGB", (w, h), (92, 148, 196))
    d = ImageDraw.Draw(im)
    pal = [(196, 64, 56), (236, 168, 60), (72, 148, 76), (120, 76, 160), (208, 196, 172)]
    for _ in range(w * h // 180):
        x, y, a, b = int(rng.integers(w)), int(rng.integers(h)), int(rng.integers(3, 12)), int(rng.integers(3, 12))
        c = pal[int(rng.integers(len(pal)))]
        shape = d.ellipse if rng.random() < 0.6 else d.rectangle
        shape([x, y, x + a, y + b], fill=c, outline=(28, 20, 36))
        d.line([x + 2, y + 2, x + a // 2, y + 2], fill=tuple(min(255, v + 44) for v in c))
    return np.array(im.convert("RGBA"))


class TestRefit(Base):
    """A smooth enlargement loses nothing when it is taken down to its true size and enlarged again."""

    def lantern(self):
        """Six plain shapes on 40 x 44: their spacing is far stronger than the pixels."""
        im = Image.new("RGB", (40, 44), (58, 72, 104))
        d = ImageDraw.Draw(im)
        d.ellipse([13, 4, 26, 13], outline=(210, 214, 222))
        d.rectangle([10, 11, 29, 15], fill=(150, 88, 46))
        d.rectangle([12, 16, 27, 33], fill=(250, 206, 92))
        d.ellipse([16, 20, 23, 30], fill=(238, 118, 48))
        d.rectangle([9, 34, 30, 38], fill=(150, 88, 46))
        return im

    def test_plain_drawing_after_a_smooth_enlargement(self):
        im = self.lantern()
        for s, how, q in ((3.7, "BILINEAR", 0), (4.4, "BILINEAR", 70), (6.4, "BICUBIC", 0), (6.4, "BICUBIC", 60),
                          (7.3, "LANCZOS", 0), (9.3, "BILINEAR", 70), (12, "BILINEAR", 0)):
            big = im.resize((round(40 * s), round(44 * s)), getattr(Image, how))
            if q:
                buf = io.BytesIO()
                big.save(buf, "JPEG", quality=q)
                big = Image.open(buf)
            o, info = pxw.snap_auto(np.array(big.convert("RGBA")))
            self.assertEqual((info["native"], info["pitch_source"]), ([40, 44], "refit"), (s, how, q))
            off = np.abs(o[..., :3].astype(int) - np.array(im)).max(-1)
            self.assertGreater((off < 40).mean(), 0.95, (s, how, q))

    def test_no_size_where_nothing_was_enlarged_smoothly(self):
        yy, xx = np.mgrid[0:240, 0:320]
        soft = np.dstack([128 + 90 * np.sin(xx / 23 + yy / 41), 128 + 90 * np.cos(yy / 17), 90 + xx / 3,
                          np.full(xx.shape, 255.0)]).astype(np.uint8)
        noise = np.random.default_rng(2).integers(0, 256, (120, 160, 4)).astype(np.uint8)
        scene = drawn_scene(48, 40, 2)
        for name, a in (("scene", drawn_scene(96, 96)), ("soft", soft), ("noise", noise), ("flat", soft * 0 + 90),
                        ("hard cells", np.repeat(np.repeat(scene, 5, 0), 5, 1)), ("tiny", scene[:20, :20]),
                        ("photo-like", np.array(Image.fromarray(noise[:9, :12]).resize((320, 240), Image.BICUBIC)))):
            self.assertIsNone(pxw.refit_size(a), name)


def bent_upscale(a, scale=5.0, wave=0.0, drift=0.0, blur=0.0, seed=0):
    """a enlarged along lines that are not straight. wave: rows and columns slide by up to that many px on a slow sine;
    drift: cells are up to that share wider or narrower."""
    r = np.random.default_rng(seed)
    h, w = a.shape[:2]

    def line(n):
        size = 1 + drift * np.sin(2 * np.pi * 1.2 * np.arange(n) / n + r.uniform(0, 6))
        return np.concatenate([[0], np.cumsum(size)]) * n * scale / size.sum()
    y, x = np.mgrid[0:round(h * scale), 0:round(w * scale)] + 0.5
    lx, ly = line(w), line(h)
    u = x + wave * np.sin(2 * np.pi * 2.2 * y / y.max() + 1)
    v = y + wave * np.sin(2 * np.pi * 1.7 * x / x.max() + 2)
    cell = lambda t, edge, n: np.clip(np.searchsorted(edge, t, "right") - 1, 0, n - 1)
    im = Image.fromarray(a[cell(v, ly, h), cell(u, lx, w)])
    return np.array(im.filter(ImageFilter.GaussianBlur(blur)) if blur else im)


class TestBent(Base):
    """Grids whose lines bend or drift."""

    def test_bent_enlargements_come_back_at_their_size(self):
        for name, opts, share in (("wave", dict(wave=2.5), 0.9), ("wave, blurred", dict(wave=2.5, blur=0.9), 0.85),
                                  ("drift", dict(drift=0.12), 0.95),
                                  ("wave and drift", dict(wave=2, drift=0.05), 0.85)):
            for w, h, seed in ((64, 48, 3), (56, 72, 8)):
                a = drawn_scene(w, h, seed)
                big = bent_upscale(a, 5.3, seed=seed, **opts)
                o, info = pxw.snap_auto(big)
                self.assertEqual((info["native"], info["pitch_source"]), ([w, h], "bent"), (name, w))
                off = np.abs(o[..., :3].astype(int) - a[..., :3]).max(-1)
                self.assertGreater((off < 48).mean(), share, (name, w))
                self.assertNotEqual(pxw.snap_even(big)[1]["native"], [w, h], (name, w))  # the fault this guards against

    def test_transparency_survives(self):
        a = drawn_scene(64, 48, 3)
        a[(a[..., :3] == (92, 148, 196)).all(-1)] = 0
        o, info = pxw.snap_auto(bent_upscale(a, 5.3, wave=2.5))
        self.assertEqual((info["native"], info["grid"]), ([64, 48], "bent"))
        self.assertGreater(((o[..., 3] > 0) == (a[..., 3] > 0)).mean(), 0.95)

    def test_straight_grids_and_pictures_without_one_are_left_alone(self):
        yy, xx = np.mgrid[0:240, 0:320]
        soft = np.dstack([128 + 90 * np.sin(xx / 23 + yy / 41), 128 + 90 * np.cos(yy / 17), 90 + xx / 3,
                          np.full(xx.shape, 255.0)]).astype(np.uint8)
        noise = np.random.default_rng(2).integers(0, 256, (120, 160, 4)).astype(np.uint8)
        blobs = np.array(Image.fromarray(noise[:9, :12]).resize((320, 240), Image.BICUBIC))
        scene = drawn_scene(48, 40, 2)
        straight = bent_upscale(scene, 5.0)
        for name, a in (("native", drawn_scene(96, 96)), ("soft", soft), ("noise", noise), ("flat", soft * 0 + 90),
                        ("tiny", scene[:20, :20]), ("blobs", blobs), ("straight", straight)):
            o, info = pxw.snap_auto(a)
            even, was = pxw.snap_even(a)
            self.assertEqual(info, was, name)
            self.assertTrue(np.array_equal(o, even), name)

    def test_a_sheet_of_native_sprites_is_no_bent_grid(self):
        """The layout and the shared outlines have a rhythm, and lines that may bend fit it; the detail inside the
        cells gives it away."""
        for cell, w, h, cols, rows in ((24, 16, 19, 6, 4), (32, 22, 25, 6, 4), (48, 33, 38, 6, 4), (64, 44, 51, 8, 2)):
            for kinds in (3, 99):
                a = np.zeros((cell * rows, cell * cols, 4), np.uint8)
                for k in range(rows * cols):
                    y, x = k // cols * cell + 1, k % cols * cell + 1
                    a[y:y + h, x:x + w] = drawn_scene(w, h, 20 + k % kinds)
                o, info = pxw.snap_auto(a)
                self.assertNotEqual(info["pitch_source"], "bent", (cell, kinds))
                self.assertTrue(np.array_equal(o, a), (cell, kinds))

    def test_the_caller_can_keep_an_even_grid(self):
        big = bent_upscale(drawn_scene(64, 48, 3), 5.3, wave=2.5)
        for opts in (dict(elastic=False), dict(elastic=True), dict(detector="coherence"), dict(scale=5.3)):
            self.assertNotEqual(pxw.snap_auto(big, **opts)[1].get("grid"), "bent", opts)


class TestPitchSpectrum(Base):
    """pitch_grid, for what refit_size leaves: it is switched off where both would find the size."""

    def test_wide_clean_upscales_keep_every_pixel(self):
        """A 1% scale step misses the pitch of a wide image: 1.45 read a clean 4x of this sheet as 2x."""
        a = drawn_scene(192, 128)
        for s in (4, 6):
            big = np.repeat(np.repeat(a, s, 0), s, 1)
            o, info = pxw.snap_auto(big)
            self.assertEqual(info["native"], [192, 128], s)
            self.assertTrue(np.array_equal(o, a), s)
            self.assertEqual(info["coherence_scale"], [2.0, 2.0])  # the fault this guards against

    @mock.patch.object(pxw, "refit_size", lambda a: None)
    def test_blurred_and_compressed_upscales(self):
        for w, h, s, q in ((64, 64, 6.4, 60), (96, 72, 5.0, 75), (48, 56, 9.3, 50)):
            a = drawn_scene(w, h, 4)
            buf = io.BytesIO()
            Image.fromarray(a).convert("RGB").resize((round(w * s), round(h * s)), Image.BILINEAR).save(
                buf, "JPEG", quality=q)
            big = np.array(Image.open(buf).convert("RGBA"))
            self.assertNotEqual(pxw.snap_auto(big, detector="coherence")[1]["native"], [w, h])
            o, info = pxw.snap_auto(big)
            self.assertEqual((info["native"], info["pitch_source"]), ([w, h], "spectrum"))
            off = np.abs(o[..., :3].astype(int) - a[..., :3]).max(-1)
            self.assertGreater((off < 40).mean(), 0.8)

    def test_smooth_upscale_takes_the_middle_of_a_cell(self):
        """Colours blend across a smooth enlargement; the commonest colour of the inner 60% is often such a blend."""
        a = drawn_scene(96, 64, 5)
        a[:20, :30, 3] = 0
        a[a[..., 3] == 0] = 0
        big = np.array(Image.fromarray(a).resize((96 * 6, 64 * 6), Image.BICUBIC))
        o, info = pxw.snap_auto(big)
        self.assertEqual((info["native"], info["pitch_source"]), ([96, 64], "refit"))
        was = pxw.snap_grid(big, tuple(info["scale"]), tuple(info["offset"]))[0]
        wrong = [(np.abs(p.astype(int) - a).max(-1) > 24).mean() for p in (o, was)]
        self.assertLess(wrong[0], 0.6 * wrong[1])
        self.assertTrue(np.array_equal(o[..., 3] >= 128, a[..., 3] >= 128))

    def test_art_without_a_grid_is_left_alone(self):
        sheet = np.zeros((192, 288, 4), np.uint8)  # native sprites on a 48 px lattice: a real period, no pixel grid
        for k in range(24):
            y, x = k // 6 * 48, k % 6 * 48
            sheet[y + 6:y + 44, x + 8:x + 40] = drawn_scene(32, 38, 10 + k % 3)
        yy, xx = np.mgrid[0:240, 0:320]
        soft = np.dstack([128 + 90 * np.sin(xx / 23 + yy / 41), 128 + 90 * np.cos(yy / 17), 90 + xx / 3,
                          np.full(xx.shape, 255.0)]).astype(np.uint8)
        noise = np.random.default_rng(2).integers(0, 256, (120, 160, 4)).astype(np.uint8)
        noise[..., 3] = 255
        for name, a in (("scene", drawn_scene(96, 96)), ("small", drawn_scene(24, 24)), ("sheet", sheet),
                        ("soft", soft), ("noise", noise)):
            o, info = pxw.snap_auto(a)
            self.assertNotEqual(info.get("pitch_source"), "spectrum", name)
            was = pxw.snap_with_fallback(a) if name == "noise" else (a,)  # noise has no marks to go by
            self.assertTrue(np.array_equal(o, was[0]), name)

    @mock.patch.object(pxw, "refit_size", lambda a: None)
    def test_a_few_big_shapes_do_not_hide_the_grid(self):
        """The spacing of the shapes is stronger than the cells themselves; 1.48.0 stopped there and returned the
        first detector's 6 to 9 cells."""
        im = Image.new("RGB", (48, 48), (92, 148, 196))
        d = ImageDraw.Draw(im)
        d.ellipse([5, 6, 42, 32], fill=(198, 52, 62), outline=(34, 24, 44))
        d.rectangle([4, 24, 43, 33], fill=(92, 148, 196))
        d.rectangle([5, 21, 42, 24], fill=(150, 34, 66))
        d.line([5, 25, 42, 25], fill=(34, 24, 44))
        d.line([5, 19, 5, 25], fill=(34, 24, 44))
        d.line([42, 19, 42, 25], fill=(34, 24, 44))
        d.arc([8, 8, 34, 26], 190, 280, fill=(242, 112, 98))
        for x, y, r in ((14, 14, 3), (26, 11, 4), (35, 18, 2)):
            d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 238, 214))
        d.rectangle([15, 26, 32, 42], fill=(236, 210, 172), outline=(34, 24, 44))
        d.rectangle([28, 26, 31, 41], fill=(196, 158, 128))
        d.rectangle([19, 31, 20, 34], fill=(34, 24, 44))
        d.rectangle([25, 31, 26, 34], fill=(34, 24, 44))
        d.line([21, 38, 24, 38], fill=(160, 70, 84))
        for n in (307, 350, 400):
            big = np.array(im.resize((n, n), Image.BILINEAR).convert("RGBA"))
            g = pxw.pitch_grid(big)
            self.assertLess(n / g["scale"][0], 12, n)  # the trap is really there
            o, info = pxw.snap_auto(big)
            self.assertEqual((info["native"], info.get("pitch_source")), ([48, 48], "spectrum"), n)
            off = np.abs(o[..., :3].astype(int) - np.array(im)).max(-1)
            self.assertGreater((off < 40).mean(), 0.9, n)

    def test_agreement_keeps_the_first_result(self):
        big = upscale(self.sprite, 5, offset=3, bg=SKY, pad=2)
        o, info = pxw.snap_auto(big)
        was = pxw.snap_with_fallback(big)
        self.assertTrue(np.array_equal(o, was[0]))
        self.assertEqual(info, was[1])

    def test_large_cells_are_not_halved(self):
        a = drawn_scene(20, 20, 3)
        big = np.repeat(np.repeat(a, 29, 0), 29, 1)
        g = pxw.pitch_grid(big)
        self.assertAlmostEqual(g["scale"][0], 29, delta=0.2)
        self.assertAlmostEqual(g["scale"][1], 29, delta=0.2)

    def test_recipe_and_command_reach_it(self):
        a = drawn_scene(192, 128)
        save(np.repeat(np.repeat(a, 4, 0), 4, 1), self.dir / "wide.png")
        code, res = self.run_pxw("snap", "wide.png", "s.png")
        self.assertEqual((code, res["native"]), (0, [192, 128]))
        for det, native in (("auto", [192, 128]), ("coherence", [384, 256])):
            (self.dir / "r.json").write_text(json.dumps({"id": "w", "input": "wide.png",
                                                         "snap": {"detector": det}, "budget": 64}))
            code, res = self.run_pxw("make", "r.json", "out", "--no-aw")
            self.assertEqual(res["steps"]["snap"]["native"], native)


class TestRunLength(Base):
    def test_fallback_finds_the_pitch(self):
        a = jittered_upscale()
        self.assertEqual(pxw.snap_grid(a)[1]["scale"], [1, 1])
        o, info = pxw.snap_with_fallback(a)
        self.assertEqual((info["pitch_source"], info["runlen"]), ("runlen", [7, 7]))
        self.assertLessEqual(abs(info["native"][0] - 40), 2)
        save(a, self.dir / "j.png")
        code, res = self.run_pxw("snap", "j.png", "s.png", "--detector", "coherence", "--pitch-fallback", "off")
        self.assertEqual(res["native"], [a.shape[1], a.shape[0]])
        code, res = self.run_pxw("snap", "j.png", "s.png", "--detector", "coherence")
        self.assertEqual((code, res["pitch_source"]), (0, "runlen"))

    def test_detected_grid_is_kept(self):
        g = np.random.default_rng(5).integers(0, 256, (6, 3))[np.random.default_rng(6).integers(0, 6, (30, 30))]
        a = np.dstack([np.repeat(np.repeat(g, 6, 0), 6, 1).astype(np.uint8), np.full((180, 180), 255, np.uint8)])
        o0, i0 = pxw.snap_grid(a)
        o1, i1 = pxw.snap_with_fallback(a)
        self.assertTrue(np.array_equal(o0, o1))
        self.assertEqual((i1["pitch_source"], i1["scale"]), ("coherence", [6.0, 6.0]))


class TestWrongColours(Base):
    """A file or an option that is no colour ends in the command's JSON error, never in a traceback."""

    def palette(self, data):
        (self.dir / "p.txt").write_bytes(data if isinstance(data, bytes) else data.encode())
        return self.run_pxw("palette", "a.png", "o.png", "--palette", "p.txt")

    def setUp(self):
        super().setUp()
        save(np.full((4, 4, 4), 255, np.uint8), self.dir / "a.png")

    def test_a_wrong_line_is_named(self):
        for text, line in (("112233\norange\n", 2), ("abcdefgh\n", 1), ("1 2 3\n300 20 20\n", 2), ("shadow 112233\n", 1),
                           ("JASC-PAL\n0100\n2\n1 2 3\n4 5 999\n", 5)):
            code, res = self.palette(text)
            self.assertEqual((code, res["ok"]), (1, False), text)
            self.assertIn(f"line {line} of p.txt", res["error"])
        for text in ('{"accent": "#ff0000"}', "", "#fff\n"):
            code, res = self.palette(text)
            self.assertEqual((code, res["ok"]), (1, False), text)
            self.assertIn("RRGGBB", res["error"])

    def test_a_byte_order_mark_costs_no_colour(self):
        code, res = self.palette("\ufeff112233\nff0000\n")
        self.assertEqual(code, 0)
        self.assertEqual(len(pxw.load_palette("p.txt", str(self.dir))), 2)
        (self.dir / "j.pal").write_bytes("\ufeffJASC-PAL\r\n0100\r\n2\r\n1 2 3\r\n4 5 6\r\n".encode())
        self.assertEqual(pxw.load_palette("j.pal", str(self.dir)).tolist(), [[1, 2, 3], [4, 5, 6]])

    def test_a_wrong_option(self):
        for args, want in ((("ramp", "--base", "orange"), 1), (("bg", "a.png", "o.png", "--key", "orange"), 2)):
            code, res = self.run_pxw(*args)
            self.assertEqual((code, res["ok"]), (want, False), args)
            self.assertIn("'orange'", res["error"])
        for good, want in (("#ff8000", [255, 128, 0]), ("1,2,3", [1, 2, 3]), ("ff8000", [255, 128, 0])):
            self.assertEqual(pxw.parse_rgb(good), want)
        for bad in ("fff", "1,2", "1,2,300", "gg0000", "", None):
            self.assertRaises(ValueError, pxw.parse_rgb, bad)


class TestRepeatedParts(Base):
    """The rhythm of a sheet is no pixel grid: the layout alone puts every edge on fractions of its spacing."""

    def boulder(self, n, seed):
        """Flat facets, no outline, nothing one pixel wide but the steps of its slopes."""
        r, im = np.random.default_rng(seed), Image.new("RGBA", (n, n))
        d, c = ImageDraw.Draw(im), r.integers(60, 150, 3)
        tone = lambda k: tuple(int(v) for v in np.clip(c + k, 0, 255)) + (255,)
        d.polygon([(1, n * 2 // 3), (n // 4, 2), (n * 2 // 3, 1), (n - 3, n // 2), (n - 5, n - 3), (3, n - 3)], fill=tone(0))
        d.polygon([(n // 4, 2), (n * 2 // 3, 1), (n // 2, n // 2), (3, n * 2 // 3)], fill=tone(int(r.integers(35, 70))))
        d.polygon([(n // 2, n // 2), (n - 3, n // 2), (n - 5, n - 3), (n // 3, n - 3)], fill=tone(-int(r.integers(35, 55))))
        x, y = (int(v) for v in r.integers(n // 4, n // 2, 2))
        d.rectangle([x, y, x + 2, y + 2], fill=tone(100))
        return np.array(im)

    def sheet(self, part, cell, cols, rows, bob=False):
        out = np.zeros((cell * rows, cell * cols, 4), np.uint8)
        for k in range(cols * rows):
            c, (y, x) = part.copy(), (k // cols * cell + 1, k % cols * cell + 1)
            if bob and k % 2:  # the upper half of every other frame moves down a pixel
                c[1:len(c) // 2] = part[:len(c) // 2 - 1]
            out[y:y + len(c), x:x + len(c)] = c
        return out

    def crate(self, n, seed):
        """Boards on a 4 px raster with a few nails off it."""
        r, im = np.random.default_rng(seed), Image.new("RGBA", (n, n))
        d, c = ImageDraw.Draw(im), r.integers(70, 160, 3)
        tone = lambda k: tuple(int(v) for v in np.clip(c + k, 0, 255)) + (255,)
        for y in range(0, n, 4):
            for x in range(0, n, 8):
                d.rectangle([x, y, x + 7, y + 3], fill=tone(int(r.integers(-45, 60))))
        for _ in range(3):
            x, y = (int(v) for v in r.integers(1, n - 3, 2))
            d.rectangle([x, y, x + 1, y + 1], fill=tone(-70))
        return np.array(im)

    def test_a_sheet_of_one_part_keeps_its_size(self):
        looked = 0
        for n, cell, seed, cols, rows in ((14, 16, 1, 6, 4), (21, 24, 3, 3, 3), (28, 32, 0, 6, 4), (28, 32, 6, 3, 3),
                                          (43, 48, 1, 3, 3), (43, 48, 0, 3, 3)):
            for bob in (False, True):
                a = self.sheet(self.boulder(n, seed), cell, cols, rows, bob)
                o, info = pxw.snap_auto(a)
                self.assertTrue(np.array_equal(o, a), (n, seed, bob, info))
                looked += "one_copy" in info
        self.assertGreater(looked, 6)  # the older detectors wanted to shrink them

    def test_the_same_sheets_enlarged_are_still_found(self):
        for n, cell, seed in ((14, 16, 1), (28, 32, 0)):
            a = self.sheet(self.boulder(n, seed), cell, 4, 3)
            for s, q in ((3, 0), (4, 75)):
                big = Image.fromarray(np.repeat(np.repeat(a, s, 0), s, 1))
                if q:
                    ground = Image.new("RGBA", big.size, (92, 148, 196, 255))
                    buf = io.BytesIO()
                    Image.alpha_composite(ground, big).convert("RGB").save(buf, "JPEG", quality=q)
                    big = Image.open(buf)
                self.assertEqual(pxw.snap_auto(np.array(big.convert("RGBA")))[1]["native"], [cell * 4, cell * 3], (n, s, q))

    def test_a_waving_flag_is_no_bent_grid(self):
        a = np.zeros((48, 288, 4), np.uint8)
        for k in range(6):
            a[3:45, 48 * k + 6:48 * k + 9] = (122, 88, 62, 255)
            for x in range(30):  # the cloth moves up and down by at most 2 px, a pixel at a time
                y = 6 + round(2 * math.sin((x + 8 * k) * math.pi / 24))
                a[y:y + 19, 48 * k + 9 + x] = (66, 98, 178, 255) if x < 15 else (52, 78, 150, 255)
        o, info = pxw.snap_auto(a)
        self.assertTrue(np.array_equal(o, a), info)
        self.assertEqual(info["one_copy"], [48, 48])

    def test_the_cells_of_one_copy_beat_the_rhythm_of_the_layout(self):
        for seed in (0, 2):
            a = np.tile(self.crate(32, seed), (3, 3, 1))
            o, info = pxw.snap_auto(np.repeat(np.repeat(a, 3, 0), 3, 1))
            self.assertEqual((info["native"], info["pitch_source"], info["sheet_scale"]), ([96, 96], "one copy", [12.0, 12.0]))
            self.assertTrue(np.array_equal(o, a))

    def test_one_copy(self):
        part = self.boulder(21, 3)
        self.assertEqual(pxw.one_copy(self.sheet(part, 24, 5, 2)).shape, (24, 24, 4))
        self.assertIsNone(pxw.one_copy(drawn_scene(96, 96, 4)))
        self.assertIsNone(pxw.one_copy(np.zeros((32, 32, 4), np.uint8)))
        for seed in range(6):  # a big flat shape falls on itself when it moves a little, but it is no repeat
            self.assertIsNone(pxw.one_copy(np.repeat(np.repeat(self.boulder(43, seed), 6, 0), 6, 1)), seed)

    def test_a_cell_at_the_very_edge_has_a_colour(self):
        a = np.zeros((20, 20, 4), np.uint8)
        a[..., 3], a[..., 0] = 255, np.arange(20) * 12
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            o, _ = pxw.snap_grid(a, (2.2, 2.2), (1.25, 1.25), centre=True)
        self.assertEqual(o[0, -1].tolist(), [228, 0, 0, 255])


class TestPlainSprites(Base):
    """A cut-out sprite in few colours without an outline: its slopes are steps of a pixel, and a few of them fit some grid."""

    def pennant(self, n, seed):
        a = np.zeros((n * 3 // 4, n, 4), np.uint8)
        for x in range(n):
            y, light = round(n / 12 * (1 + math.sin(seed + 7 * x / n))), 20 * round(math.cos(seed + 7 * x / n))
            for k, c in enumerate(((180, 60, 50), (210, 180, 90))):
                a[y + k * n // 4:y + (k + 1) * n // 4, x] = [c[0] + light, c[1] + light, c[2] + light, 255]
        return a

    def test_one_flag_keeps_its_size(self):
        for n, seed in ((56, 5), (64, 7), (72, 6), (80, 2), (96, 3)):
            a = self.pennant(n, seed)
            o, info = pxw.snap_auto(a)
            self.assertTrue(np.array_equal(o, a), (n, seed, info))
            self.assertIn("seen_scale", info)  # the older detectors wanted to shrink it
            self.assertGreater(info["fine_steps"][0], 0.43)

    def test_a_flag_that_hardly_waves(self):
        """Its steps all go one way and the long runs between them hide them in the average."""
        for amp in (2, 3):
            a = np.zeros((48, 48, 4), np.uint8)
            a[3:45, 6:9] = (122, 88, 62, 255)
            for x in range(33):
                y = 8 + round(amp * math.sin(x * math.pi / 20))
                a[y:y + 19, 9 + x] = (66, 98, 178, 255) if x < 17 else (52, 78, 150, 255)
            o, info = pxw.snap_auto(a)
            self.assertTrue(np.array_equal(o, a), (amp, info))
            self.assertGreater(info["fine_steps"][1], 0.95)
            big = np.repeat(np.repeat(a, 4, 0), 4, 1)
            self.assertEqual(pxw.snap_auto(big)[1]["native"], [48, 48])

    def test_the_same_flag_enlarged_is_still_found(self):
        for n, seed in ((56, 5), (64, 7)):
            a = self.pennant(n, seed)
            for s in (2, 3, 5.5):
                big = Image.fromarray(a).resize((round(n * s), round(len(a) * s)), Image.NEAREST)
                self.assertEqual(pxw.snap_auto(np.array(big))[1]["native"], [n, len(a)], (n, seed, s))

    def test_fine_steps(self):
        a = self.pennant(56, 5)
        self.assertGreater(pxw.fine_steps(a, (3, 3))[0], 0.5)
        self.assertEqual(pxw.fine_steps(np.repeat(np.repeat(a, 4, 0), 4, 1), (4, 4)), (0, 0))
        soft, solid = a.copy(), a.copy()
        soft[20, 20, 3], solid[..., 3] = 200, 255
        many = a.copy()
        many[..., 2] = np.arange(many[..., 2].size).reshape(many.shape[:2]) % 251
        for other in (soft, solid, many):  # soft edges, no ground or many colours: not clean, no verdict
            self.assertEqual(pxw.fine_steps(other, (3, 3)), (0, 0))


class TestFinishedSprites(Base):
    """Art at its own size comes back as it is; up to 1.48.1 the commonest run of one colour, 2 px, halved it."""

    def creature(self, n=48, seed=0):
        """Outlined blob with 2 px shading bands, eyes and legs, on transparency."""
        r = np.random.default_rng(seed)
        im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        ink, body, dark, lit = (30, 22, 40, 255), (92, 150, 70, 255), (52, 98, 60, 255), (176, 210, 96, 255)
        d.ellipse([4, 8, n - 6, n - 12], fill=body, outline=ink)
        for k in range(10, n - 14, 4):
            x = int(r.integers(8, n // 2))
            d.rectangle([x, k, x + int(r.integers(4, n // 3)), k + 1], fill=(dark, lit)[k // 4 % 2])
        for x in (n // 3, n // 2 + 2):
            d.rectangle([x, 14, x + 3, 17], fill=(240, 236, 220, 255), outline=ink)
            d.line([x, n - 14, x - 2, n - 3], fill=ink)
            d.line([x + 2, n - 14, x + 1, n - 3], fill=dark)
        return np.array(im)

    def test_native_sprites_come_back_unchanged(self):
        traps = 0
        for k in range(6):
            for name, a in (("creature", self.creature(40 + 3 * k, k)), ("scene", drawn_scene(48, 48, k))):
                traps += bool(pxw.runlen_pitch(a)[0])
                o, info = pxw.snap_auto(a)
                self.assertTrue(np.array_equal(o, a), (name, k, info))
                self.assertEqual((info["scale"], info["pitch_source"]), ([1, 1], "none"))
                self.assertGreater(min(info["one_px"]), 0.1)
        self.assertGreater(traps, 5)  # there was a run length to snap to
        save(self.creature(), self.dir / "c.png")
        code, res = self.run_pxw("snap", "c.png", "s.png")
        self.assertEqual((code, res["native"]), (0, [48, 48]))
        self.assertTrue(np.array_equal(self.load("s.png"), self.creature()))
        code, res = self.run_pxw("snap", "c.png", "s2.png", "--detector", "coherence")
        self.assertEqual((code, res["native"]), (0, [48, 48]))

    def test_an_enlargement_has_no_detail_one_pixel_wide(self):
        for k in range(4):
            a = self.creature(48, k)
            self.assertGreater(min(pxw.one_px_detail(a)), 0.1)
            for s in (2, 3, 5):
                self.assertEqual(pxw.one_px_detail(np.repeat(np.repeat(a, s, 0), s, 1)), (0.0, 0.0))
        self.assertEqual(pxw.one_px_detail(jittered_upscale()), (0.0, 0.0))
        self.assertEqual(pxw.one_px_detail(np.zeros((2, 9, 4), np.uint8)), (0.0, 0.0))

    def test_the_ringing_of_a_jpeg_does_not_pass_for_detail(self):
        """A clean grid that explains the whole picture wins over marks one pixel wide."""
        hits = 0
        for k in range(8):
            a = drawn_scene(48, 48, k)
            big = Image.fromarray(np.repeat(np.repeat(a, 5, 0), 5, 1)).convert("RGB")
            for q in (30, 40, 50):
                buf = io.BytesIO()
                big.save(buf, "JPEG", quality=q)
                j = np.array(Image.open(buf).convert("RGBA"))
                hits += min(pxw.one_px_detail(j)) > 0.1
                self.assertEqual(pxw.snap_auto(j)[1]["native"], [48, 48], (k, q))
        self.assertGreater(hits, 0)  # some of these do carry such marks


# method: SLYNYRD Pixelblog (slynyrd.com), harvested 2026-12-05, written fresh from the harvest notes
class TestSlynyrdMake(Base):
    """ramp --check shape flags and --wheel, isolines, isocircle, fit --target nes --sprite/--scene, screen."""

    def test_ramp_check_burn_fails(self):
        (self.dir / "burn.hex").write_text("400000\nff0000\nff8080\nffe0e0\n", encoding="utf-8")
        code, res = self.run_pxw("ramp", "--check", "burn.hex")
        self.assertEqual(code, 1, res)
        self.assertTrue(res["ramp_burn"])
        self.assertEqual(res["burn_steps"], [1])

    def test_ramp_check_built_ramp_passes_and_reversed_fails(self):
        self.run_pxw("ramp", "--base", "2a9d8f", "--steps", 9, "--shift", 20, "--gpl", "r.gpl")
        code, res = self.run_pxw("ramp", "--check", "r.gpl")
        self.assertEqual(code, 0, res)
        self.assertTrue(res["lightness_monotonic"])
        self.assertGreaterEqual(abs(res["hue_shift_deg"]), 8)
        rev = list(reversed(res["steps"]))
        (self.dir / "rev.hex").write_text("\n".join(rev) + "\n", encoding="utf-8")
        code, res = self.run_pxw("ramp", "--check", "rev.hex")
        self.assertEqual(code, 1)
        self.assertFalse(res["lightness_monotonic"])

    def test_ramp_wheel_desat_grid(self):
        code, res = self.run_pxw("ramp", "--base", "2a9d8f", "--steps", 9, "--shift", 20, "--wheel", 8,
                                 "--desat", 0.25, "--gpl", "w.gpl", "--png", "w.png")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["colours"], 128)
        self.assertTrue((self.dir / "w.png").exists())
        rows = np.array([[pxw.parse_rgb(h) for h in r] for r in res["rows"]], np.float64)
        lab = pxw.oklab(rows)
        hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
        d = (hue[1, 4] - hue[0, 4]) % 360
        self.assertLess(abs(d - 45), 2)
        self.assertLess(float(np.ptp(lab[..., 0], axis=0).max()), 0.01)

    def diamond(self, perturb=False):
        pts = set()
        for y in range(8):
            for x in (16 + 2 * y, 17 + 2 * y, 15 - 2 * y, 14 - 2 * y):
                pts.add((x, y))
                pts.add((x, 15 - y))
        if perturb:  # top-right edge: row 3 gets a run of 3, row 4 a run of 1
            pts.add((24, 3))
            pts.discard((24, 4))
        a = np.zeros((16, 32, 4), np.uint8)
        for x, y in pts:
            a[y, x] = [0, 0, 0, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "d.png")

    def test_isolines_clean_diamond(self):
        self.diamond()
        code, res = self.run_pxw("isolines", "d.png")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["segments"], 4)
        self.assertEqual(res["fails"], 0)

    def test_isolines_one_bad_run(self):
        self.diamond(perturb=True)
        code, res = self.run_pxw("isolines", "d.png")
        self.assertEqual(code, 1)
        self.assertEqual(res["fails"], 1)
        self.assertIn(3, res["failed"][0]["runs"])

    def test_isolines_ratio1_and_irregular(self):
        a = np.zeros((16, 16, 4), np.uint8)
        for i in range(12):
            a[i, i] = [0, 0, 0, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "l1.png")
        code, res = self.run_pxw("isolines", "l1.png", "--ratio", 1)
        self.assertEqual((code, res["fails"]), (0, 0), res)
        self.assertEqual(res["segments"], 1)
        a = np.zeros((8, 16, 4), np.uint8)
        x = 0
        for y, n in enumerate([2, 1, 2, 2, 1]):
            a[y, x:x + n] = [0, 0, 0, 255]
            x += n
        Image.fromarray(a, "RGBA").save(self.dir / "l2.png")
        code, res = self.run_pxw("isolines", "l2.png", "--min-len", 4)
        self.assertEqual(code, 1, res)
        self.assertEqual(res["failed"][0]["runs"], [2, 1, 2, 2, 1])

    def test_isolines_tile_lattice(self):
        a = np.zeros((16, 32, 4), np.uint8)
        for y in range(16):
            k = y if y < 8 else 15 - y
            a[y, 16 - 2 * (k + 1):16 + 2 * (k + 1)] = [90, 160, 60, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "t.png")
        code, res = self.run_pxw("isolines", "t.png", "--tile", "32x16")
        self.assertEqual(code, 0, res)
        self.assertEqual((res["misaligned_px"], res["mirror_mismatch_px"]), (0, 0))
        a[3, 9] = 0
        Image.fromarray(a, "RGBA").save(self.dir / "t.png")
        code, res = self.run_pxw("isolines", "t.png", "--tile", "32x16")
        self.assertEqual(code, 1)
        self.assertEqual(res["misaligned_px"], 1)

    def test_isocircle_symmetric(self):
        code, res = self.run_pxw("isocircle", "c.png", "--w", 16)
        self.assertEqual(code, 0, res)
        self.assertEqual((res["width"], res["height"]), (16, 8))
        self.assertTrue(res["symmetry"]["h_flip"] and res["symmetry"]["v_flip"])
        m = np.array(Image.open(self.dir / "c.png"))[..., 3] > 0
        self.assertTrue((m == m[::-1]).all() and (m == m[:, ::-1]).all())
        code, res = self.run_pxw("isocircle", "r.png", "--w", 16, "--plane", "right")
        self.assertTrue(res["symmetry"]["rot180"])

    def nes_img(self, cols, size=16):
        a = np.zeros((size, size, 4), np.uint8)
        for i, c in enumerate(cols):
            a[:, i] = pxw.parse_rgb(c) + [255]
        Image.fromarray(a, "RGBA").save(self.dir / "n.png")

    def test_fit_nes_sprite(self):
        self.nes_img(["000000", "f83800", "fca044", "fcfcfc"])
        code, res = self.run_pxw("fit", "n.png", "--target", "nes", "--sprite")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["sprite_colours"], 4)
        self.nes_img(["000000", "f83800", "fca044", "fcfcfc", "0078f8"])
        code, res = self.run_pxw("fit", "n.png", "--target", "nes", "--sprite")
        self.assertEqual(code, 1)

    def test_fit_nes_scene_and_off_palette(self):
        cols = pxw.NES_PALETTE[:14]
        self.assertIn("000000", cols)
        self.nes_img(cols, 32)
        code, res = self.run_pxw("fit", "n.png", "--target", "nes", "--scene")
        self.assertEqual(code, 1)
        self.assertEqual((res["scene_colours"], res["scene_budget"]), (14, 13))
        self.nes_img(["000000", "123456"])
        code, res = self.run_pxw("fit", "n.png", "--target", "nes", "--sprite")
        self.assertEqual(code, 1)
        self.assertEqual([o["colour"] for o in res["nes_palette_off"]], ["123456"])

    def test_screen_native(self):
        code, res = self.run_pxw("screen", "--native", "470x240")
        d = res["displays"][0]
        self.assertEqual((d["exact"], d["scale"], d["bars"]), (False, 4, [20, 60]))
        code, res = self.run_pxw("screen", "--native", "480x270")
        self.assertEqual([(d["exact"], d["scale"]) for d in res["displays"]], [(True, 4), (False, 5), (True, 8)])
        code, res = self.run_pxw("screen", "--native", "320x180")
        self.assertTrue(all(d["exact"] for d in res["displays"]))
        code, res = self.run_pxw("screen")
        names = [n["native"] for n in res["natives"]]
        for n in ("320x180", "384x216", "480x270", "640x360"):
            self.assertIn(n, names)
        self.assertNotIn("426x240", names)

    def test_screen_sprite(self):
        a = np.zeros((32, 16, 4), np.uint8)
        a[2:32, 2:14] = [200, 80, 60, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "s.png")
        code, res = self.run_pxw("screen", "--native", "480x270", "--sprite", "s.png")
        self.assertEqual(code, 0, res)
        sp = res["sprite"]
        self.assertEqual((sp["tiles"], sp["margins"], sp["margins_pct"]), ([1, 2], [2, 2], [12.5, 12.5]))
        self.assertEqual(sp["screen_pct"], 11.1)
        self.assertEqual(sp["warnings"], [])
        b = np.zeros((32, 20, 4), np.uint8)
        b[2:32, 4:16] = [200, 80, 60, 255]
        Image.fromarray(b, "RGBA").save(self.dir / "s2.png")
        code, res = self.run_pxw("screen", "--native", "480x270", "--sprite", "s2.png")
        self.assertTrue(any("whole number" in w for w in res["sprite"]["warnings"]))


class TestSlynyrdFixes(Base):
    """1.3.1: verifier bugs in isocircle, screen and isolines."""

    def test_isocircle_tiny_width_is_usage_error(self):
        for w in (0, 1):
            code, res = self.run_pxw("isocircle", "c.png", "--w", w)
            self.assertEqual(code, 2, res)
            self.assertIn("--w", res["error"])

    def test_screen_zero_native_is_usage_error(self):
        code, res = self.run_pxw("screen", "--native", "0x0")
        self.assertEqual(code, 2, res)

    def test_screen_no_exact_scale_fails(self):
        code, res = self.run_pxw("screen", "--native", "470x240")
        self.assertEqual(code, 1)
        self.assertIn("no_exact_scale", res["errors"])
        code, res = self.run_pxw("screen", "--native", "480x270")
        self.assertEqual(code, 0, res)

    def test_isolines_one_pixel_jag_fails(self):
        a = np.zeros((12, 30, 4), np.uint8)
        x = 0
        for y in range(10):
            a[y, x:x + 2] = [0, 0, 0, 255]
            x += 2
        a[4, 8] = 0
        a[5, 8] = [0, 0, 0, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "jag.png")
        code, res = self.run_pxw("isolines", "jag.png")
        self.assertEqual(code, 1, res)
        self.assertGreaterEqual(res["fails"], 1)

    def test_isolines_diamond_apex_16_and_17(self):
        for h in (16, 17):
            a = np.zeros((h, 32, 4), np.uint8)
            for y in range(h):
                k = min(y, h - 1 - y)
                a[y, 16 - 2 * k - 1:16 + 2 * k + 1] = [90, 160, 60, 255]
            Image.fromarray(a, "RGBA").save(self.dir / "d.png")
            code, res = self.run_pxw("isolines", "d.png")
            self.assertEqual((code, res["segments"], res["fails"]), (0, 4, 0), (h, res))


class TestRampMaterial(unittest.TestCase):
    """ramp --check --material: a good metal, ice and slime ramp pass; a warm-light metal and short ice fail."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def check(self, cols, mat):
        (self.dir / "r.hex").write_text(chr(10).join(cols))
        r = subprocess.run([sys.executable, str(PXW), "ramp", "--check", "r.hex", "--material", mat],
                           capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_materials(self):
        metal = ["2a1408", "6b3a1c", "9a7a5c", "a8b0b8", "d8e4f0", "ffffff"]
        self.assertEqual(self.check(metal, "metal")[0], 0)
        code, res = self.check(["101830", "304060", "c08040", "ffc060", "fff0a0"], "metal")
        self.assertEqual(code, 0)
        self.assertTrue(res["material"]["warns"])
        for good in (["1e2232", "37405a", "5d6b85", "93a3b8", "d4dde6", "ffffff"],
                     ["202020", "505050", "808080", "b0b0b0", "e0e0e0"]):
            code, res = self.check(good, "metal")
            self.assertEqual(code, 0, res["material"])
        self.assertEqual(self.check(["404040", "505050", "606060", "707070", "808080"], "metal")[0], 1)
        ice = ["101848", "203c80", "3c78c0", "7cc0f0", "c0e0f8", "f8fcff"]
        self.assertEqual(self.check(ice, "ice")[0], 0)
        self.assertEqual(self.check(ice[1:], "ice")[0], 1)
        self.assertEqual(self.check(["104020", "208840", "50d060", "e8ffe0"], "slime")[0], 0)
        self.assertEqual(self.check(["104020", "208840", "50d060", "60e070"], "slime")[0], 1)


class TestLines(unittest.TestCase):
    """lines: regular, 2-2-3 pattern and curve pass; a broken rhythm and a thick spot fail; _rhythm kinds."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(PXW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def line(self, runs, name, extra=None):
        a = np.zeros((40, 60, 4), np.uint8)
        x, y = 1, 1
        for r in runs:
            a[y, x:x + r] = (0, 0, 0, 255)
            x += r
            y += 1
        for ex, ey in extra or []:
            a[ey, ex] = (0, 0, 0, 255)
        Image.fromarray(a).save(self.dir / name)
        return name

    def test_kinds(self):
        self.assertEqual(pxw._rhythm([3, 3, 3]), "regular")
        self.assertEqual(pxw._rhythm([2, 2, 3, 2, 2, 3]), "pattern")
        self.assertEqual(pxw._rhythm([5, 4, 2, 1]), "curve")
        self.assertEqual(pxw._rhythm([2, 4, 1, 3, 2]), "broken")
        self.assertEqual(pxw._rhythm([2, 2, 5, 2, 2]), "broken")  # one bad step, not a period-3 pattern
        self.assertEqual(pxw._rhythm([3, 3, 3, 1, 3, 3, 3]), "broken")  # one dip, not a V-curve
        self.assertEqual(pxw._rhythm([4, 3, 2, 1, 1, 2, 3, 4]), "curve")

    def test_cli(self):
        code, res = self.cli("lines", self.line([3, 3, 3, 3, 3, 3], "r.png"), "--color", "000000")
        self.assertEqual((code, res["kinds"]["regular"]), (0, 1))
        code, res = self.cli("lines", self.line([2, 2, 2, 3, 2, 2, 3, 2, 2], "p.png"), "--color", "000000")
        self.assertEqual((code, res["kinds"]["pattern"]), (0, 1))
        code, res = self.cli("lines", self.line([2, 2, 4, 1, 3, 2, 2], "b.png"), "--color", "000000")
        self.assertEqual((code, res["broken"]), (1, 1))
        code, res = self.cli("lines", self.line([3, 3, 3, 3, 3], "t.png", extra=[(1, 2), (2, 2)]), "--color", "000000")
        self.assertEqual(code, 1)
        self.assertTrue(res["thick_spots"])


class TestIsoOrder(unittest.TestCase):
    """isoorder: an order only between boxes that share pixels, and an answer when no order is right."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, parts, *args):
        (self.dir / "p.json").write_text(parts if isinstance(parts, str) else json.dumps(parts))
        r = subprocess.run([sys.executable, str(PXW), "isoorder", "p.json", *args], capture_output=True, text=True,
                           cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    @staticmethod
    def box(name, at, size, **kw):
        return dict(name=name, at=at, size=size, **kw)

    def test_order_follows_the_turn(self):
        seat = [self.box("back", [0, 0, 0], [0.2, 1, 1.5]), self.box("seat", [0.2, 0, 0], [0.8, 1, 0.5])]
        code, res = self.cli(seat, "--out", "s.png")
        self.assertEqual((code, [r["order"][0] for r in res["rotations"]]), (0, ["back", "back", "seat", "seat"]))
        self.assertTrue(all(r["wrong_px"] == 0 and not r["no_order"] for r in res["rotations"]))
        with Image.open(self.dir / "s.png") as im:
            self.assertGreater(im.width, 4 * 60)

    def test_ring_has_no_order(self):
        ring = [self.box("a", [1, 0, 0], [1, 3, 1]), self.box("b", [0, 1, 1], [2, 1, 2]),
                self.box("c", [0, 2, 0], [1, 1, 2])]
        code, res = self.cli(ring, "--rot", "0", "--out", "s.png")
        row = res["rotations"][0]
        self.assertEqual((code, sorted(row["no_order"][0]), row["both_ways"]), (1, ["a", "b", "c"], []))
        self.assertGreater(row["wrong_px"], 0)
        red = (pxw.load_u8(self.dir / "s.png") == [255, 0, 0, 255]).all(-1).sum()
        self.assertEqual(int(red), row["wrong_px"])
        self.assertEqual(self.cli(ring[:2], "--rot", "0")[0], 0)

    def test_parts_without_an_order_can_still_exit_0(self):
        """Nothing is painted wrong when either order gives the same picture, so a script has to read no_order; the
        help and blocks.md say so."""
        for size in ([1, 1, 1], [2, 2, 0]):
            at = [0, 0, 0] if size[2] else [1, 1, 0]
            code, res = self.cli([self.box("a", [0, 0, 0], size), self.box("b", at, size)])
            self.assertEqual((code, res["ok"]), (0, True))
            self.assertTrue(all(sorted(r["no_order"][0]) == ["a", "b"] for r in res["rotations"]))
        said = subprocess.run([sys.executable, str(PXW), "isoorder", "--help"], capture_output=True, text=True).stdout
        doc = (PXW.parents[2] / "pixelwright-make" / "references" / "blocks.md").read_text(encoding="utf-8")
        for text in (said, doc):
            text = " ".join(text.split())
            self.assertIn("read no_order as well", text.replace("`", ""))
            self.assertIn("hidden behind a third part", text)

    def test_parts_that_never_meet_are_not_ordered(self):
        """The first and third box share no pixel. Ordering them as well would close a ring that is not there."""
        code, res = self.cli([self.box("a", [1, 3, 1], [1, 1, 2]), self.box("b", [1, 1, 2], [3, 2, 1]),
                              self.box("c", [3, 1, 1], [2, 3, 1])], "--rot", "0")
        self.assertEqual((code, res["rotations"][0]["no_order"], res["rotations"][0]["wrong_px"]), (0, [], 0))

    def test_an_item_someone_stands_on(self):
        court = [self.box("floor", [0, 0, 0], [4, 3, 0], item="court"),
                 self.box("hoop", [0, 1, 0], [0.2, 1, 3], item="court"), self.box("player", [0.4, 2.6, 0], [0.4, 0.4, 1.6])]
        code, res = self.cli(court, "--items")  # turned twice, the hoop is in front of the player
        self.assertEqual((code, [bool(r["wrong_px"]) for r in res["rotations"]]), (1, [False, False, True, False]))
        pair = res["rotations"][2]["both_ways"][0]
        self.assertEqual(sorted(map(tuple, pair["in_front"])), [("hoop", "player"), ("player", "floor")])
        court[1]["item"] = "hoop"
        self.assertEqual(self.cli(court, "--items")[0], 0)

    def test_random_rooms_paint_like_the_depth_test(self):
        rng, clean = np.random.default_rng(3), 0
        for _ in range(60):
            boxes = []
            while len(boxes) < 7:
                a, s = rng.integers(0, 9, 3) / 2.0, rng.integers(1, 5, 3) / 2.0
                if all((np.minimum(a + s, b + t) <= np.maximum(a, b)).any() for b, t in boxes):
                    boxes.append((a, s))
            lo = np.array([b[0] for b in boxes])
            hi = lo + np.array([b[1] for b in boxes])
            order, rings = pxw.iso_sequence(pxw.iso_relation(lo, hi, 0.8), ((lo + hi) / 2).sum(1))
            self.assertEqual(sorted(order), list(range(7)))
            if rings:
                continue
            clean += 1
            layers, shape = pxw._iso_layers([dict(colour=[90, 90, 90])] * 7, lo, hi, (32, 16), 20)
            true, got = (pxw._iso_paint(layers, shape, order, np.arange(7), t)[0] for t in (True, False))
            self.assertEqual(int((true != got).sum()), 0)
        self.assertGreater(clean, 50)

    def test_bad_input(self):
        good = self.box("a", [0, 0, 0], [1, 1, 1])
        for bad in ("[]", "null", "{", "[3]", '[{"at": [0, 0, 0], "size": [1, 1, NaN]}]', [good, good],
                    [dict(good, size=[1, 1, -1])], [dict(good, size=[0, 0, 1])], [dict(good, color="1,2")],
                    [dict(good, size=[900000, 1, 1])]):
            code, res = self.cli(bad)
            self.assertEqual((code, res["ok"]), (1, False), bad)
        for args in (("--tile", "0x0"), ("--rise", "0"), ("--rise", "-4")):
            self.assertEqual(self.cli([good], *args)[0], 2, args)


class TestYSort(unittest.TestCase):
    """ysort: one offset at the base; an L-shaped prop splits into two pieces with their own ground rows."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(PXW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_ysort(self):
        a = np.zeros((32, 32, 4), np.uint8)
        a[2:30, 4:12] = (90, 90, 90, 255)  # tall part, meets the ground at row 29
        a[14:20, 12:28] = (120, 80, 40, 255)  # arm, meets the ground at row 19
        Image.fromarray(a).save(self.dir / "l.png")
        code, res = self.cli("ysort", "l.png")
        self.assertEqual((code, len(res["pieces"]), res["pieces"][0]["sort_y"]), (0, 1, 29))
        code, res = self.cli("ysort", "l.png", "--split", "--slices", "s")
        self.assertEqual([(p["x"], p["w"], p["sort_y"]) for p in res["pieces"]], [(4, 8, 29), (12, 16, 19)])
        self.assertTrue((self.dir / "s" / "l_piece1.png").exists())
        code, res = self.cli("ysort", "l.png", "--float", "3")
        self.assertEqual(res["pieces"][0]["sort_y"], 32)
        s = np.zeros((16, 16, 4), np.uint8)
        for x in range(10):
            s[x, x] = (200, 200, 200, 255)  # a wall drifting one row a column
        Image.fromarray(s).save(self.dir / "slope.png")
        code, res = self.cli("ysort", "slope.png", "--split")
        self.assertEqual([p["w"] for p in res["pieces"]], [5, 5])
        t = np.zeros((8, 7, 4), np.uint8)
        t[0, :] = (90, 60, 30, 255)  # signpost arms
        t[:, 3] = (90, 60, 30, 255)  # post
        Image.fromarray(t).save(self.dir / "t.png")
        self.assertEqual(len(self.cli("ysort", "t.png", "--split")[1]["pieces"]), 3)
        code, res = self.cli("ysort", "t.png", "--split", "--overhang")
        self.assertEqual([(p["x"], p["w"], p["sort_y"]) for p in res["pieces"]], [(0, 7, 7)])


def _slope(halftone, runs=7, run=3, bg=(200, 200, 200), ink=(20, 20, 20)):
    """A dark fill under a run:1 staircase on a light ground, with one halftone pixel at each step corner."""
    a = np.zeros((runs + 4, runs * run + 2, 4), np.uint8)
    a[...] = (*bg, 255)
    H = a.shape[0]
    for i in range(runs):
        top = H - 2 - i
        a[top:, i * run:(i + 1) * run] = (*ink, 255)
        if i < runs - 1:
            a[top - 1, (i + 1) * run - 1] = (*halftone, 255)
    a[H - 2 - runs:, runs * run:] = (*ink, 255)
    return a


def _rings(n=4, w=4):
    s = 2 * n * w
    a = np.zeros((s, s, 4), np.uint8)
    for y in range(s):
        for x in range(s):
            d = max(abs(x - s // 2 + 0.5), abs(y - s // 2 + 0.5))
            a[y, x] = (40 + 40 * min(n - 1, int(d) // w), 60, 120, 255)
    return a


def _sphere(r=14, dither=False):
    s = 2 * r + 4
    a = np.zeros((s, s, 4), np.uint8)
    ramp = [(30, 20, 40), (70, 50, 90), (120, 90, 150), (180, 150, 210), (230, 215, 245)]
    lx, ly, lz = -0.6, -0.6, 0.53
    for y in range(s):
        for x in range(s):
            dx, dy = (x - s / 2 + 0.5) / r, (y - s / 2 + 0.5) / r
            q = dx * dx + dy * dy
            if q > 1:
                continue
            if q > 0.86:
                a[y, x] = (*ramp[0], 255)
                continue
            dz = math.sqrt(1 - q)
            lam = max(0.0, dx * lx + dy * ly + dz * lz) ** 1.6 * 3.99
            if dither:
                lam += 0.5 * (((x + y) % 2) - 0.5)
            a[y, x] = (*ramp[1 + max(0, min(3, int(lam)))], 255)
    return a


class TestGrimoire(unittest.TestCase):
    """aa, tells --colour and clean --square-lines (pixel-grimoire harvest); fixtures drawn here."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(PXW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def put(self, a, name):
        Image.fromarray(a).save(self.dir / name)
        return name

    def test_aa_value_between_neighbours(self):
        code, res = self.cli("aa", self.put(_slope((110, 110, 110)), "good.png"))
        self.assertEqual((code, res["halftones"], res["flags"]), (0, 6, []))
        code, res = self.cli("aa", self.put(_slope((240, 240, 240)), "bad.png"))
        self.assertEqual((code, res["wrong_value"]), (1, 6))
        self.assertIn("wrong_value", res["flags"])

    def test_aa_thin_line_is_not_a_halftone(self):
        def thin(ht):  # 2:1 one-pixel dark line on a light ground, a halftone continuing each step
            a = np.full((14, 30, 4), (240, 220, 180, 255), np.uint8)
            for i in range(10):
                a[12 - i, 2 + 2 * i:4 + 2 * i] = (60, 30, 10, 255)
                if i < 8:
                    a[12 - i, 4 + 2 * i] = (*ht, 255)
            return a
        code, res = self.cli("aa", self.put(thin((150, 125, 95)), "tg.png"))
        self.assertEqual((code, res["halftones"], res["wrong_value"]), (0, 8, 0))
        code, res = self.cli("aa", self.put(thin((20, 10, 5)), "tb.png"))
        self.assertEqual((code, res["wrong_value"]), (1, 8))
        self.assertTrue(all(x == 4 + 2 * (12 - y) for x, y in res["first"]["wrong_value"]))  # the halftones, not the line

    def test_aa_on_one_to_one_diagonal(self):
        a = np.full((16, 16, 4), (200, 200, 200, 255), np.uint8)
        for i in range(16):
            a[i, i] = (20, 20, 20, 255)
            if i < 15:
                a[i, i + 1] = a[i + 1, i] = (110, 110, 110, 255)
        code, res = self.cli("aa", self.put(a, "d.png"))
        self.assertEqual(code, 1)
        self.assertIn("aa_on_diagonal", res["flags"])
        self.assertNotIn("aa_on_diagonal", self.cli("aa", self.put(_slope((110, 110, 110)), "s.png"))[1]["flags"])

    def test_aa_bands(self):
        code, res = self.cli("aa", self.put(_rings(), "r.png"))
        self.assertGreater(res["bands"], 0.5)
        self.assertIn("bands", res["flags"])
        for d in (False, True):
            res = self.cli("aa", self.put(_sphere(dither=d), "sp.png"))[1]
            self.assertNotIn("bands", res["flags"], res["bands"])

    def test_tells_colour(self):
        loud = np.zeros((18, 18, 4), np.uint8)
        for i in range(9):
            rgb = Image.new("HSV", (1, 1), (int(i * 255 / 9), 255, 255)).convert("RGB").getpixel((0, 0))
            loud[2 * i:2 * i + 2, :] = (*rgb, 255)
        code, res = self.cli("tells", self.put(loud, "loud.png"), "--colour")
        self.assertEqual((code, res["scheme"]), (0, "busy"))
        self.assertEqual(set(res["colour_warn"]), {"loud_area", "busy_hues"})
        g = np.zeros((20, 20, 4), np.uint8)
        g[:, :] = (70, 110, 60, 255)
        g[10:, :] = (50, 80, 45, 255)
        g[0:4, 0:4] = (220, 30, 30, 255)  # 16 of 400 px: a 4 % red detail
        res = self.cli("tells", self.put(g, "g.png"), "--colour")[1]
        self.assertEqual((res["scheme"], res["colour_warn"]), ("complementary", []))
        self.assertLess(res["loud_share"], 0.05)
        m = np.zeros((8, 8, 4), np.uint8)
        for i, rgb in enumerate([(30, 40, 90), (50, 70, 140), (80, 110, 190), (130, 160, 230)]):
            m[2 * i:2 * i + 2] = (*rgb, 255)
        self.assertEqual(self.cli("tells", self.put(m, "m.png"), "--colour")[1]["scheme"], "mono")
        gr = np.zeros((8, 8, 4), np.uint8)
        gr[:4], gr[4:] = (40, 40, 40, 255), (160, 160, 160, 255)
        code, res = self.cli("tells", self.put(gr, "gr.png"), "--colour")
        self.assertEqual((code, res["hue_families"], res["scheme"], res["colour_warn"]), (0, [], "grey", []))
        self.assertNotIn("hue_families", self.cli("tells", "gr.png")[1])

    @staticmethod
    def joins(a, col=None):
        on = a[..., 3] > 0
        if col is not None:
            on &= (a[..., :3] == col).all(-1)
        h, w = on.shape
        return sum(1 for y in range(h - 1) for x in range(w) for dx in (-1, 1)
                   if 0 <= x + dx < w and on[y, x] and on[y + 1, x + dx] and not on[y, x + dx] and not on[y + 1, x])

    def test_square_lines(self):
        a = np.zeros((12, 12, 4), np.uint8)
        for i in range(10):
            a[1 + i, 1 + i] = (0, 0, 0, 255)
        self.assertEqual(self.joins(a), 9)
        code, res = self.cli("clean", self.put(a, "d.png"), "o.png", "--square-lines")
        b = np.array(Image.open(self.dir / "o.png").convert("RGBA"))
        self.assertEqual((code, res["added"], self.joins(b), int((b[..., 3] > 0).sum()), res["colours"]), (0, 9, 0, 19, 1))
        c = np.zeros((24, 24, 4), np.uint8)
        for y in range(24):
            for x in range(24):
                d = math.hypot(x - 11.5, y - 11.5)
                if d <= 10:
                    c[y, x] = (20, 20, 30, 255) if d > 9 else (200, 120, 60, 255)
        self.assertGreater(self.joins(c, (20, 20, 30)), 0)
        self.cli("clean", self.put(c, "c.png"), "co.png", "--square-lines")
        e = np.array(Image.open(self.dir / "co.png").convert("RGBA"))
        self.assertEqual(self.joins(e, (20, 20, 30)), 0)
        fill = (c[..., :3] == (200, 120, 60)).all(-1)
        self.assertTrue((e[fill] == c[fill]).all())
        self.assertEqual(self.cli("clean", "d.png", "x.png", "--corners", "--square-lines")[0], 2)


class BgFringeTest(unittest.TestCase):
    """A sprite with a one-pixel blend ring between it and the background: fringe_left reports it, --fringe peels it."""

    def sprite(self):
        a = np.zeros((20, 20, 4), np.uint8)
        a[...] = [146, 131, 149, 255]           # lavender background
        a[4:16, 4:16] = [173, 155, 95, 255]      # halo: half body, half background
        a[5:15, 5:15] = [200, 180, 40, 255]      # yellow body
        a[7:9, 7:9] = [24, 20, 37, 255]          # dark eye inside must survive
        return a

    def test_reports_then_peels(self):
        a = self.sprite()
        _, off = pxw.remove_background(a, tol=20)
        self.assertEqual(off["fringe_cleared"], 0)
        self.assertGreater(off["fringe_left"], 0)
        self.assertIn("--fringe", off["hint"])
        b, on = pxw.remove_background(a, tol=20, fringe=2)
        self.assertEqual(on["fringe_cleared"], 44)
        self.assertEqual(on["fringe_left"], 0)
        self.assertEqual(int((b[..., 3] > 0).sum()), 100)


class GhostFaceTest(unittest.TestCase):
    """--holes must not bite skin that only comes near the background; holes finds bites, --fill restores them;
    --shadow clears the background-hued cast shadow."""

    def scene(self):
        rng = np.random.default_rng(1)
        a = np.zeros((30, 30, 4), np.uint8)
        a[...] = [146, 131, 149, 255]                        # lavender background
        a[..., :3] = np.clip(a[..., :3].astype(int) + rng.integers(-2, 3, (30, 30, 3)), 0, 255)
        a[25:28, 4:26] = [110, 99, 113, 255]                 # cast shadow: background, darker
        a[4:24, 6:24] = [20, 20, 25, 255]                    # dark outline box
        a[5:23, 7:23] = [140, 150, 140, 255]                 # grey-green skin, near the background
        a[8:11, 10:13] = [250, 250, 235, 255]                # eye white
        a[14:20, 14:20] = [20, 20, 25, 255]                  # ring of outline around a true gap
        a[15:19, 15:19] = a[0, 0]                            # the gap: real background
        return a

    def test_guard_holes_fill_shadow(self):
        a = self.scene()
        b, info = pxw.remove_background(a, tol=40, holes=4)
        self.assertTrue((b[6:12, 8:13, 3] == 255).all())      # skin kept (old code cleared it)
        self.assertTrue((b[15:19, 15:19, 3] == 0).all())      # real gap cleared
        hs = pxw.sprite_holes(b, a)
        self.assertEqual([h["kind"] for h in hs], ["gap"])
        bitten = b.copy(); bitten[6:9, 8:12, 3] = 0           # a bite like the ghost faces
        kinds = sorted(h["kind"] for h in pxw.sprite_holes(bitten, a))
        self.assertEqual(kinds, ["bite", "gap"])
        tight, _ = pxw.remove_background(a, tol=18, holes=4)
        self.assertTrue((tight[25:28, 4:26, 3] == 255).any())  # at a safe tol the shadow stays without --shadow
        c, info = pxw.remove_background(a, tol=18, holes=4, shadow=True)
        self.assertEqual(int(c[25:28, 4:26, 3].max()), 0)
        self.assertGreater(info["shadow_cleared"], 0)
        self.assertTrue((c[6:12, 8:13, 3] == 255).all())


class BlocksTest(unittest.TestCase):
    """blocks: block size from run lengths, judged tile by tile; a painted patch inside pixel art is found."""

    def art(self):
        rng = np.random.default_rng(3)
        pal = np.array([INK, RED, PINK, [60, 160, 90], [240, 220, 120], [40, 70, 160]], np.uint8)
        small = pal[rng.integers(0, len(pal), (40, 40))]
        a = np.kron(small, np.ones((4, 4, 1), np.uint8))
        return np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])

    def test_clean_upscale(self):
        r = pxw.blocks_best(self.art())
        self.assertEqual(r["verdict"], "pixel")
        self.assertEqual(r["scale"], [4.0, 4.0])
        self.assertEqual(r["native"], [40, 40])

    def test_painted_patch_is_mixed(self):
        a = self.art()
        yy, xx = np.mgrid[0:64, 0:64]
        a[64:128, 64:128, 0] = (xx * 4).astype(np.uint8)          # smooth ramps: no blocks at all
        a[64:128, 64:128, 1] = (yy * 4).astype(np.uint8)
        a[64:128, 64:128, 2] = ((xx + yy) * 2).astype(np.uint8)
        r = pxw.blocks_metrics(a, 8, 4)
        self.assertGreater(r["bad_tiles"], 0)
        for x, y, w, h, *_ in r["regions"]:
            self.assertTrue(x + w > 64 and x < 128 and y + h > 64 and y < 128, (x, y))

    def test_expect_mismatch_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.png"
            Image.fromarray(self.art()).save(p)
            r = subprocess.run([sys.executable, str(PXW), "blocks", str(p), "--expect", "32x32", "--fix",
                                str(Path(d) / "f.png")], capture_output=True, text=True)
            res = json.loads(r.stdout)
            self.assertEqual(r.returncode, 1)
            self.assertIn("size_mismatch", res)
            self.assertEqual(Image.open(Path(d) / "f.png").size, (40, 40))


class TouchupTest(unittest.TestCase):
    """touchup: a human's hand edit of the agent's sprite is aligned and sorted into what changed."""

    def run_touchup(self, agent, human, *extra):
        with tempfile.TemporaryDirectory() as d:
            pxw.save_u8(agent, f"{d}/a.png"); pxw.save_u8(human, f"{d}/h.png")
            r = subprocess.run([sys.executable, str(PXW), "touchup", f"{d}/a.png", f"{d}/h.png", *extra],
                               capture_output=True, text=True, cwd=d)
            return r.returncode, json.loads(r.stdout), d, (Path(d) / "diff.png").exists() and Image.open(
                Path(d) / "diff.png").size

    def test_identical_reports_nothing(self):
        s = np.pad(draw_sprite(), ((2, 2), (2, 2), (0, 0)))
        code, out, _, _ = self.run_touchup(s, s.copy())
        self.assertEqual(code, 0)
        self.assertEqual((out["changed"], out["mirrored"], out["shift"]), (0, False, [0, 0]))
        self.assertEqual(out["hints"], [])

    def test_mirror_shift_specks_and_swap_are_recovered(self):
        human = np.pad(draw_sprite(), ((2, 2), (2, 2), (0, 0)))
        human[(human[..., :3] == PINK).all(-1)] = [240, 150, 170, 255]  # the human's new highlight colour
        human[19, 6] = INK + [255]  # one rim pixel added
        agent = np.pad(draw_sprite(), ((2, 2), (2, 2), (0, 0)))
        agent[14, 9] = agent[16, 11] = [255, 0, 255, 255]  # two stray pixels the human cleared
        moved = np.zeros_like(agent); moved[:, :-1] = agent[:, 1:]  # the agent's sprite sat 1 px left ...
        agent = moved[:, ::-1].copy()  # ... and faced the other way
        code, out, d, size = self.run_touchup(agent, human, "--diff", "diff.png", "--zoom", "4")
        self.assertEqual(code, 0)
        self.assertTrue(out["mirrored"])
        self.assertEqual(out["shift"], [1, 0])
        self.assertGreater(out["changed_raw"], out["changed"])
        self.assertEqual((out["removed"], out["added"], out["recoloured"]), (0, 1, 6))
        self.assertEqual(out["orphans_cleared"], 2)
        top = out["swaps"][0]
        self.assertEqual((top["from"], top["to"], top["pixels"], top["from_gone"]), ("e06f8b", "f096aa", 4, True))
        self.assertEqual(out["colours_new"], ["f096aa"])
        self.assertEqual(size, (80, 80))
        self.assertTrue(any(h.startswith("mirrored") for h in out["hints"]))

    def test_edge_strays_shifted_off_canvas_are_counted(self):
        human = np.pad(draw_sprite(), ((3, 3), (3, 3), (0, 0)))
        h, w = human.shape[:2]
        agent = np.zeros_like(human); agent[:, 1:] = human[:, :-1]  # the agent's sprite sat 1 px right
        stray = [255, 0, 255, 255]
        agent[0, w // 2] = agent[h - 1, w // 2] = agent[h // 2, 0] = agent[h // 2, w - 1] = stray  # one per edge
        code, out, _, _ = self.run_touchup(agent, human)
        self.assertEqual(code, 0)
        self.assertEqual(out["shift"], [-1, 0])
        self.assertEqual(out["off_canvas"], 1)  # the right-edge stray leaves the frame on alignment
        self.assertEqual((out["removed"], out["orphans_cleared"]), (4, 4))
        self.assertEqual(out["changed"], 4)

    def test_sizes_must_match(self):
        s = draw_sprite()
        code, out, _, _ = self.run_touchup(s, np.pad(s, ((0, 2), (0, 0), (0, 0))))
        self.assertEqual(code, 1)
        self.assertIn("sizes differ", out["error"])


class TestTileFamily(Base):
    """tilecheck, tilevary and tilelay. The ground is drawn in code: pebbles of four greys that wrap on both axes."""

    def setUp(self):
        super().setUp()
        self.ground = self.pebbles()
        save(self.ground, self.dir / "g.png")

    @staticmethod
    def pebbles(n=32, seed=4):
        rng = np.random.default_rng(seed)
        a = np.full((n, n, 4), 255, np.uint8)
        a[..., :3] = (70, 66, 74)
        yy, xx = np.mgrid[0:n, 0:n]
        for _ in range(60):
            cy, cx, c = int(rng.integers(n)), int(rng.integers(n)), int(rng.integers(3))
            dy, dx = np.abs(yy - cy), np.abs(xx - cx)
            d = np.minimum(dy, n - dy) ** 2 + np.minimum(dx, n - dx) ** 2
            a[d <= 5, :3] = (70, 66, 74)
            a[d <= 3, :3] = [(112, 108, 116), (134, 130, 136), (152, 148, 150)][c]
        return a

    def check(self, *args):
        code, res = self.run_pxw("tilecheck", *args)
        self.assertIsInstance(res, dict, res)
        return code, res

    def faults(self, a):
        save(a, self.dir / "x.png")
        code, res = self.check("x.png")
        self.assertEqual(code, 0, res)  # faults of a single tile are news, not a failure
        return res["base"]["faults"]

    def test_faults_are_named_and_a_clean_tile_has_none(self):
        self.assertEqual(self.faults(self.ground), [])
        m = pxw._ring_mask(32, 32, 1)
        for gain, name in ((0.8, "dark_ring"), (1.3, "light_ring")):
            a = self.ground.copy()
            a[m, :3] = np.clip(a[m, :3] * gain, 0, 255).astype(np.uint8)
            self.assertIn(name, self.faults(a))
        a = self.ground.astype(float)
        a[..., :3] *= np.linspace(0.85, 1.15, 32)[None, :, None]
        self.assertIn("gradient", self.faults(a.astype(np.uint8)))
        a = self.ground.copy()
        a[10:18, 12:20, :3] = RED
        save(a, self.dir / "x.png")
        res = self.check("x.png")[1]["base"]
        self.assertEqual(res["faults"], ["bold_spot"])
        self.assertTrue(10 <= res["spot_at"][1] < 18 and 12 <= res["spot_at"][0] < 20, res["spot_at"])
        a = self.ground.copy()
        a[:, :16] = a[:1, :1]
        a[:, 16:] = 255
        self.assertIn("seam", self.faults(a))
        self.assertEqual(self.check("x.png", "--strict")[0], 1)

    def test_speckles_at_the_border_of_a_flat_tile_are_no_seam(self):
        """The mean step inside an almost flat tile is near zero, so lone speckles on the border passed the limit."""
        for seed in (0, 6, 9):
            flat, rng = np.full((32, 32, 4), 255, np.uint8), np.random.default_rng(seed)
            flat[..., :3] = (96, 120, 72)
            flat[rng.integers(0, 32, 14), rng.integers(0, 32, 14), :3] = (118, 142, 94)
            self.assertGreater(pxw.seam_ratio(flat), pxw.TILE_SEAM)  # the plain ratio would call it
            self.assertEqual(self.faults(flat), [], seed)
            flat[:, 28:, :3] = (110, 134, 86)  # a band that ends at the border
            self.assertIn("seam", self.faults(flat), seed)

    def test_a_busy_tile_is_not_blamed_for_its_own_contrast(self):
        """Big blotches give a strong ring and slope by chance; only values above the same tile shifted count."""
        blamed = 0
        for seed in range(12):
            rng = np.random.default_rng(seed)
            a = np.full((24, 24, 4), 255, np.uint8)
            cells = np.repeat(np.repeat(rng.integers(40, 230, (6, 6)), 4, 0), 4, 1)
            a[..., :3] = np.roll(cells, (2, 2), (0, 1))[..., None]
            f = pxw.tile_faults(a, 1)
            blamed += bool({"dark_ring", "light_ring", "gradient"} & set(f["faults"]))
        self.assertLessEqual(blamed, 2)

    def test_variants_keep_ring_and_colours_and_join_better_than_a_paste(self):
        code, res = self.run_pxw("tilevary", "g.png", "v", "--count", 4, "--mask")
        self.assertEqual((code, len(res["variants"])), (0, 4), res)
        m = pxw._ring_mask(32, 32, res["ring_px"])
        own = {tuple(c) for c in self.ground[..., :3].reshape(-1, 3).tolist()}
        seen = [self.ground]
        for r in res["variants"]:
            v = self.load("v/" + r["file"])
            self.assertTrue((v[m] == self.ground[m]).all())
            self.assertLessEqual({tuple(c) for c in v[..., :3].reshape(-1, 3).tolist()}, own)
            self.assertTrue(all((v != o).any(-1).mean() > 0.1 for o in seen))
            seen.append(v)
        at = [s for s, _ in pxw.tile_variants(self.ground, 12, 1, 4)]
        gap = lambda p, q: max(min(abs(u - v), 32 - abs(u - v)) for u, v in zip(p, q))
        self.assertTrue(all(gap(p, q) >= 0.15 * 32 for i, p in enumerate(at) for q in at[i + 1:]), at)
        with Image.open(self.dir / "v" / "g_mask.png") as im:
            mask = np.array(im)
        self.assertTrue(((mask == 0) == m).all())
        # the cut: steps across the join against pasting the same shift right behind the ring
        la, cut, paste = pxw._tile_lab(self.ground), [], []
        for r in res["variants"]:
            s = np.roll(la, r["shift"][::-1], (0, 1))
            got, _ = pxw._cut_inside(np.linalg.norm(s - la, axis=-1), 1, 4)
            for keep, steps in ((got, cut), (~m, paste)):
                t = np.where(keep[..., None], s, la)
                for ax in (0, 1):
                    steps.append(np.linalg.norm(np.diff(t, axis=ax), axis=-1)[np.diff(keep.astype(int), axis=ax) != 0])
        self.assertLess(np.concatenate(cut).mean(), 0.9 * np.concatenate(paste).mean())
        self.assertEqual(self.run_pxw("tilevary", "g.png", "w", "--count", 4)[1]["variants"], res["variants"])

    def test_family_gate_fails_on_each_fault(self):
        self.run_pxw("tilevary", "g.png", "v", "--count", 2)
        good, other = self.load("v/g_v1.png"), "v/g_v2.png"
        m = pxw._ring_mask(32, 32, 1)
        self.assertEqual(self.check("g.png", "v/g_v1.png", other)[0], 0)

        def problems(a, *args):
            save(a, self.dir / "bad.png")
            code, res = self.check("g.png", *args, other, *(() if args else ("bad.png",)))
            row = next(r for r in res["family"]["tiles"] if r["tile"] == "bad")
            self.assertEqual(code, 1 if row["problems"] or res["family"]["hard_pairs"] else 0)
            return row["problems"], res["family"]["hard_pairs"]

        a = good.copy()
        a[0, 5, :3] = (152, 148, 150) if a[0, 5, 0] != 152 else (70, 66, 74)
        self.assertEqual(problems(a)[0], ["ring"])
        a = good.copy()
        a[np.isin(a[..., 0], (112, 134)) & ~m] = (152, 148, 150, 255)  # own colours, but the whole inside is lighter
        self.assertEqual(problems(a)[0], ["drift"])
        a = good.copy()
        a[12:15, 12:15, :3] = RED
        self.assertIn("new_colours", problems(a)[0])
        self.assertEqual(problems(self.ground)[0], ["same_as the base"])
        self.assertEqual(problems(self.load(other))[0], ["same_as g_v2"])
        a = good.copy()
        a[:, -1, :3] = 255
        got = problems(a)
        self.assertIn("ring", got[0])
        self.assertTrue(got[1])
        # the same flower as a feature tile: allowed, unless it touches the ring
        a = good.copy()
        a[12:15, 12:15, :3] = RED
        save(a, self.dir / "flower.png")
        code, res = self.check("g.png", "v/g_v1.png", other, "--feature", "flower.png")
        self.assertEqual((code, res["family"]["tiles"][-1]["feature"]), (0, True), res)
        a[0, 12, :3] = RED
        save(a, self.dir / "flower.png")
        self.assertEqual(self.check("g.png", "v/g_v1.png", "--feature", "flower.png")[0], 1)

    def test_edited_pictures_are_joined_and_locked(self):
        a = self.ground.copy()
        a[..., :3] = np.clip(np.roll(a, (9, 13), (0, 1))[..., :3].astype(int) + 2, 0, 255)  # repainted, border and all
        a[14:18, 14:18, :3] = RED
        save(a, self.dir / "edit.png")
        code, res = self.run_pxw("tilevary", "g.png", "v", "--from", "edit.png")
        self.assertEqual((code, res["variants"][0]["source"]), (0, "edit.png"), res)
        self.assertEqual(res["family"]["tiles"][0]["new_colours"], 0)
        code, res = self.run_pxw("tilevary", "g.png", "k", "--from", "edit.png", "--keep-colours")
        self.assertEqual(code, 0, res)
        v = self.load("k/g_v1.png")
        self.assertEqual(v[15, 15, :3].tolist(), RED)
        self.assertTrue((v[0] == self.ground[0]).all())

    def test_an_edited_feature_brings_only_itself(self):
        """An edit model that adds one flower also shifts every other pixel, each ground colour in its own way."""
        rng, a = np.random.default_rng(1), self.ground.copy()
        for c, d in (((70, 66, 74), (-6, 4, 2)), ((112, 108, 116), (9, 6, -8)), ((134, 130, 136), (-3, 8, 6))):
            m = (self.ground[..., :3] == c).all(-1)
            a[m, :3] = np.array(c) + d + rng.integers(-2, 3, (int(m.sum()), 3))
        a[14:18, 14:18, :3] = RED
        save(a, self.dir / "edit.png")
        code, res = self.run_pxw("tilevary", "g.png", "k", "--from", "edit.png", "--keep-colours")
        self.assertEqual((code, res["family"]["tiles"][0]["new_colours"]), (0, 1), res)
        want = self.ground.copy()
        want[14:18, 14:18, :3] = RED
        self.assertTrue((self.load("k/g_v1.png") == want).all())

    def test_layout_hides_the_repeat_and_matches_its_map(self):
        self.run_pxw("tilevary", "g.png", "v", "--count", 4)
        flower = self.load("v/g_v1.png")
        flower[12:15, 12:15, :3] = RED
        save(flower, self.dir / "flower.png")
        vs = [f"v/g_v{i}.png" for i in range(1, 5)]
        code, res = self.run_pxw("tilelay", "lay", "g.png", *vs, "--feature", "flower.png", "--map", "20x12")
        self.assertEqual((code, res["repeat_naive"]), (0, 1.0), res)
        self.assertLess(res["repeat"], 0.75)
        meta = json.loads((self.dir / "lay" / "tilemap.json").read_text())
        g = np.array([c[0] for c in meta["map"]]).reshape(12, 20)
        self.assertFalse((g[1:] == g[:-1]).any() or (g[:, 1:] == g[:, :-1]).any())
        at = np.argwhere(g == 5)
        self.assertGreater(len(at), 0)
        self.assertTrue(all(np.abs(p - q).max() > 2 for i, p in enumerate(at) for q in at[i + 1:]))
        strip, pic = self.load("lay/tiles.png"), self.load("lay/preview.png")
        for y in range(12):
            for x in range(20):
                want = strip[:, g[y, x] * 32:g[y, x] * 32 + 32]
                self.assertTrue((pic[y * 32:y * 32 + 32, (21 + x) * 32:(22 + x) * 32] == want).all())
        self.assertEqual(self.run_pxw("tilelay", "one", "g.png")[0], 1)  # one tile only: nothing is hidden

    def test_wrong_input_is_one_json_error(self):
        clear = self.ground.copy()
        clear[3, 3, 3] = 0
        save(clear, self.dir / "clear.png")
        save(self.ground[:, :24], self.dir / "small.png")
        for args, word in ((("tilecheck", "clear.png"), "see-through"), (("tilecheck", "g.png", "small.png"), "24x32"),
                           (("tilecheck", "g.png", "--ring", 9), "--ring"),
                           (("tilevary", "g.png", "v", "--band", 40), "--band"),
                           (("tilevary", "g.png", "v", "--count", 0), "--count"),
                           (("tilelay", "l", "g.png", "--map", "9"), "--map")):
            code, res = self.run_pxw(*args)
            self.assertIn(code, (1, 2))
            self.assertIn(word, res["error"])
        flat = np.full((16, 16, 4), 255, np.uint8)
        save(flat, self.dir / "flat.png")
        self.assertEqual(self.faults(flat), [])
        code, res = self.run_pxw("tilevary", "flat.png", "f")
        self.assertEqual((code, res["family"]["tiles"][0]["problems"]), (1, ["same_as the base"]))


class TestOffgrid(TestGrimoire):
    """offgrid: a vector-smooth render is flagged, the same shape on a real pixel grid passes."""

    @staticmethod
    def _disc(size, r):
        from PIL import ImageDraw
        im = Image.new("RGB", (size * 4, size * 4), (140, 140, 160))
        ImageDraw.Draw(im).ellipse([size * 2 - r * 4, size * 2 - r * 4, size * 2 + r * 4, size * 2 + r * 4],
                                   fill=(240, 240, 240), outline=(0, 0, 0), width=12)
        return im.resize((size, size), Image.LANCZOS)

    def test_smooth_curve_flagged_and_fixed(self):
        a = np.asarray(self._disc(512, 180).convert("RGBA"))
        code, res = self.cli("offgrid", self.put(a, "smooth.png"), "--heatmap", "heat.png", "--fix", "fix.png")
        self.assertEqual((code, res["flags"]), (1, ["off_grid"]))
        self.assertTrue(res["regions"] and (self.dir / "heat.png").exists() and (self.dir / "fix.png").exists())

    def test_pixel_grid_curve_passes(self):
        small = self._disc(32, 11).quantize(3).convert("RGBA")
        a = np.asarray(small.resize((512, 512), Image.NEAREST))
        code, res = self.cli("offgrid", self.put(a, "pixel.png"))
        self.assertEqual((code, res["flags"]), (0, []))


class ShadowLeakAndIntact(unittest.TestCase):
    """2026-12-12 pizza man / riot cop: bg --shadow ate navy trousers and black armour through 1 px outline gaps,
    and the holes gate excused them as shade. Also intact: frames of one figure must stay in one piece."""

    def figure(self):
        bgc = [120, 112, 146]
        a = np.zeros((60, 60, 4), np.uint8); a[...] = bgc + [255]
        a[50:56, 10:50] = [100, 94, 124, 255]  # cast shadow: background hue, darker, wide, on the ground
        a[10:50, 20:40] = [20, 20, 20, 255]     # outline box
        a[11:49, 21:39] = [60, 58, 82, 255]     # trousers: background hue and darker, like a shadow
        a[30, 20] = bgc + [255]                 # a 1 px gap in the outline lets the shadow flood in
        return a

    def test_shadow_does_not_leak_through_outline_gaps(self):
        b, info = pxw.remove_background(self.figure(), tol=18, shadow=True)
        self.assertEqual(int(b[52, 12, 3]), 0)          # the real cast shadow goes
        self.assertEqual(int(b[30, 30, 3]), 255)        # the trousers stay
        self.assertLess(info["shadow_cleared"], 300)

    def test_holes_gate_counts_shade_inside_the_outline(self):
        with tempfile.TemporaryDirectory() as d:
            src = self.figure(); cut = src.copy()
            cut[11:49, 21:39] = 0; cut[np.all(src[..., :3] == [120, 112, 146], -1)] = 0
            pxw.save_u8(src, f"{d}/s.png"); pxw.save_u8(cut, f"{d}/c.png")
            r = subprocess.run([sys.executable, str(PXW), "holes", f"{d}/c.png", "--source", f"{d}/s.png",
                                "--fill", f"{d}/f.png"], capture_output=True, text=True)
            out = json.loads(r.stdout)
            self.assertGreater(out["leaked_px"], 100)
            self.assertEqual(out["leak_left"], 0)
            self.assertEqual(int(np.array(Image.open(f"{d}/f.png"))[30, 30, 3]), 255)

    def test_intact_flags_a_loose_fist(self):
        with tempfile.TemporaryDirectory() as d:
            still = np.zeros((40, 40, 4), np.uint8); still[5:35, 15:25] = [200, 50, 50, 255]
            still[20:23, 25:33] = [60, 160, 60, 255]  # arm with a green fist
            loose = still.copy(); loose[20:23, 25:33] = 0; loose[20:23, 30:36] = [60, 160, 60, 255]
            double = still.copy(); double[25:28, 25:33] = [60, 160, 60, 255]
            for n, im in (("s", still), ("l", loose), ("d", double)):
                pxw.save_u8(im, f"{d}/{n}.png")
            r = subprocess.run([sys.executable, str(PXW), "intact", f"{d}/s.png", f"{d}/l.png", f"{d}/d.png", f"{d}/s.png"],
                               capture_output=True, text=True)
            out = json.loads(r.stdout)
            self.assertFalse(out["ok"]); self.assertEqual(out["bad"], 2)
            self.assertIn("pieces", out["list"][0]["issues"][0])
            self.assertIn("doubled", out["list"][1]["issues"][0])


class TestItems(Base):
    """items: one sheet of separate things to a sprite each, whole, on one pixel grid and one palette."""

    KEY, INK = (100, 205, 105), (20, 16, 28)

    def things(self):
        """Six native-size things: a gem, a ring (a gap), a lone-pixel seed, a tall staff, a wand with a loose spark,
        a green board close to the key colour."""
        def new(h, w):
            return np.zeros((h, w, 4), np.uint8)
        gem = new(9, 9)
        gem[:] = [*self.INK, 255]
        gem[1:-1, 1:-1] = [200, 40, 60, 255]
        gem[2:4, 2:4] = [250, 170, 180, 255]
        ring = new(11, 11)
        ring[:] = [*self.INK, 255]
        ring[1:-1, 1:-1] = [235, 190, 60, 255]
        ring[3:-3, 3:-3] = [*self.INK, 255]
        ring[4:-4, 4:-4] = 0
        melon = new(8, 12)
        melon[:] = [*self.INK, 255]
        melon[1:-1, 1:-1] = [230, 70, 60, 255]
        melon[4, 6] = [*self.INK, 255]
        staff = new(19, 4)
        staff[:] = [*self.INK, 255]
        staff[1:-1, 1:-1] = [130, 80, 40, 255]
        wand = new(13, 8)
        wand[4:, :4] = [*self.INK, 255]
        wand[5:-1, 1:3] = [90, 110, 200, 255]
        wand[0:2, 6:8] = [250, 240, 120, 255]  # the spark, not connected
        board = new(10, 10)
        board[:] = [*self.INK, 255]
        board[1:-1, 1:-1] = [40, 170, 90, 255]
        return [gem, ring, melon, staff, wand, board]

    def boot(self):
        a = np.zeros((16, 18, 4), np.uint8)
        a[:, :6] = a[12:] = [*self.INK, 255]
        a[1:-1, 1:5] = a[13:-1, 1:-1] = [150, 90, 50, 255]
        return a

    def sheet(self, things, at=None, bg=None, cols=3, cell=20, scale=8, name="s.png"):
        """things on a flat sheet enlarged by scale; at = {index: (dy, dx)} moves one off its cell's centre."""
        rows = -(-len(things) // cols)
        a = np.full((rows * cell, cols * cell, 4), 255, np.uint8)
        a[..., :3] = bg or self.KEY
        for i, t in enumerate(things):
            if t is None:
                continue
            h, w = t.shape[:2]
            dy, dx = (at or {}).get(i, (0, 0))
            y, x = i // cols * cell + (cell - h) // 2 + dy, i % cols * cell + (cell - w) // 2 + dx
            y0, x0 = max(0, -y), max(0, -x)
            part = a[max(y, 0):y + h, max(x, 0):x + w]
            src = t[y0:y0 + part.shape[0], x0:x0 + part.shape[1]]
            part[src[..., 3] > 0] = src[src[..., 3] > 0]
        save(a.repeat(scale, 0).repeat(scale, 1), self.dir / name)

    def test_every_thing_comes_out_whole_and_unchanged(self):
        # the staff leans into the first row and the melon down, so no straight line separates the rows; the wand's
        # spark lies in the board's cell
        things = self.things()
        self.sheet(things, {3: (-3, 0), 2: (6, 0), 4: (0, 7)})
        names = "gem,ring,melon,staff,wand,board"
        code, res = self.run_pxw("items", "s.png", "o", "--sheet", "2x3", "--names", names)
        self.assertEqual((code, res["ok"], res["canvas"], res["scale"]), (0, True, [12, 19], [8.0, 8.0]), res)
        self.assertEqual([res[k] for k in ("missing", "cut_off", "off_grid", "joined", "several_pieces", "alike",
                                           "background_inside")], [[]] * 7)
        for n, t in zip(names.split(","), things):
            got = self.load(f"o/{n}.png")
            self.assertEqual(got.shape[:2], (19, 12))
            h, w = t.shape[:2]
            x = (12 - w) // 2
            self.assertTrue((got[19 - h:, x:x + w] == t).all(), n)  # the seed, the ring's gap and the spark included
            self.assertEqual((got[..., 3] > 0).sum(), (t[..., 3] > 0).sum(), n)
        self.assertEqual(self.load("o/_sheet.png").shape[:2], (38, 36))
        self.sheet([self.boot(), things[0]], {1: (-1, -7)}, cols=2)  # the gem reaches into the boot's box
        code, res = self.run_pxw("items", "s.png", "b", "--sheet", "1x2")
        self.assertEqual((code, res["canvas"]), (0, [18, 16]), res)
        self.assertTrue((self.load("b/01.png") == self.boot()).all())

    def test_the_gate_names_what_is_wrong(self):
        gem, ring, melon, staff, wand, board = things = self.things()
        cases = {"missing": ([gem, None, *things[2:]], None, ["02"]),
                 "cut_off": (things, {0: (0, -8)}, ["01"]),
                 "off_grid": (things, {3: (0, 9)}, ["04"])}
        for key, (ts, at, want) in cases.items():
            self.sheet(ts, at)
            code, res = self.run_pxw("items", "s.png", "o", "--sheet", "2x3")
            self.assertEqual((code, res["ok"], res[key]), (1, False, want), (key, res))
        bar = np.zeros((4, 26, 4), np.uint8)  # two things that touch: one piece over two cells
        bar[:] = [*self.INK, 255]
        self.sheet([None, None, *things[2:]])
        a = self.load("s.png")
        a[8 * 8:12 * 8, 7 * 8:33 * 8] = [*self.INK, 255]
        save(a, self.dir / "s.png")
        code, res = self.run_pxw("items", "s.png", "o", "--sheet", "2x3")
        self.assertEqual((code, len(res["joined"])), (1, 1), res)
        self.sheet(things)
        code, res = self.run_pxw("items", "s.png", "o2", "--sheet", "2x3", "--size", "12x12")
        self.assertEqual((code, res["too_big"]), (1, ["04", "05"]), res)
        self.assertFalse((self.dir / "o2" / "04.png").exists())

    def test_what_is_left_to_the_eye(self):
        gem, ring, melon, staff, wand, board = self.things()
        boot = self.boot()
        blue = boot.copy()
        blue[(blue[..., :3] == (150, 90, 50)).all(-1), :3] = (40, 60, 200)
        pair = np.zeros((8, 13, 4), np.uint8)
        pair[:, :6] = pair[:, 7:] = [*self.INK, 255]
        self.sheet([boot, boot[:, ::-1], blue, pair, melon, staff])
        code, res = self.run_pxw("items", "s.png", "o", "--sheet", "2x3")
        self.assertEqual((code, res["alike"], res["several_pieces"]), (0, [["01", "02"]], ["04"]), res)
        # on white a gap and an egg look the same: kept and named, cut only when told to
        self.sheet([gem, ring, melon, staff, board, blue], bg=(255, 255, 255))
        code, res = self.run_pxw("items", "s.png", "o", "--sheet", "2x3")
        self.assertEqual((code, res["background_inside"], res["gaps_cleared"]), (0, ["02"], 0), res)
        code, res = self.run_pxw("items", "s.png", "o", "--sheet", "2x3", "--holes", "1")
        self.assertEqual((code, res["background_inside"], res["gaps_cleared"]), (0, [], 9), res)

    def test_the_key_colour_goes_from_the_edge(self):
        gem = self.things()[0]
        soft = np.zeros((11, 11, 4), np.uint8)
        soft[1:-1, 1:-1] = gem
        soft[0, 2:9] = [*(np.array(self.KEY) // 2 + np.array(self.INK) // 2).tolist(), 255]
        self.sheet([soft] * 6)
        code, res = self.run_pxw("items", "s.png", "o", "--sheet", "2x3")
        self.assertEqual((code, res["canvas"]), (0, [9, 9]), res)
        code, res = self.run_pxw("items", "s.png", "o", "--sheet", "2x3", "--fringe", "0")
        self.assertEqual((code, res["canvas"]), (0, [9, 10]), res)

    def test_wrong_options_are_usage_errors(self):
        self.sheet(self.things())
        for extra in (["--sheet", "2by3"], ["--sheet", "0x3"], ["--sheet", "2x3", "--names", "a,b"],
                      ["--sheet", "2x3", "--names", "a,A,b,c,d,e"], ["--sheet", "2x3", "--names", "a,../b,c,d,e,f"],
                      ["--sheet", "2x3", "--names", "_sheet,b,c,d,e,f"], ["--sheet", "2x3", "--size", "12"]):
            code, res = self.run_pxw("items", "s.png", "o", *extra)
            self.assertEqual((code, res["ok"]), (2, False), (extra, res))


def on_board(art, light, dark, cell=6, zoom=1):
    """art enlarged, over a painted transparency checkerboard whose cells do not follow the art's grid."""
    big = np.repeat(np.repeat(art, zoom, 0), zoom, 1)
    yy, xx = np.mgrid[0:big.shape[0], 0:big.shape[1]]
    board = np.where((yy // cell + xx // cell) % 2, light, dark)
    o = big.copy()
    o[big[..., 3] == 0] = 255
    o[..., :3] = np.where(big[..., 3:] > 0, big[..., :3], board[..., None])
    return o, big[..., 3] > 0


class TestPaintedChecker(Base):
    def figure(self):
        a = np.zeros((48, 48, 4), np.uint8)
        a[8:40, 12:36] = (24, 20, 30, 255)  # outline
        a[10:38, 14:34] = (178, 60, 52, 255)
        a[12:20, 16:32] = (178, 178, 178, 255)  # grey armour, a tone between the board's two greys
        a[26:34, 20:28] = 0  # a gap that shows the board
        a[25, 19:29] = a[34, 19:29] = a[25:35, 19] = a[25:35, 28] = (24, 20, 30, 255)
        return a

    def test_both_greys_go_and_the_subject_stays(self):
        a = self.figure()
        for light, dark in ((255, 204), (255, 191), (204, 153), (153, 102), (51, 34)):
            for zoom, cell in ((1, 6), (6, 23)):
                img, true = on_board(a, light, dark, cell, zoom)
                b, info = pxw.remove_background(img, holes=12)
                self.assertTrue(np.array_equal(b[..., 3] > 0, true), (light, dark, zoom))
                self.assertEqual(len(info["checkerboard"]), 2)
        img, true = on_board(a, 255, 153)
        with unittest.mock.patch.object(pxw, "painted_checker", return_value=None):  # the fault: one grey stays behind
            left = pxw.remove_background(img, holes=12)[0][..., 3] > 0
        self.assertGreater((left & ~true).mean(), 0.2)

    def test_blurred_and_compressed_board(self):
        img, true = on_board(self.figure(), 255, 191, 23, 6)
        buf = io.BytesIO()
        Image.fromarray(img).convert("RGB").filter(ImageFilter.GaussianBlur(1)).save(buf, "JPEG", quality=80)
        b, info = pxw.remove_background(np.array(Image.open(buf).convert("RGBA")), holes=100)
        got = b[..., 3] > 0
        self.assertIn("checkerboard", info)
        self.assertGreater((got & true).sum() / (got | true).sum(), 0.93)

    def test_other_grey_borders_keep_the_plain_cut(self):
        a = self.figure()
        flat, _ = on_board(a, 250, 250)
        faint, _ = on_board(a, 250, 243)
        chess, _ = on_board(a, 250, 20)
        ramp, _ = on_board(a, 250, 250)
        ramp[ramp[..., 0] == 250, :3] = 0
        ramp[..., :3] = np.maximum(ramp[..., :3], np.linspace(120, 250, 48).astype(np.uint8)[None, :, None])
        coloured, _ = on_board(a, 250, 180)
        coloured[..., 2] //= 2
        clear = a.copy()
        for name, img in (("flat", flat), ("faint", faint), ("chess", chess), ("ramp", ramp), ("coloured", coloured),
                          ("clear", clear)):
            self.assertIsNone(pxw.painted_checker(img), name)
            self.assertNotIn("checkerboard", pxw.remove_background(img)[1], name)


class TestMaterials(Base):
    """normals --materials: what glows, shines or stays matt, by colour, as maps an engine reads."""

    def lamp(self):
        a = np.zeros((20, 40, 4), np.uint8)
        for x in (0, 20):  # two cells of a sheet
            a[2:18, x + 4:x + 16] = [90, 96, 110, 255]
            a[4:9, x + 7:x + 13] = [255, 226, 138, 255]
            a[14:16, x + 6:x + 14] = [255, 226, 138, 255]  # a brass plate in the lamp's colour
            a[10:12, x + 4:x + 16] = [170, 178, 190, 255]
        save(a, self.dir / "lamp.png")
        return a

    def run_maps(self, mats, *args):
        (self.dir / "m.json").write_text(json.dumps(mats), encoding="utf-8")
        return self.run_pxw("normals", "lamp.png", "out", "--frame-size", "20x20", "--materials", "m.json", *args)

    def test_maps_hold_each_materials_values(self):
        a = self.lamp()
        code, res = self.run_maps({"lamp": {"colours": ["ffe28a"], "glow": 1, "box": [5, 3, 10, 8]},
                                   "steel": {"colours": ["aab2be"], "rough": 0.2, "metal": 1}}, "--relit", "--zoom", 1)
        self.assertEqual((code, res["in_two_materials_px"]), (0, 0), res)
        m, e, op = self.load("out/lamp_m.png"), self.load("out/lamp_e.png"), a[..., 3] > 0
        lit = np.zeros((20, 40), bool)
        for x in (0, 20):  # the box counts in every cell and leaves the plate out
            lit[4:9, x + 7:x + 13] = True
        steel = (a[..., :3] == [170, 178, 190]).all(-1)
        for where, want in ((lit, [255, 255, 0]), (steel, [0, 51, 255]), (op & ~lit & ~steel, [0, 255, 0])):
            self.assertTrue((m[where][:, :3] == want).all(), want)
        self.assertTrue((m[..., 3] == a[..., 3]).all())
        self.assertTrue((e[lit] == a[lit]).all() and not e[~lit].any())
        self.assertEqual((res["materials"]["lamp"]["px"], res["materials"]["lamp"]["areas"]), (60, [[7, 4, 6, 5], [27, 4, 6, 5]]))
        self.assertEqual(res["no_material_px"], int((op & ~lit & ~steel).sum()))
        dark = self.load("out/lamp_dark.png")  # sprite | night | night with the materials
        self.assertTrue((dark[:, 80:][lit] == a[lit]).all())
        self.assertLess(int(dark[:, 40:80][lit][:, :3].max()), 160)
        shiny, matt = (dark[:, x:x + 40][steel][:, :3].astype(int) for x in (80, 40))
        self.assertTrue((shiny >= matt).all())
        self.assertGreater(shiny.max(), 1.2 * matt.max())  # a highlight, not a brighter plate
        rest = op & ~lit & ~steel
        self.assertTrue((dark[:, 80:][rest] == dark[:, 40:80][rest]).all())

    def test_the_normal_map_stays_as_it_was(self):
        self.lamp()
        self.run_pxw("normals", "lamp.png", "plain", "--frame-size", "20x20")
        self.run_maps({"lamp": {"colours": ["ffe28a"], "glow": 1}})
        self.assertEqual((self.dir / "plain/lamp_n.png").read_bytes(), (self.dir / "out/lamp_n.png").read_bytes())
        self.assertFalse((self.dir / "plain/lamp_m.png").exists())

    def test_faults_in_the_file_are_named(self):
        self.lamp()
        code, res = self.run_maps({"lamp": {"colours": ["ffe28b"], "glow": 1}})  # one digit off
        self.assertEqual((code, res["materials"]["lamp"]["absent"]), (1, ["ffe28b"]), res)
        code, res = self.run_maps({"lamp": {"colours": ["ffe28a"], "glow": 1}, "brass": {"colours": ["ffe28a"], "metal": 1}})
        self.assertEqual((code, res["in_two_materials_px"]), (1, 2 * (30 + 16)), res)
        for bad in ({"lamp": {"colours": ["ffe28a"], "glow": 2}}, {"lamp": {"colours": ["ffe28a"], "glwo": 1}},
                    {"lamp": {"glow": 1}}, {"lamp": {"colours": ["ffe28a"], "box": [1, 2]}}, {}):
            self.assertEqual(self.run_maps(bad)[0], 1, bad)


class TestHexTile(Base):
    """hextile: the outline covers the plane once, and the texture goes on across all three pairs of sides."""

    @staticmethod
    def planks(high, n=64, seed=3):
        """Boards with joints: any join that is not chosen shows."""
        rng, a = np.random.default_rng(seed), np.full((n, n, 4), 255, np.uint8)
        for j in range(0, n, high):
            a[j:j + high, :, :3] = np.array((150, 104, 62)) + int(rng.integers(-22, 22))
            a[j + high - 1:j + high, :, :3] = (70, 44, 34)
            for x in rng.integers(0, n, 3):
                a[j:j + high, x, :3] = (70, 44, 34)
        return a

    def test_the_outline_covers_the_plane_once(self):
        for w, h in ((32, 32), (28, 32), (34, 36), (18, 20), (8, 8), (64, 72)):
            m = pxw.hex_mask(w, h)
            self.assertEqual(int(m.sum()), w * h * 3 // 4)
            t = np.zeros((h, w, 4), np.uint8)
            t[m] = 255
            times = pxw.hex_lay(t, 5, 6)[2]
            self.assertTrue((times[h:-h, w:-w] == 1).all(), (w, h))
        rows = pxw.hex_mask(32, 32).sum(1)
        self.assertEqual(rows[:9].tolist(), [2, 6, 10, 14, 18, 22, 26, 30, 32])  # clean 2:1 sides

    def test_a_texture_goes_on_across_every_side(self):
        pebbles = TestTileFamily.pebbles(80)
        for a, args, size in ((self.planks(8), (), (32, 32)), (self.planks(8), ("--flat",), (32, 32)),
                              (pebbles, ("--size", "48x56"), (48, 56)), (pebbles, ("--flat", "--size", "56x48"), (56, 48))):
            save(a, self.dir / "p.png")
            colours = set(map(tuple, a.reshape(-1, 4)[:, :3].tolist()))
            code, res = self.run_pxw("hextile", "p.png", "h.png", "--map", "m.png", *args)
            self.assertEqual((code, res["size"], res["missing_px"], res["extra_px"], res["seams"]), (0, list(size), 0, 0, []), res)
            t = self.load("h.png")
            self.assertEqual(t.shape[:2], size[::-1])
            self.assertLessEqual(set(map(tuple, t[t[..., 3] > 0][:, :3].tolist())), colours)
            check = ["hextile", "h.png", "--check"] + (["--flat"] if "--flat" in args else [])
            self.assertEqual(self.run_pxw(*check)[0], 0)
            (dx, dy), (ex, ey) = res["next_tile"]  # laid at the steps it names, the tile fills the map without a hole
            m = t[..., 3] > 0
            times = np.zeros((size[1] * 5, size[0] * 5), int)
            for i in range(-6, 12):
                for j in range(-6, 12):
                    x, y = i * dx + j * ex, i * dy + j * ey
                    if 0 <= x <= size[0] * 4 and 0 <= y <= size[1] * 4:
                        times[y:y + size[1], x:x + size[0]] += m
            self.assertTrue((times[size[1] * 2:size[1] * 3, size[0] * 2:size[0] * 3] == 1).all(), args)

    def test_the_check_names_a_seam_and_a_wrong_outline(self):
        save(self.planks(7), self.dir / "p.png")  # 7 px boards cannot repeat every 24 px, whatever the join
        code, res = self.run_pxw("hextile", "p.png", "h.png")
        self.assertEqual((code, res["seams"]), (0, ["down_right"]), res)  # written, and said
        a = self.planks(7)[:32, :32].copy()
        a[~pxw.hex_mask(32, 32)] = 0
        save(a, self.dir / "cut.png")  # cut straight out of the texture
        code, res = self.run_pxw("hextile", "cut.png", "--check")
        self.assertEqual(code, 1)
        self.assertTrue(res["seams"], res)
        a[16, 0] = 0
        a[0, 0] = 255
        save(a, self.dir / "cut.png")
        res = self.run_pxw("hextile", "cut.png", "--check")[1]
        self.assertEqual((res["missing_px"], res["extra_px"]), (1, 1))

    def test_usage_errors(self):
        save(self.planks(8), self.dir / "p.png")
        for args in ((), ("h.png", "--size", "31x32"), ("h.png", "--size", "32x30"), ("h.png", "--flat", "--size", "30x32"),
                     ("h.png", "--band", 40), ("h.png", "--size", "big")):
            self.assertEqual(self.run_pxw("hextile", "p.png", *args)[0], 2, args)
        save(self.sprite, self.dir / "s.png")
        self.assertEqual(self.run_pxw("hextile", "s.png", "h.png")[0], 1)


class TestUIKit(Base):
    """uikit: one template of named rectangles cuts every sheet of the same layout."""
    PARTS = {"panel": [4, 4, 40, 30], "button.normal": [50, 4, 30, 12], "button.hover": [50, 20, 30, 12], "icon-gem": [4, 40, 14, 14]}

    def sheet(self, colour=(120, 90, 60), grow=0):
        a = np.zeros((60, 90, 4), np.uint8)
        for i, (x, y, w, h) in enumerate(self.PARTS.values()):
            a[y:y + h, x:x + w] = (30, 24, 40, 255)
            a[y + 2:y + h - 2, x + 2:x + w - 2] = (*[min(255, c + 30 * i) for c in colour], 255)
        if grow:
            a[20:32, 80:80 + grow] = (30, 24, 40, 255)  # the hover state stands over its rectangle on the right
        return a

    def cut(self, a, *args, parts=None, size=(90, 60)):
        save(a, self.dir / "s.png")
        (self.dir / "t.json").write_text(json.dumps(dict(size=size, parts=parts or self.PARTS)))
        code, res = self.run_pxw("uikit", "s.png", "t.json", "kit", *args)
        return code, res

    def test_every_part_is_cut_whole_and_a_new_sheet_is_a_new_skin(self):
        for colour in ((120, 90, 60), (40, 90, 160)):
            a = self.sheet(colour)
            code, res = self.cut(a, "--view", "v.png")
            self.assertEqual((code, res["parts"], res["over"]), (0, 4, {}), res)
            for n, (x, y, w, h) in self.PARTS.items():
                self.assertTrue((self.load(f"kit/{n}.png") == a[y:y + h, x:x + w]).all(), n)
            kit = json.loads((self.dir / "kit" / "kit.json").read_text())["parts"]
            self.assertEqual(kit["panel"]["margins"], [2, 2, 2, 2])
            self.assertEqual(kit["button.hover"]["rect"], self.PARTS["button.hover"])

    def test_states_share_a_canvas_when_one_stands_over(self):
        a = self.sheet(grow=2)
        code, res = self.cut(a)
        self.assertEqual((code, res["over"]), (0, {"button.hover": [0, 0, 2, 0]}), res)
        n, h = self.load("kit/button.normal.png"), self.load("kit/button.hover.png")
        self.assertEqual((n.shape, h.shape), ((12, 32, 4), (12, 32, 4)))  # a plain cut would slice two columns off
        self.assertTrue((h == a[20:32, 50:82]).all())
        a[18:34, 48:82] = (30, 24, 40, 255)  # two px over on every side: four wider and higher, and still the same button
        code, res = self.cut(a)
        self.assertEqual((code, res["uneven_states"], res["over"]), (0, {}, {"button.hover": [2, 2, 2, 2]}), res)
        self.assertEqual(json.loads((self.dir / "kit" / "kit.json").read_text())["parts"]["button.normal"]["at"], [-2, -2])
        a = self.sheet(grow=2)
        self.assertEqual(self.cut(a, "--reach", 1)[1]["too_far"], {"button.hover": [0, 0, 2, 0]})

    def test_faults_are_named(self):
        a = self.sheet()
        a[40:54, 4:18] = 0
        code, res = self.cut(a)
        self.assertEqual((code, res["empty"]), (1, ["icon-gem"]), res)
        a = self.sheet()
        a[8:12, 44:50] = 255  # a bar joins the panel to the button
        self.assertEqual(self.cut(a)[1]["joined"], [["button.normal", "panel"]])
        a = self.sheet()
        a[45:50, 60:65] = 255  # belongs to nothing
        self.assertEqual(self.cut(a)[1]["loose"], [dict(at=[60, 45, 5, 5], px=25)])
        a = self.sheet()
        a[20:32, 74:80] = 0  # the hover state is six px shorter
        code, res = self.cut(a)
        self.assertEqual((code, list(res["uneven_states"])), (1, ["button"]), res)
        a = self.sheet()
        a[20:32, 50:80] = a[4:16, 50:80]
        code, res = self.cut(a)
        self.assertEqual((code, res["states_look_alike"]), (0, [["button.normal", "button.hover"]]), res)

    def test_scale_margins_and_a_proposed_template(self):
        a = self.sheet()
        code, res = self.cut(np.repeat(np.repeat(a, 3, 0), 3, 1))
        self.assertEqual((code, res["scale"], self.load("kit/panel.png").shape), (0, 3, (90, 120, 4)), res)
        self.assertEqual(self.cut(a, size=(80, 60))[0], 1)
        a[10, 20, :3] = 255
        code, res = self.cut(a, parts=dict(self.PARTS, panel=dict(rect=[4, 4, 40, 30], margins=[2, 2, 2, 2])))
        self.assertEqual((code, res["will_smear"]), (0, {"panel": dict(columns=1, rows=1)}), res)
        code, res = self.run_pxw("uikit", "s.png", "--propose", "p.json")
        self.assertEqual((code, list(res["parts"].values())), (0, [[4, 4, 40, 30], [50, 4, 30, 12], [50, 20, 30, 12], [4, 40, 14, 14]]))
        self.assertEqual(self.run_pxw("uikit", "s.png", "p.json", "k2")[0], 0)

    def test_a_wrong_template_is_a_usage_error(self):
        for parts in ({"a": [0, 0, 100, 10]}, {"a": [0, 0, 9, 9], "b": [5, 5, 9, 9]}, {"../a": [0, 0, 9, 9]}, {"a": [1, 2]},
                      {"a": dict(rect=[0, 0, 9, 9], margins=[5, 0, 5, 0])}, {"a.b.c": [0, 0, 9, 9]}):
            self.assertEqual(self.cut(self.sheet(), parts=parts)[0], 2, parts)
        self.assertEqual(self.run_pxw("uikit", "s.png")[0], 2)
        self.assertEqual(self.run_pxw("uikit", "s.png", "none.json", "k")[0], 2)
        save(np.full((60, 90, 4), 255, np.uint8), self.dir / "full.png")
        self.assertEqual(self.run_pxw("uikit", "full.png", "t.json", "k")[0], 1)


class TestHalo(Base):
    """halo: the old background left as a blend in the edge of a cut-out, found without being told the colour."""

    @staticmethod
    def cut(bg):
        """A round shaded gem with no outline; its edge ring is a blend with bg, as a soft render cut by alpha leaves."""
        yy, xx = np.mgrid[0:32, 0:32]
        d = np.hypot(yy - 15.5, xx - 15.5)
        a = np.zeros((32, 32, 4), np.uint8)
        for r, c in ((13, (150, 40, 60)), (10, (190, 60, 80)), (5, (225, 110, 120))):
            a[d <= r] = [*c, 255]
        if bg is not None:
            ring = (d <= 13) & pxw._grow(d > 13)
            a[ring, :3] = (0.5 * np.array((138, 52, 60)) + 0.5 * np.array(bg)).astype(np.uint8)  # shaded, so not
            # the exact mix of its neighbour
        return a

    def test_names_the_colour_and_leaves_clean_sprites_alone(self):
        for name, img in (("gem", self.cut(None)), ("potion", self.sprite)):
            save(img, self.dir / "c.png")
            code, res = self.run_pxw("halo", "c.png", "--fix", "f.png")
            self.assertEqual((code, res["halo"], res["halo_px"]), (0, None, 0), (name, res))
            self.assertTrue((self.load("f.png") == img).all())
        for name, c in pxw.HALO_COLOURS.items():
            save(self.cut(c), self.dir / "h.png")
            code, res = self.run_pxw("halo", "h.png")
            self.assertEqual((code, res["halo"]), (1, name), res)

    def test_fix_removes_the_ring_only_and_view_marks_it(self):
        a = self.cut((255, 255, 255))
        save(a, self.dir / "h.png")
        code, res = self.run_pxw("halo", "h.png", "--fix", "f.png", "--view", "v.png")
        self.assertEqual(code, 0, res)
        ring = (a[..., 3] > 0) & (a[..., :3] != self.cut(None)[..., :3]).any(-1)
        gone = (a[..., 3] > 0) & (self.load("f.png")[..., 3] == 0)
        self.assertFalse((gone & ~ring).any())
        self.assertGreater(gone.sum(), 0.95 * ring.sum())
        self.assertLess(res["share_after"], pxw.HALO_SHARE)
        self.assertTrue(res["ok"])
        yy, xx = np.mgrid[0:32, 0:32]
        d = np.hypot(yy - 15.5, xx - 15.5)
        thick = self.cut(None)
        thick[(d <= 13) & (d > 11.8), :3] = (202, 146, 156)  # in places two pixels thick: one pass leaves the inner one
        save(thick, self.dir / "t.png")
        code, res = self.run_pxw("halo", "t.png", "--fix", "f.png")
        self.assertEqual((code, res["ok"]), (1, False), res)
        self.assertGreaterEqual(res["share_after"], pxw.HALO_SHARE)
        v = self.load("v.png")
        self.assertEqual(v.shape[:2], (32 * 8, 32 * 4 * 8))
        self.assertEqual([v[0, x, :3].tolist() for x in (0, 256, 512)], [[0, 0, 0], [255, 255, 255], [255, 0, 255]])
        self.assertEqual(int((v[..., :3] == (255, 220, 0)).all(-1).sum()), res["halo_px"] * 64)

    def test_an_even_rim_two_pixels_wide(self):
        """Both outer pixels are the same blend, so the edge pixel never looked like a mix with the one inside it."""
        yy, xx = np.mgrid[0:32, 0:32]
        op = np.hypot(yy - 15.5, xx - 15.5) <= 13
        inner = op & ~pxw._grow(~op)
        rim = op & ~(inner & ~pxw._grow(~inner))
        for bg, name in (((255, 255, 255), "white"), ((0, 255, 0), "green")):
            a = self.cut(None)
            a[rim, :3] = (0.5 * np.array((150, 40, 60)) + 0.5 * np.array(bg)).astype(np.uint8)
            save(a, self.dir / "w.png")
            code, res = self.run_pxw("halo", "w.png", "--fix", "f.png")
            self.assertEqual((code, res["halo"], res["rim_px"]), (0, name, 2), res)
            left = self.load("f.png")[..., 3] > 0
            self.assertLess((left & rim).sum(), 0.05 * rim.sum(), res)
            self.assertTrue((left | ~op | rim).all())  # nothing but the rim goes

    def test_known_colour_and_errors(self):
        save(self.cut((90, 200, 230)), self.dir / "h.png")  # sky: not in the list
        self.assertEqual(self.run_pxw("halo", "h.png", "--colour", "90,200,230")[0], 1)
        self.assertEqual(self.run_pxw("halo", "h.png", "--colour", "sky")[0], 2)
        save(np.full((16, 16, 4), 255, np.uint8), self.dir / "o.png")
        code, res = self.run_pxw("halo", "o.png")
        self.assertEqual(code, 1)
        self.assertIn("no cut-out edge", res["error"])


class TestMotion(Base):
    """motion: which pixels of a strip change, how often, and boxes that must stay still."""

    def strip(self):
        """8 frames of 24x24: a body, an arm of 2x6 px that sways 1 px every second frame, one pixel that pops once."""
        fr = []
        for i in range(8):
            f = np.zeros((24, 24, 4), np.uint8)
            f[6:22, 8:16] = RED + [255]
            x = 17 + i % 2
            f[8:14, x:x + 2] = CORK + [255]
            if i == 3:
                f[20, 9] = PINK + [255]
            fr.append(f)
        return np.concatenate(fr, 1)

    def test_regions_strays_and_still_boxes(self):
        save(self.strip(), self.dir / "s.png")
        code, res = self.run_pxw("motion", "s.png", "heat.png")
        self.assertEqual((code, res["frames"], res["steps"]), (0, 8, 8), res)
        self.assertEqual(res["regions"], [dict(box=[17, 8, 18, 14], px=6, steps=8), dict(box=[19, 8, 20, 14], px=6, steps=8)])
        self.assertEqual(res["strays"], [dict(box=[9, 20, 10, 21], px=1, steps=2)])
        self.assertEqual(self.run_pxw("motion", "s.png", "--once")[1]["steps"], 7)
        self.assertEqual(self.run_pxw("motion", "s.png", "--still", "8,6,16,20")[0], 0)
        code, res = self.run_pxw("motion", "s.png", "--still", "8,6,16,20", "--still", "8,18,16,22")
        self.assertEqual((code, [b["moved_px"] for b in res["still"]]), (1, [0, 1]))
        self.assertEqual(self.run_pxw("motion", "s.png", "--still", "8,6,99,20")[0], 2)
        pic = self.load("heat.png")
        z = 384 // 24
        self.assertEqual(pic.shape[:2], (24 * z, 48 * z))
        at = lambda x, y: pic[y * z, (24 + x) * z, :3].astype(int)
        self.assertGreater(at(17, 9)[0] - at(17, 9)[2], 200)    # every step: red
        self.assertGreater(at(9, 20)[2], at(9, 20)[0])          # twice in eight: towards blue
        self.assertEqual(len(set(at(12, 10).tolist())), 1)      # still: grey

    def test_a_still_strip_and_hidden_colours_do_not_move(self):
        f = np.concatenate([self.sprite] * 4, 1)
        f[0, 16, :3] = RED  # colour under a see-through pixel: nobody sees it change
        self.assertEqual(f[0, 16, 3], 0)
        save(f, self.dir / "s.png")
        code, res = self.run_pxw("motion", "s.png")
        self.assertEqual((code, res["regions"], res["strays"], res["still_steps"]), (0, [], [], 4), res)



class RenderSheet(unittest.TestCase):
    """rendersheet on renders drawn here: a green hull with a red stripe and a thin grey rod, turned to four facings."""
    K, W, H = 8, 24, 24
    PARTS = {"hull": [255, 0, 0], "rod": [0, 255, 0], "stripe": [0, 0, 255]}
    HULL, ROD, STRIPE = (105, 118, 80), (112, 116, 124), (200, 50, 40)

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="pxwtest_rs_"))
        self.src, self.dst = self.tmp / "renders", self.tmp / "out"
        self.src.mkdir()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def draw(self, turn, colour=True):
        k = self.K
        im = Image.new("RGBA", (self.W * k, self.H * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = {"hull": self.HULL, "rod": self.ROD, "stripe": self.STRIPE} if colour else {n: tuple(v) for n, v in self.PARTS.items()}
        d.rectangle([6 * k, 8 * k, 18 * k - 1, 20 * k - 1], fill=c["hull"])
        if colour:  # shading, so the palette has something to reduce
            for x in range(6 * k, 18 * k):
                f = 0.75 + 0.5 * (x - 6 * k) / (12 * k)
                d.line([x, 8 * k, x, 20 * k - 1], fill=tuple(int(v * f) for v in self.HULL))
        sx = 7 + 2 * turn
        d.rectangle([sx * k, 12 * k, (sx + 2) * k - 1, 18 * k - 1], fill=c["stripe"])
        d.rectangle([12 * k + 2, 2 * k, 12 * k + 4, 12 * k - 1], fill=c["rod"])  # 3 of 8 px wide: under half a cell
        return im

    def build(self, frames=1, shadow=True, **over):
        names = ["N", "E", "S", "W"]
        for i, n in enumerate(names):
            for f in range(frames):
                self.draw((i + f) % 5).save(self.src / f"beauty_{n}_{f:03d}.png")
                self.draw((i + f) % 5, False).save(self.src / f"id_{n}_{f:03d}.png")
                if shadow:
                    s = Image.new("RGBA", (30 * self.K, 16 * self.K), (0, 0, 0, 0))
                    ImageDraw.Draw(s).rectangle([4 * self.K, 4 * self.K, 20 * self.K - 1, 12 * self.K - 1], fill=(0, 0, 0, 255))
                    ImageDraw.Draw(s).rectangle([26 * self.K, 2 * self.K, 27 * self.K - 1, 3 * self.K - 1], fill=(0, 0, 0, 255))
                    s.save(self.src / f"shadow_{n}_{f:03d}.png")
        meta = {"passes": ["beauty", "id"] + ["shadow"] * shadow, "canvas_px": [self.W, self.H], "render_scale": self.K,
                "pivot_px": [12, 14], "directions": [{"name": n, "facing_deg": 90 * i} for i, n in enumerate(names)],
                "frames": frames, "parts": self.PARTS, "shadow": {"canvas_px": [30, 16], "pivot_px": [12, 8]}}
        meta.update(over)
        (self.src / "directions.json").write_text(json.dumps(meta), encoding="utf-8")

    def go(self, *extra):
        r = subprocess.run([sys.executable, str(PXW), "rendersheet", str(self.src), str(self.dst), *extra], capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)

    def cell(self, i, j=0, name="sprite", w=None, h=None):
        w, h = w or self.W, h or self.H
        return pxw.load_u8(self.dst / f"{name}.png")[j * h:(j + 1) * h, i * w:(i + 1) * w]

    def test_one_grid_palette_and_pivot_for_all_facings(self):
        self.build()
        code, res = self.go("--colours", "6", "--keep", "rod")
        self.assertEqual((code, res["ok"], res["warnings"]), (0, True, []), res)
        sheet = pxw.load_u8(self.dst / "sprite.png")
        self.assertEqual(sheet.shape[:2], (self.H, self.W * 4))
        self.assertLessEqual(len(pxw.opaque_colours(sheet)), 6)
        for i in range(4):  # the hull stands still on the grid while the stripe turns
            c = self.cell(i)
            self.assertTrue((c[8:20, 6:18, 3] == 255).all() and not c[:, :6, 3].any())
            r, g, _ = c[14, 7 + 2 * i, :3].astype(int)
            self.assertGreater(r - g, 80)
        info = json.loads((self.dst / "sprite.json").read_text())
        self.assertEqual((info["pivot_px"], info["cells"]["S_000"]), ([12, 14], {"x": 48, "y": 0}))

    def test_a_thin_part_survives_whole_and_in_its_own_hue_only_when_kept(self):
        self.build()
        _, res = self.go("--colours", "6")
        self.assertFalse(self.cell(0)[2:8, 12, 3].any(), "3 of 8 px is under the coverage")
        code, res = self.go("--colours", "6", "--keep", "rod")
        rod = self.cell(0)[2:12, 12]
        self.assertTrue((rod[:, 3] == 255).all())
        self.assertTrue((rod[:, 2].astype(int) >= rod[:, 1]).all(), "grey, not hull green: %s" % rod.tolist())

    def test_a_palette_without_a_colour_for_a_part_is_reported(self):
        self.build()
        pal = self.tmp / "p.hex"
        pal.write_text("5a6644\n697650\n84945f\n", encoding="utf-8")
        code, res = self.go("--palette", str(pal), "--keep", "rod")
        self.assertIn("stripe", " ".join(res["warnings"]))
        self.assertNotIn("hull", " ".join(res["warnings"]))

    def test_shadow_and_tint_sheets(self):
        self.build()
        _, res = self.go("--tint", "stripe", "--shadow-alpha", "90")
        s = self.cell(1, name="sprite_shadow", w=30, h=16)
        self.assertEqual(set(np.unique(s[..., 3])), {0, 90})
        self.assertEqual(s[2, 26, 3], 0, "a one-pixel island of shadow goes")
        self.assertTrue((s[4:12, 4:20, 3] == 90).all())
        t = self.cell(2, name="sprite_tint")
        self.assertEqual(int((t[..., 3] > 0).sum()), 12)
        self.assertEqual(t[14, 11].tolist(), [255, 255, 255, 255])

    def test_frames_make_one_row_per_facing(self):
        self.build(frames=3)
        _, res = self.go()
        self.assertEqual(pxw.load_u8(self.dst / "sprite.png").shape[:2], (self.H * 4, self.W * 3))
        info = json.loads((self.dst / "sprite.json").read_text())
        self.assertEqual(info["cells"]["E_002"], {"x": 48, "y": 24})

    def test_a_cut_body_fails_and_a_still_model_warns(self):
        self.build(shadow=False)
        for n in "NESW":
            self.draw(0).save(self.src / f"beauty_{n}_000.png")
            self.draw(0, False).save(self.src / f"id_{n}_000.png")
        code, res = self.go()
        self.assertEqual((code, len(res["warnings"])), (0, 1), res)
        im = self.draw(0)
        ImageDraw.Draw(im).rectangle([0, 80, 60, 120], fill=self.HULL)
        im.save(self.src / "beauty_E_000.png")
        code, res = self.go()
        self.assertEqual((code, res["at_canvas_edge"]), (1, ["E_000"]))

    def test_missing_files_and_unknown_parts_are_named(self):
        self.build()
        code, res = self.go("--keep", "mast")
        self.assertEqual(code, 1)
        self.assertIn("mast", res["error"])
        (self.src / "beauty_S_000.png").unlink()
        code, res = self.go()
        self.assertEqual((code, "beauty_S_000.png" in res["error"]), (1, True))
        code, res = self.go("--name", "x") if (self.src / "directions.json").unlink() is None else (0, {})
        self.assertEqual((code, "directions.json" in res["error"]), (1, True))


if __name__ == "__main__":
    unittest.main()
