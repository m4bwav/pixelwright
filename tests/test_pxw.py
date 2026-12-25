# Provenance: harvested from https://www.slynyrd.com/pixelblog-catalogue (items slynyrd-color-light, slynyrd-projection, slynyrd-scene-studies, slynyrd-tiles-env, slynyrd-animation, slynyrd-sprites-scale), methods written fresh
# harvestwright: pixelart-neon-rain local private folder - 2026-12-18 (TestNeonRain; written fresh)
# harvestwright: pixelart-rapids, pixelart-stipple, pixelart-reflection-shimmer, pixelart-scan-glint, pixelart-smoke-billow, pixelart-wind-sway, pixelart-block-wipe, pixelart-lightning, pixelart-dissolve, pixelart-relight, pixelart-bokeh, pixelart-snow-wobble, pixelart-glitch-split local private folder - 2026-12-17 (TestWallpaperMotion, TestWobbleSplit; written fresh)
# harvestwright: sadfacerl-rain https://www.deviantart.com/sadfacerl/art/Animation-Tutorial---Rain-794696393 blog - 2026-12-05 (TestRain / Weather; written fresh)
# harvestwright: 1yko42b https://www.reddit.com/r/PixelArt/comments/1yko42b/time_on_pause/ post - 2026-12-14 (TestSnow; written fresh)
"""Offline tests for pxw.py's animation commands (the old sw.py). Fixtures are drawn in code; nothing is
# harvestwright: gh-spritekiln https://github.com/LucasJRamos/spritekiln tier - 2026-12-04 (LegibleTest; MIT, clean room)
# harvestwright: d12-praxinoscope https://github.com/DozenTwelve/Praxinoscope tier - 2026-12-01 (atlas test)
# harvestwright: beanfx https://github.com/baenv/beanfx post - 2026-12-02 (fxcheck wisps/hold/centre tests)
# harvestwright: patchgg-pixelfx https://github.com/patch-gg/pixelfx tier - 2026-12-02 (light layer, fxcheck tests)
# harvestwright: pxo-aseprite-export https://github.com/Orama-Interactive/Pixelorama/blob/master/src/Classes/AnimationExporters/AsepriteExporter.gd tier - 2026-12-02 (aseprite; MIT, written fresh from Aseprite's file spec)
# harvestwright: asf-temporal-hysteresis https://github.com/0x0funky/agent-sprite-forge/blob/main/skills/video2dsprite/scripts/finish_frames.py tier - 2026-12-02 (anim --hold test; MIT, idea only)
# harvestwright: asf-gait-period https://github.com/0x0funky/agent-sprite-forge/blob/main/skills/video2dsprite/scripts/gait_loop.py tier - 2026-12-02 (loop period tests; MIT, idea only)
# harvestwright: asf-ground-speed https://github.com/0x0funky/agent-sprite-forge/blob/main/skills/video2dsprite/scripts/pixel_motion.py tier - 2026-12-02 (gait tests; MIT, idea only)
# harvestwright: asf-edit-locality https://github.com/0x0funky/agent-sprite-forge/blob/main/skills/generate2dmap/scripts/edit_locality_check.py tier - 2026-12-02 (locality tests; MIT, idea only)
# harvestwright: sg-loop-repair https://github.com/aldegad/sprite-gen/blob/main/docs/loop-repair.md tier - 2026-12-03 (LoopCheckTest; Apache-2.0)
# harvestwright: sg-breathe-recolor https://github.com/aldegad/sprite-gen/blob/main/docs/breathing.md tier - 2026-12-03 (IdleBreatheTest; Apache-2.0)
# harvestwright: pxo-flat-to-iso https://github.com/Orama-Interactive/Pixelorama/blob/master/src/Shaders/Effects/FlatToIsometric.gdshaderinc tier - 2026-12-02 (iso; MIT)
# harvestwright: gh-pixelbolt https://github.com/skulitom/Pixelbolt tier - 2026-12-03 (nineslice tests)
# harvestwright: grimoire-clusters https://medium.com/pixel-grimoire/how-to-start-making-pixel-art-2-bcd705cb04d7 blog - 2026-12-05 (ClustersTest; all rights reserved, written fresh from notes)
downloaded and no image is committed.

Run from the repository root: python tests/test_pxw.py
"""
import importlib.util
import json
import math
import re
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
import unittest.mock
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SW = ROOT / "skills" / "pixelwright" / "scripts" / "pxw.py"
sys.path.insert(0, str(SW.parent))
import pxw as sw  # noqa: E402

WARM = [230, 120, 30]
METAL = [110, 110, 120]
DARK = [60, 60, 70]
CYAN = [40, 190, 230]


def draw_still(path):
    """A 32x32 machine: grey body, a warm lamp, a cyan cell column, a 2-colour stripe band, a small arm,
    transparent sky above."""
    a = np.zeros((32, 32, 4), dtype=np.uint8)
    a[12:32, 4:28] = METAL + [255]
    a[12:32, 4:28:3] = DARK + [255]
    a[14:18, 8:12] = WARM + [255]
    a[16:28, 20:24] = CYAN + [255]
    a[29:31, 4:28] = DARK + [255]
    a[29:31, 4:28:4] = WARM + [255]
    a[8:12, 14:17] = DARK + [255]
    Image.fromarray(a, "RGBA").save(path)
    return a


def brief(**anims):
    return {"id": "machine", "still": "machine.png", "motion": "test machine",
            "extraColours": [[255, 240, 200]],
            "regions": {
                "lamp": {"rects": [[8, 14, 12, 18]], "select": "warm"},
                "cells": {"rects": [[20, 16, 24, 28]]},
                "belt": {"rects": [[4, 29, 28, 31]]},
                "arm": {"rects": [[14, 8, 17, 12]]},
                "armzone": {"rects": [[14, 6, 17, 12]], "alpha": True},
                "body": {"rects": [[4, 12, 28, 32]]},
                "sky": {"rects": [[0, 0, 32, 12]], "alpha": True},
            },
            "animations": anims}


PULSE = {"frames": 6, "focal": "lamp",
         "tracks": [{"effect": "pulse", "region": "lamp", "hot": [255, 240, 200], "strength": 1.0,
                     "curve": [0, 0.6, 1, 1, 0.5, 0]}]}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.still = draw_still(self.dir / "machine.png")

    def tearDown(self):
        self.tmp.cleanup()

    def run_sw(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stdout

    def frames(self, b):
        (self.dir / "b.json").write_text(json.dumps(b))
        code, res = self.run_sw("frames", "b.json", "out", "--no-aw")
        gates = json.loads((self.dir / "out" / "machine.gates.json").read_text())
        return code, res, gates

    def sheet(self, name, out="out"):
        return np.array(Image.open(self.dir / out / f"{name}.png").convert("RGBA"))


class TestBare(unittest.TestCase):
    """A machine without numpy and Pillow: the tool must say what to install, not end in a traceback."""

    def bare(self, *args):
        r = subprocess.run([sys.executable, "-S", "-s", "-E", *map(str, args)], capture_output=True, text=True, timeout=60)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        return r

    def test_doctor_says_what_is_missing(self):
        r = self.bare(SW, "doctor")
        self.assertEqual(r.returncode, 1)
        res = json.loads(r.stdout)
        self.assertFalse(res["ok"])
        self.assertIn("No module named", res["missing"])

    def test_the_other_commands_say_how_to_install(self):
        for args in (["pxw.py", "find", "."], ["pxw.py", "tech", "x.png"], ["pxw.py", "snap", "a.png", "b.png"], ["pxfind.py", "."], ["pxtech.py", "x.png"]):
            r = self.bare(SW.parent / args[0], *args[1:])
            self.assertEqual(r.returncode, 1, args)
            self.assertIn("pip install numpy pillow", json.loads(r.stdout)["error"], args)

    def test_help_explains_every_command(self):
        r = self.bare(SW, "--help")
        self.assertEqual(r.returncode, 0)
        names = re.search(r"\{([\w,-]+)\}", r.stdout).group(1).split(",")
        self.assertGreater(len(names), 80)
        silent = [n for n in names if not re.search(r"^ {4}%s(\s{2,}\S|$)" % re.escape(n), r.stdout, re.M)]
        self.assertEqual(silent, [])


class TestFrames(Base):
    def test_pulse_passes_and_rest_is_still(self):
        code, res, g = self.frames(brief(use=PULSE))
        self.assertEqual(code, 0, res)
        self.assertTrue(g["use"]["pass"])
        sheet = self.sheet("machine-use-6f")
        self.assertEqual(sheet.shape, (32, 32 * 6, 4))
        self.assertTrue((sheet[:, :32] == self.still).all())
        self.assertFalse((sheet[:, 64:96] == self.still).all())
        for f in ("machine-use-6f.preview.png", "machine-use-6f.contact.png", "machine-use-6f/f05.png"):
            self.assertTrue((self.dir / "out" / f).is_file(), f)

    def test_place_rest_is_last_frame(self):
        anim = json.loads(json.dumps(PULSE))
        anim["tracks"][0]["curve"] = [1, 1, 0.8, 0.5, 0.2, 0]
        code, res, g = self.frames(brief(place=anim))
        self.assertEqual(g["place"]["rest_frame"], 5)
        self.assertTrue(g["place"]["rest_frame_identical"])

    def test_rest_not_identical_fails(self):
        anim = json.loads(json.dumps(PULSE))
        anim["tracks"][0]["curve"] = [1] * 6
        code, res, g = self.frames(brief(use=anim))
        self.assertEqual(code, 1)
        self.assertFalse(g["use"]["rest_frame_identical"])
        self.assertFalse(g["use"]["pass"])

    def test_sparks_in_listed_sky_region_pass(self):
        anim = {"frames": 4, "focal": "lamp", "tracks": [
            {"effect": "pulse", "region": "lamp", "hot": [255, 240, 200], "curve": [0, 1, 1, 0]},
            {"effect": "sparks", "region": "sky", "source": [14, 10, 16, 11], "bornFrames": [1],
             "colours": [[255, 240, 200]], "count": 6}]}
        code, res, g = self.frames(brief(use=anim))
        self.assertEqual(g["use"]["changed_outside_mask"], 0)
        self.assertTrue(g["use"]["pass"], g["use"])

    def test_twinkle_loops_stays_in_zone_and_draws_plus(self):
        tw = {"effect": "twinkle", "region": "sky", "box": [2, 2, 28, 12], "colours": [[220, 235, 255], [120, 140, 190]],
              "count": 10, "life": 6, "loop": 6, "seed": 4}
        anim = {"frames": 6, "rest": "none", "tracks": [tw]}
        s = sw.Sprite(brief(use=anim), str(self.dir))
        fr = sw.build_frames(s, anim)
        zone = s.regions["sky"]
        bright = np.array([220, 235, 255])
        for a in fr:
            diff = (a != s.still).any(-1)
            self.assertFalse((diff & ~zone).any())
        self.assertTrue(any((a[..., :3] == bright).all(-1).sum() for a in fr))
        dims = [(a[..., :3] == [120, 140, 190]).all(-1).sum() for a in fr]
        self.assertTrue(max(dims) > 0)  # plus arms or streaks drawn
        again = sw.build_frames(sw.Sprite(brief(use=anim), str(self.dir)), anim)
        self.assertTrue(all((a == b).all() for a, b in zip(fr, again)))

    def test_sparks_floor_bounce_optional(self):
        spark = {"effect": "sparks", "region": "sky", "source": [14, 10, 16, 11], "bornFrames": [0],
                 "colours": [[255, 240, 200]], "count": 6, "vy": [-1.0, -0.5]}
        def run(extra):
            anim = {"frames": 6, "focal": "lamp", "tracks": [
                {"effect": "pulse", "region": "lamp", "hot": [255, 240, 200], "curve": [0, 1, 1, 1, 1, 0]},
                dict(spark, **extra)]}
            s = sw.Sprite(brief(use=anim), str(self.dir))
            return sw.build_frames(s, anim)
        plain, again = run({}), run({})
        self.assertTrue(all((a == b).all() for a, b in zip(plain, again)))
        bounced = run({"floor": 13, "bounce": 0.5})
        self.assertFalse(all((a == b).all() for a, b in zip(plain, bounced)))

    def test_one_pixel_outside_mask_counts(self):
        s = sw.Sprite(brief(use=PULSE), str(self.dir))
        frames = sw.build_frames(s, PULSE)
        frames[2][0, 0] = [1, 2, 3, 255]  # one pixel in the sky, outside every track's region
        g = sw.gates(s, PULSE, frames, 0)
        self.assertEqual(g["changed_outside_mask"], 1)
        self.assertEqual(g["alpha_changed_outside_alpha_regions"], 1)
        self.assertEqual(g["new_colours"], 1)
        self.assertFalse(g["pass"])

    def test_new_colour_fails(self):
        s = sw.Sprite(brief(use=PULSE), str(self.dir))
        frames = sw.build_frames(s, PULSE)
        frames[2][15, 9, :3] = [1, 2, 3]
        g = sw.gates(s, PULSE, frames, 0)
        self.assertEqual(g["new_colours"], 1)
        self.assertFalse(g["pass"])

    def test_subtle_is_not_noticeable(self):
        anim = json.loads(json.dumps(PULSE))
        anim["tracks"][0].update(strength=0.05, curve=[0, 0.2, 0.2, 0.2, 0.2, 0])
        code, res, g = self.frames(brief(use=anim))
        self.assertFalse(g["use"]["noticeable"])
        self.assertFalse(g["use"]["pass"])

    def test_threshold_override(self):
        anim = json.loads(json.dumps(PULSE))
        anim["tracks"][0].update(strength=0.05, curve=[0, 0.2, 0.2, 0.2, 0.2, 0])
        anim["noticeable"] = {"share": 0.0, "luma": 0}
        code, res, g = self.frames(brief(use=anim))
        self.assertTrue(g["use"]["noticeable"])

    def test_legacy_use_place_keys_and_cardid(self):
        b = brief()
        del b["animations"]
        b["use"] = PULSE
        b["cardId"] = b.pop("id")
        code, res, g = self.frames(b)
        self.assertEqual(code, 0, res)
        self.assertIn("use", g)

    def test_unknown_effect_is_an_error(self):
        (self.dir / "b.json").write_text(json.dumps(brief(use={"frames": 2, "tracks": [
            {"effect": "wobble", "region": "lamp"}]})))
        code, res = self.run_sw("frames", "b.json", "out", "--no-aw")
        self.assertEqual(code, 1)
        self.assertIn("unknown effect", res["error"])


class TestEffects(Base):
    def make(self, anim):
        s = sw.Sprite(brief(x=anim), str(self.dir))
        return s, sw.build_frames(s, anim)

    def test_every_effect_stays_in_palette_and_mask(self):
        tracks = {
            "spill": {"effect": "spill", "region": "body", "source": [8, 14, 12, 18], "tint": [60, 30, 0]},
            "darken": {"effect": "darken", "region": "body"},
            "glint": {"effect": "glint", "region": "cells", "hot": [255, 240, 200], "curve": [0, 0.5, 0.9, 1]},
            "dust": {"effect": "dust", "region": "body", "band": [24, 32], "colour": [150, 140, 125],
                     "curve": [1, 0.7, 0.3, 0]},
            "fill": {"effect": "fill", "region": "cells", "hot": [255, 240, 200], "curve": [0, 0.4, 0.8, 1]},
            "scroll": {"effect": "scroll", "region": "belt", "period": 4, "curve": [0, 0.25, 0.5, 0.75]},
            "spin": {"effect": "spin", "region": "body", "curve": [0, 0.25, 0.5, 0.75]},
            "flow": {"effect": "flow", "region": "body", "scale": 4, "curve": [0, 0.25, 0.5, 0.75]},
        }
        for name, t in tracks.items():
            with self.subTest(name):
                anim = {"frames": 4, "focal": t["region"], "tracks": [t], "noticeable": {"share": 0, "luma": 0}}
                s, frames = self.make(anim)
                g = sw.gates(s, anim, frames, None)
                self.assertEqual(g["changed_outside_mask"], 0, name)
                self.assertEqual(g["new_colours"], 0, name)

    def test_scroll_full_period_returns_to_still(self):
        anim = {"frames": 5, "tracks": [{"effect": "scroll", "region": "belt", "period": 4,
                                         "curve": [0, 0.25, 0.5, 0.75, 1.0]}]}
        s, frames = self.make(anim)
        self.assertTrue((frames[4] == self.still).all())
        self.assertFalse((frames[1] == self.still).all())
        # content only changes phase: the belt keeps the same colour counts
        belt = s.regions["belt"]
        self.assertEqual(sorted(map(tuple, frames[1][belt].tolist())), sorted(map(tuple, self.still[belt].tolist())))

    def test_spin_full_turn_returns_to_still(self):
        anim = {"frames": 5, "tracks": [{"effect": "spin", "region": "body", "curve": [0, 0.25, 0.5, 0.75, 1.0]}]}
        s, frames = self.make(anim)
        self.assertTrue((frames[0] == self.still).all())
        self.assertTrue((frames[4] == self.still).all())
        self.assertFalse((frames[2] == self.still).all())

    def test_flow_loops_and_moves(self):
        anim = {"frames": 5, "tracks": [{"effect": "flow", "region": "body", "scale": 4,
                                         "curve": [0, 0.25, 0.5, 0.75, 1.0]}]}
        s, frames = self.make(anim)
        self.assertTrue((frames[0] == frames[4]).all())
        self.assertFalse((frames[0] == frames[2]).all())

    def test_shift_moves_part_whole_pixels(self):
        anim = {"frames": 3, "tracks": [{"effect": "shift", "part": "arm", "region": "armzone", "by": [0, -2],
                                         "behind": "clear", "curve": [0, 1, 0]}]}
        s, frames = self.make(anim)
        self.assertTrue((frames[1][6:10, 14:17, :3] == DARK).all())
        self.assertTrue((frames[1][10:12, 14:17, 3] == 0).all())
        self.assertTrue((frames[2] == self.still).all())

    def test_rotate_zero_is_identity_on_part(self):
        anim = {"frames": 2, "tracks": [{"effect": "rotate", "part": "arm", "region": "armzone", "pivot": [15.5, 12],
                                         "curve": [0, 0]}]}
        s, frames = self.make(anim)
        self.assertTrue((frames[0][8:12, 14:17] == self.still[8:12, 14:17]).all())

    def test_puffs_and_sparks_draw_only_in_zone(self):
        anim = {"frames": 6, "tracks": [
            {"effect": "puffs", "region": "sky", "source": [15, 8], "bornFrames": [0, 2],
             "colours": [[200, 200, 210], [150, 150, 160]]},
            {"effect": "sparks", "region": "sky", "source": [14, 8, 17, 9], "bornFrames": [1, 2],
             "colours": [[255, 240, 200]]}]}
        s, frames = self.make(anim)
        for f in frames:
            diff = (f != self.still).any(-1)
            self.assertFalse((diff & ~s.regions["sky"]).any())
        self.assertTrue(any((f != self.still).any() for f in frames))

    def test_external_paste_keeps_outside_region(self):
        ext = np.tile(np.array([255, 0, 255, 255], dtype=np.uint8), (32, 64, 1))  # magenta, 2 frames
        Image.fromarray(ext, "RGBA").save(self.dir / "ext.png")
        anim = {"frames": 2, "tracks": [{"effect": "external", "region": "lamp", "sheet": "ext.png"}]}
        s, frames = self.make(anim)
        lamp = s.regions["lamp"]
        self.assertTrue((frames[0][~lamp] == self.still[~lamp]).all())
        # magenta snapped to the lamp's warm ramp, never pasted raw
        self.assertFalse((frames[0][lamp][:, :3] == [255, 0, 255]).all(-1).any())

    def test_external_soft_keep_keeps_the_sheets_alpha(self):
        ext = np.zeros((32, 32, 4), dtype=np.uint8)
        ext[:, :] = [255, 200, 40, 90]
        Image.fromarray(ext, "RGBA").save(self.dir / "soft.png")
        t = {"effect": "external", "region": "lamp", "sheet": "soft.png"}
        s, hard = self.make({"frames": 1, "tracks": [t]})
        _, soft = self.make({"frames": 1, "tracks": [dict(t, soft="keep")]})
        lamp = s.regions["lamp"]
        # hardened, alpha 90 becomes a hole; kept, every lamp pixel carries the sheet's alpha 90
        self.assertTrue((hard[0][lamp][:, 3] == 0).all())
        self.assertTrue((soft[0][lamp][:, 3] == 90).all())
        self.assertTrue((soft[0][~lamp] == self.still[~lamp]).all())

    def test_bend_sways_hem_keeps_rail_and_fills_behind(self):
        a = np.zeros((20, 20, 4), dtype=np.uint8)
        a[:, :] = [120, 80, 40, 255]
        a[4:16, 8:12] = [230, 225, 210, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "cloth.png")
        b = {"id": "cloth", "still": "cloth.png", "regions": {
            "cloth": {"rects": [[8, 4, 12, 16]]}, "sway": {"rects": [[6, 4, 14, 16]]}}}
        anim = {"frames": 2, "tracks": [{"effect": "bend", "region": "sway", "part": "cloth", "amp": 2,
                                         "curve": [0, 1]}]}
        s = sw.Sprite(b, str(self.dir))
        frames = sw.build_frames(s, anim)
        self.assertTrue((frames[0] == a).all())
        f = frames[1]
        self.assertTrue((f[4] == a[4]).all())
        self.assertTrue((f[15, 10:14, :3] == [230, 225, 210]).all())
        # the hem's old left edge shows the wall beside it, not a hole or a stretched cloth
        self.assertTrue((f[15, 8:10] == [120, 80, 40, 255]).all())
        self.assertTrue((f[..., 3] == 255).all())
        diff = (f != a).any(-1)
        self.assertFalse((diff & ~s.regions["sway"]).any())

    def test_brighten_lifts_both_tones_and_keeps_their_order(self):
        a = np.zeros((8, 8, 4), dtype=np.uint8)
        a[:, :] = [40, 40, 40, 255]
        a[2:6, 2:6] = [150, 60, 20, 255]
        a[2:6:2, 2:6:2] = [200, 90, 30, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "oven.png")
        b = {"id": "oven", "still": "oven.png", "regions": {"fire": {"rects": [[2, 2, 6, 6]]}},
             "extraColours": [[210, 110, 35], [250, 140, 40], [255, 160, 50], [255, 200, 120]]}
        s = sw.Sprite(b, str(self.dir))
        lit = sw.build_frames(s, {"frames": 1, "tracks": [{"effect": "brighten", "region": "fire", "gain": 0.6}]})[0]
        fire = s.regions["fire"]
        litCols = {tuple(c) for c in lit[fire][:, :3]}
        self.assertEqual(len(litCols), 2)
        self.assertFalse(litCols & {(150, 60, 20), (200, 90, 30)})
        self.assertGreater(lit[2, 2, :3].astype(int).sum(), lit[2, 3, :3].astype(int).sum())
        self.assertTrue((lit[~fire] == a[~fire]).all())

    def test_brighten_hotspot_is_hottest_and_whitest_at_its_centre(self):
        a = np.zeros((12, 12, 4), dtype=np.uint8)
        a[:, :] = [40, 40, 40, 255]
        a[1:11, 1:11] = [150, 70, 30, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "oven.png")
        ramp = [[150 + 10 * j, 70 + 18 * j, 30 + 22 * j] for j in range(1, 6)] + [[175, 80, 33]]
        b = {"id": "oven", "still": "oven.png", "regions": {"fire": {"rects": [[1, 1, 11, 11]]}},
             "extraColours": ramp}
        s = sw.Sprite(b, str(self.dir))
        t = {"effect": "brighten", "region": "fire", "gain": 0.8, "hotspot": [3, 3], "radius": 8, "floor": 0.2,
             "tint": [1.0, 0.7, 0.4], "coreTint": [1.0, 1.0, 1.0]}
        lit = sw.build_frames(s, {"frames": 1, "tracks": [t]})[0].astype(int)
        near, far = lit[3, 3, :3], lit[10, 10, :3]
        self.assertGreater(near.sum(), far.sum())
        # the core is whiter: its blue rises closer to its red than at the rim
        self.assertLess(near[0] - near[2], far[0] - far[2])
        # the floor keeps the far wall lit, a little
        self.assertGreater(far.sum(), 250)
        self.assertTrue((lit[0] == a[0]).all())

    def test_soft_over_keeps_a_wall_under_a_moved_soft_rim(self):
        a = np.zeros((6, 10, 4), dtype=np.uint8)
        a[:, 6:] = [120, 80, 40, 255]
        a[1:5, 2:4] = [230, 225, 210, 255]
        a[1:5, 4] = [230, 225, 210, 60]
        Image.fromarray(a, "RGBA").save(self.dir / "rim.png")
        b = {"id": "rim", "still": "rim.png", "regions": {
            "cloth": {"rects": [[2, 1, 5, 5]]}, "zone": {"rects": [[2, 1, 8, 5]], "alpha": True}},
             "extraColours": [[150, 105, 65]]}
        s = sw.Sprite(b, str(self.dir))
        t = {"effect": "shift", "region": "zone", "part": "cloth", "by": [2, 0], "behind": "clear", "curve": [1]}
        hard = sw.build_frames(s, {"frames": 1, "tracks": [t]})[0]
        soft = sw.build_frames(s, {"frames": 1, "tracks": [dict(t, soft="over")]})[0]
        # replaced, the rim punches a near-transparent hole in the wall; composited, the wall stays solid
        self.assertEqual(int(hard[2, 6, 3]), 60)
        self.assertEqual(int(soft[2, 6, 3]), 255)
        self.assertTrue((soft[2, 6, :3] == [150, 105, 65]).all())
        # opaque cloth pixels still move exactly, and the rim over clear air keeps its own alpha
        self.assertTrue((soft[2, 4:6] == [230, 225, 210, 255]).all())
        self.assertTrue((soft[2, 2:4, 3] == 0).all())

    def test_behind_grow_fills_the_hole_with_the_ground_around_it(self):
        rng = np.random.default_rng(2)
        a = np.zeros((24, 24, 4), dtype=np.uint8)
        a[..., 3] = 255
        a[..., 0] = 180 + rng.integers(0, 4, (24, 24)) * 12
        a[..., 1] = 150 + rng.integers(0, 4, (24, 24)) * 8
        a[..., 2] = 100
        a[9:15, 8:16, :3] = [70, 75, 90]
        Image.fromarray(a, "RGBA").save(self.dir / "pit.png")
        b = {"id": "pit", "still": "pit.png", "regions": {
            "block": {"rects": [[8, 9, 16, 15]]}, "zone": {"rects": [[8, 6, 16, 15]]}}}
        s = sw.Sprite(b, str(self.dir))
        t = {"effect": "shift", "region": "zone", "part": "block", "by": [0, -3], "behind": "grow", "curve": [1]}
        f = sw.build_frames(s, {"frames": 1, "tracks": [t]})[0]
        again = sw.build_frames(sw.Sprite(b, str(self.dir)), {"frames": 1, "tracks": [t]})[0]
        bare = f[12:15, 8:16, :3].reshape(-1, 3)
        ground = {tuple(c) for c in a[..., :3].reshape(-1, 3)} - {(70, 75, 90)}
        # every bare pixel is a ground colour, the patch keeps the ground's variety, and the block moved intact
        self.assertTrue(all(tuple(c) in ground for c in bare))
        self.assertGreater(len({tuple(c) for c in bare}), 4)
        self.assertTrue((f[6:12, 8:16, :3] == [70, 75, 90]).all())
        self.assertTrue((f == again).all())

    def test_bands_drift_along_dir_and_loop(self):
        a = np.zeros((8, 16, 4), dtype=np.uint8)
        a[:, :] = [40, 40, 40, 255]
        a[2:6, 2:14] = [150, 170, 200, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "loom.png")
        ramp = [[150 - 15 * j, 170 - 17 * j, 200 - 20 * j] for j in range(1, 5)]
        b = {"id": "loom", "still": "loom.png", "regions": {"cloth": {"rects": [[2, 2, 14, 6]]}},
             "extraColours": ramp}
        s = sw.Sprite(b, str(self.dir))
        t = {"effect": "bands", "region": "cloth", "period": 6, "gain": -0.3, "curve": [0, 0.25, 1]}
        frames = sw.build_frames(s, {"frames": 3, "tracks": [t]})
        cloth = s.regions["cloth"]

        def darkest(f):
            return int(f[3, 2:14, :3].astype(int).sum(-1).argmin()) + 2

        # a band sits on every multiple of the period; a quarter cycle later it has moved 1.5 px along dir
        self.assertIn(darkest(frames[0]), (6, 12))
        self.assertGreater(frames[1][3, 6, :3].astype(int).sum(), frames[0][3, 6, :3].astype(int).sum())
        self.assertLess(frames[1][3, 8, :3].astype(int).sum(), a[3, 8, :3].astype(int).sum())
        # k = 1 is the same picture as k = 0: one full cycle
        self.assertTrue((frames[2] == frames[0]).all())
        for f in frames:
            self.assertTrue((f[~cloth] == a[~cloth]).all())
            self.assertTrue((f[..., :3][cloth].astype(int) <= a[..., :3][cloth].astype(int)).all())

    def test_cycle_steps_colours_along_the_ramp_inside_the_region(self):
        ramp = [[20, 40, 90], [30, 70, 140], [50, 110, 190], [110, 170, 230]]
        a = np.zeros((8, 16, 4), dtype=np.uint8)
        a[:, :] = [90, 140, 60, 255]
        for x in range(16):
            a[2:6, x] = ramp[x % 4] + [255]
        Image.fromarray(a, "RGBA").save(self.dir / "pool.png")
        b = {"id": "pool", "still": "pool.png", "regions": {"water": {"rects": [[2, 2, 14, 6]]}}}
        s = sw.Sprite(b, str(self.dir))
        t = {"effect": "cycle", "region": "water", "ramp": "auto", "curve": [0, 0.25, 0.5, 1]}
        frames = sw.build_frames(s, {"frames": 4, "tracks": [t]})
        m = s.regions["water"]
        self.assertTrue((frames[0] == a).all())
        self.assertTrue((frames[3] == a).all())  # k = 1: every colour back home
        for x in range(2, 14):
            self.assertEqual(frames[1][3, x, :3].tolist(), ramp[(x + 1) % 4])
            self.assertEqual(frames[2][3, x, :3].tolist(), ramp[(x + 2) % 4])
        for f in frames:
            self.assertTrue((f[~m] == a[~m]).all())
        pp = dict(t, ramp=ramp, steps=4, pingpong=True, curve=[0.5])
        f = sw.build_frames(s, {"frames": 1, "tracks": [pp]})[0]
        self.assertEqual(f[3, 3, :3].tolist(), ramp[1])  # index 3 + 2 bounces back to 1

    def test_loop_seam_gate(self):
        anim = {"frames": 4, "rest": "none", "noticeable": {"share": 0, "luma": 0},
                "tracks": [{"effect": "scroll", "region": "belt", "period": 4, "curve": [0, 0.25, 0.5, 0.75]}]}
        s, frames = self.make(anim)
        g = sw.gates(s, anim, frames, None)
        self.assertTrue(g["loop_seam_ok"])
        # a level that creeps up a little each frame and drops to empty at the wrap: the seam is the big jump
        ramp = {"frames": 4, "rest": "none", "noticeable": {"share": 0, "luma": 0},
                "tracks": [{"effect": "fill", "region": "cells", "curve": [0.25, 0.4, 0.55, 0.7]}]}
        s, frames = self.make(ramp)
        g = sw.gates(s, ramp, frames, None)
        self.assertFalse(g["loop_seam_ok"], g)


try:
    import tifffile
except ImportError:
    tifffile = None

WHEEL_ID = [255, 0, 0]
PLATE_GREEN = [0, 200, 0]


def draw_wheel_render(folder, frames=7, nSym=4, occlude0=False):
    """A 64x64 render of a disc in the XY plane turning about Z, seen at an angle (screen y = 0.6 Y): per frame an
    ID PNG and a 16-bit pos TIFF of the body point each pixel shows, frame i turned by i * 15 degrees (so frame 6 is
    one quarter turn: one interval of 4-fold symmetry). Painted frame 0: nSym dark spokes on a tan disc plus one red
    mark on a single spoke (not symmetric), a blue-grey ground and a house block the wheel never touches. The plate
    is the ground with the disc painted out in green. Returns (painted, plate, masks, body points)."""
    folder.mkdir(parents=True, exist_ok=True)
    n, c, R, ext = 64, 32.0, 20.0, 1.0
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    X, Y = (xx - c) / R, (yy - c) / (0.6 * R)
    disc = X ** 2 + Y ** 2 <= 1
    masks, bodies = [], []
    for i in range(frames):
        th = math.radians(15 * i)
        # the body point under each pixel: the screen point turned back by the wheel's angle
        L = np.dstack([X * math.cos(th) + Y * math.sin(th), -X * math.sin(th) + Y * math.cos(th), np.zeros_like(X)])
        m = disc.copy()
        if occlude0 and i == 0:
            m[30:35, 40:46] = False  # something in front of the wheel in frame 0 only
        idimg = np.zeros((n, n, 3), np.uint8)
        idimg[m] = WHEEL_ID
        Image.fromarray(idimg).save(folder / f"id_{i:03d}.png")
        enc = np.clip(np.round((L / (2 * ext) + 0.5) * 65535), 0, 65535).astype(np.uint16)
        tifffile.imwrite(str(folder / f"pos_{i:03d}.tif"), np.dstack([enc, np.full((n, n), 65535, np.uint16)]))
        masks.append(m)
        bodies.append(L)
    meta = {"pos_extent": ext, "id_colours": {"wheel": [1, 0, 0]}, "loop": [{"rotate_axis": "Z"}],
            "rings": {"wheel": {"arms": nSym}}}
    (folder / "sprite.json").write_text(json.dumps(meta))
    L0 = bodies[0]
    ang = np.arctan2(L0[..., 1], L0[..., 0])
    rad = np.hypot(L0[..., 0], L0[..., 1])
    painted = np.zeros((n, n, 3), np.uint8)
    painted[:] = [90, 100, 120]
    painted[52:62, 2:14] = [200, 190, 160]  # the house: far from the wheel
    painted[disc] = [190, 150, 100]
    spoke = disc & (np.abs(np.sin(nSym * ang / 2)) < 0.25)
    painted[spoke] = [80, 50, 30]
    painted[disc & (rad > 0.85)] = [120, 80, 40]
    painted[disc & (np.abs(ang) < 0.12) & (rad > 0.4) & (rad < 0.7)] = [220, 40, 40]  # one marked spoke
    plate = painted.copy()
    plate[disc] = PLATE_GREEN
    return painted, plate, masks, bodies


@unittest.skipIf(tifffile is None, "tifffile not installed")
class TestModelRotate(Base):
    def setup_model(self, frames=7, nSym=4, occlude0=False, track=None, animFrames=6):
        painted, plate, masks, _ = draw_wheel_render(self.dir / "render", frames, nSym, occlude0)
        Image.fromarray(painted).save(self.dir / "painted.png")
        Image.fromarray(plate).save(self.dir / "plate.png")
        still = sw._downscale(painted / 255.0, np.ones((64, 64)), 32, 32).astype(np.uint8)
        Image.fromarray(still, "RGBA").save(self.dir / "mill.png")
        t = {"effect": "model_rotate", "region": "wheel", "frames": "render", "part": "wheel",
             "painted": "painted.png", "plate": "plate.png"}
        t.update(track or {})
        b = {"id": "mill", "still": "mill.png",
             "regions": {"wheel": {"model": {"frames": "render", "part": "wheel"}, "alpha": True},
                         "house": {"rects": [[1, 26, 7, 31]]}},
             "animations": {"turn": {"frames": animFrames, "rest": "none", "fps": 8, "tracks": [t]}}}
        (self.dir / "b.json").write_text(json.dumps(b))
        return still, masks

    def run_turn(self):
        code, res = self.run_sw("frames", "b.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "mill.gates.json").read_text())["turn"]
        sheet = np.array(Image.open(self.dir / "out" / f"mill-turn-{g['frames']}f.png").convert("RGBA"))
        return code, res, g, [sheet[:, j * 32:(j + 1) * 32] for j in range(g["frames"])]

    def test_loop_closes_and_outside_untouched(self):
        still, _ = self.setup_model()
        code, res, g, frames = self.run_turn()
        self.assertEqual(code, 0, res)
        self.assertTrue(g["pass"], g)
        self.assertEqual(g["changed_outside_mask"], 0)
        self.assertTrue(g["loop_seam_ok"])
        house = np.zeros((32, 32), bool)
        house[26:31, 1:7] = True
        for f in frames:
            self.assertTrue((f[house] == still[house]).all())
        self.assertTrue(any((f != frames[0]).any() for f in frames[1:]))
        self.assertTrue((self.dir / "out" / "mill-wheel-hires" / "f05.png").is_file())

    def test_one_interval_lands_on_frame_zero(self):
        # frame 6 is frame 0 turned by exactly one spoke interval; the fold makes it frame 0 again
        self.setup_model(animFrames=7)
        code, res, g, frames = self.run_turn()
        same = (frames[6] == frames[0]).all(-1).mean()
        self.assertGreater(same, 0.99, same)
        # without the fold (symmetry 1) the marked spoke moves on, so a quarter turn is not frame 0
        sw._CACHE.clear()
        self.setup_model(animFrames=7, track={"symmetry": 1})
        code, res, g, frames = self.run_turn()
        self.assertLess((frames[6] == frames[0]).all(-1).mean(), same)

    def test_unmatched_part_pixels_never_show_the_plate(self):
        # symmetry 1 and a block in front of the wheel in frame 0: later frames show body points frame 0 never saw
        self.setup_model(occlude0=True, track={"symmetry": 1})
        code, res, g, frames = self.run_turn()
        self.assertGreater(max(g["model"]["wheel"]["unmatched_px"]), 0, g["model"])
        _, _, masks, _ = draw_wheel_render(self.dir / "render2", 7, 4, True)
        for j in range(1, 6):
            hi = np.array(Image.open(self.dir / "out" / "mill-wheel-hires" / f"f{j:02d}.png").convert("RGB"))
            inner = sw._erode(masks[j], 1)
            self.assertFalse((hi[inner] == PLATE_GREEN).all(-1).any(), j)

    def test_missing_axis_is_a_clean_failure(self):
        self.setup_model(track={"part": "wheel"})
        meta = json.loads((self.dir / "render" / "sprite.json").read_text())
        meta.pop("loop")
        (self.dir / "render" / "sprite.json").write_text(json.dumps(meta))
        code, res = self.run_sw("frames", "b.json", "out", "--no-aw")
        self.assertEqual(code, 1)
        self.assertIn("axis", res["error"])


class TestRotatePlane(Base):
    def bar(self, t):
        b = brief(x={"frames": 1, "tracks": [t]})
        a = np.zeros((32, 32, 4), np.uint8)
        a[15:17, 16:25] = DARK + [255]  # a horizontal bar from the pivot (16, 16) out to x = 24
        Image.fromarray(a, "RGBA").save(self.dir / "machine.png")
        b["regions"] = {"bar": {"rects": [[16, 15, 25, 17]]}, "zone": {"rects": "all", "alpha": True}}
        s = sw.Sprite(b, str(self.dir))
        return sw.build_frames(s, b["animations"]["x"])[0]

    def test_plane_foreshortens_the_turn(self):
        base = {"effect": "rotate", "part": "bar", "region": "zone", "pivot": [16, 16], "curve": [90]}
        flat = self.bar(base)
        tilted = self.bar(dict(base, plane=[[1, 0], [0, 0.5]]))
        rim = [[16 + 8 * math.cos(p), 16 + 4 * math.sin(p)] for p in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
        fitted = self.bar(dict(base, plane={"rim": rim}))
        ys = np.nonzero(flat[..., 3])[0]
        yt = np.nonzero(tilted[..., 3])[0]
        # a quarter turn in the screen plane stands the bar up its full 8 px; in a plane squashed to half height it
        # stands up only 4 px
        self.assertGreaterEqual(ys.max() - 16, 7)
        self.assertLessEqual(yt.max() - 16, 4)
        self.assertGreaterEqual(yt.max() - 16, 3)
        self.assertTrue((fitted == tilted).all())
        # the identity plane is the plain screen rotation
        self.assertTrue((self.bar(dict(base, plane=[[1, 0], [0, 1]])) == flat).all())


class TestCommands(Base):
    def test_reflect_mirrors_dithers_and_keeps_palette(self):
        # harvestwright: rd-1bit-reflection https://www.reddit.com/comments/1yds0kl/ tier - 2026-12-12
        a = np.zeros((20, 16, 4), np.uint8)
        a[...] = [240, 235, 210, 255]  # 1-bit scene: paper background
        a[2:18, 7:9] = [30, 30, 40, 255]  # trunk
        a[2:9, 3:13] = [30, 30, 40, 255]  # crown
        Image.fromarray(a, "RGBA").save(self.dir / "tree.png")
        code, r = self.run_sw("reflect", "tree.png", "--out", "r.png", "--jitter", "0", "--drop", "0")
        self.assertEqual(code, 0, r)
        img = np.array(Image.open(self.dir / "r.png"))
        self.assertEqual(img.shape[:2], (41, 16))
        self.assertTrue((img[:20] == a).all())
        ref, mir = img[21:], a[::-1]
        ink = (mir[..., :3] == 30).all(-1)
        par = (np.add.outer(np.arange(20), np.arange(16)) % 2 == 0)
        self.assertTrue(((ref[..., :3] == 30).all(-1) == (ink & par)).all())  # checker keeps one parity only
        self.assertEqual(r["new_colours"], 0)
        code, r1 = self.run_sw("reflect", "tree.png", "--out", "a.png", "--seed", "4", "--jitter-p", "0.5", "--drop", "0.1")
        code, r2 = self.run_sw("reflect", "tree.png", "--out", "b.png", "--seed", "4", "--jitter-p", "0.5", "--drop", "0.1")
        self.assertEqual((self.dir / "a.png").read_bytes(), (self.dir / "b.png").read_bytes())
        self.assertGreater(r1["rows_shifted"], 0)
        self.assertLessEqual(r1["max_shift"], 1)
        self.assertGreater(r1["pixels_dropped"], 0)
        self.assertEqual(r1["new_colours"], 0)
        code, r = self.run_sw("reflect", "machine.png", "--out", "m.png", "--only", "--dither", "bayer4", "--fade")
        self.assertEqual(code, 0, r)
        self.assertEqual(r["background"], "transparent")
        m = np.array(Image.open(self.dir / "m.png"))
        self.assertEqual(m.shape[:2], (32, 32))
        self.assertGreater((m[:8, :, 3] > 0).sum(), (m[24:, :, 3] > 0).sum())  # fade thins the deep rows

    def test_buildup_adds_frames_and_ends_on_still(self):
        (self.dir / "b.json").write_text(json.dumps(brief(place=json.loads(json.dumps(PULSE)))))
        code, res = self.run_sw("buildup", "b.json", "b2.json", "--frames", "4")
        self.assertEqual(code, 0, res)
        b2 = json.loads((self.dir / "b2.json").read_text())
        self.assertEqual(b2["animations"]["place"]["frames"], 10)
        b2["animations"]["place"]["tracks"][0]["curve"] = [0] * 10
        b2["animations"]["place"]["noticeable"] = {"share": 0, "luma": 0}
        code, res, g = self.frames(b2)
        self.assertTrue(g["place"]["rest_frame_identical"])
        sheet = self.sheet("machine-place-10f")
        self.assertLess((sheet[:, :32, 3] > 0).sum(), (self.still[..., 3] > 0).sum() * 0.6)

    def test_assemble_every_way_ends_on_still_and_reports_coverage(self):
        (self.dir / "b.json").write_text(json.dumps(brief(place=json.loads(json.dumps(PULSE)))))
        plan = {"frames": 8,
                "regions": {"p_belt": {"rects": [[4, 29, 28, 32]]}, "p_arm": {"rects": [[14, 8, 17, 12]]},
                            "p_cells": {"rects": [[20, 16, 24, 28]]}, "p_lamp": {"rects": [[8, 14, 12, 18]]},
                            "p_left": {"rects": [[4, 12, 14, 29]]}, "p_body": {"rects": [[0, 0, 32, 32]]}},
                "steps": [{"part": "p_belt", "how": "weld", "dir": "right", "at": [0, 2]},
                          {"part": "p_arm", "how": "hinge", "pivot": [15, 12], "angle": -60, "at": [5, 8]},
                          {"part": "p_cells", "how": "drone", "at": [3, 6]},
                          {"part": "p_lamp", "how": "telescope", "dir": "up", "at": [4, 6]},
                          {"part": "p_left", "how": "trolley", "from": [-20, 0], "at": [1, 4]},
                          {"part": "p_body", "how": "crane", "at": [1, 5]}]}
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "b.json", "b2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["uncovered_pixels"], 0)
        b2 = json.loads((self.dir / "b2.json").read_text())
        b2["animations"]["place"]["tracks"][0]["curve"] = [0] * 14
        code, res, g = self.frames(b2)
        self.assertTrue(g["place"]["pass"], g["place"])
        sheet = self.sheet("machine-place-14f")
        # frame 0: only the first weld seam, its welding drone and sparks stand
        self.assertLess((sheet[:, :32, 3] > 0).sum(), (self.still[..., 3] > 0).sum() * 0.1)
        mid = sheet[:, 3 * 32:4 * 32]
        self.assertFalse((mid == self.still).all())

    def test_assemble_ramps_dust_and_machines_kick_up_puffs(self):
        place = json.loads(json.dumps(PULSE))
        place["tracks"].append({"effect": "dust", "region": "body", "band": [26, 32], "colour": [150, 140, 125],
                                "curve": [1, 1, 0.6, 0.3, 0, 0]})
        (self.dir / "b.json").write_text(json.dumps(brief(place=place)))
        plan = {"frames": 6,
                "regions": {"p_belt": {"rects": [[4, 29, 28, 32]]}, "p_left": {"rects": [[4, 12, 14, 29]]},
                            "p_body": {"rects": [[0, 0, 32, 32]]}},
                "steps": [{"part": "p_belt", "how": "weld", "dir": "right", "at": [0, 3]},
                          {"part": "p_left", "how": "trolley", "from": [-20, 0], "at": [1, 4]},
                          {"part": "p_body", "how": "crane", "at": [2, 5]}]}
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "b.json", "b2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        b2 = json.loads((self.dir / "b2.json").read_text())
        dust = next(t for t in b2["animations"]["place"]["tracks"] if t["effect"] == "dust")
        # the haze builds up during construction instead of standing at full strength from frame 0
        self.assertLess(dust["curve"][0], 0.2)
        self.assertEqual(dust["curve"][:6], sorted(dust["curve"][:6]))
        self.assertTrue(dust["lumpy"])
        asm = b2["animations"]["place"]["tracks"][-1]
        self.assertEqual(asm["dust"][0], [150, 140, 125])
        code, res, g = self.frames(b2)
        self.assertTrue(g["place"]["pass"], g["place"])
        sheet = self.sheet("machine-place-12f")
        puff = {tuple(c) for c in asm["dust"]}
        seen = {tuple(sheet[y, x, :3]) for y in range(32) for x in range(32 * 2, 32 * 4) if sheet[y, x, 3]}
        self.assertTrue(puff & seen, "no machine dust in frames 2 and 3")

    def test_weld_front_is_ragged_and_covers_part_at_ends(self):
        st = {"part": "p", "how": "weld", "dir": "right", "at": [0, 4], "ragged": 2, "seed": 3}
        bb = (0, 0, 40, 10)
        axis, f0 = sw._weld_front(st, bb, 0.0)
        _, f1 = sw._weld_front(st, bb, 1.0)
        _, fm = sw._weld_front(st, bb, 0.5)
        self.assertEqual(axis, "x")
        self.assertTrue((f0 <= 0).all() and (f1 >= 40).all())
        self.assertGreater(len(set(fm.tolist())), 1, "the seam is a straight line")

    def test_arc_drone_cart_draw_in_zone_and_palette(self):
        b = brief()
        b["regions"]["all"] = {"rects": "all", "alpha": True}
        tracks = {
            "arc": {"effect": "arc", "region": "all", "paths": [[6, 14, 26, 26], [6, 26, 26, 14]],
                    "colours": [[255, 240, 200], CYAN], "flicker": 0, "curve": [0, 1, 1, 0]},
            "drone": {"effect": "drone", "region": "all", "path": [[0, 2], [16, 8], [34, 2]], "torch": [16, 14],
                      "torchFrames": [1, 2], "curve": [-1, 0.5, 0.5, -1]},
            "cart": {"effect": "cart", "region": "all", "from": -10, "to": 40, "y": 31, "curve": [-1, 0.3, 0.6, -1]},
        }
        for name, t in tracks.items():
            with self.subTest(name):
                anim = {"frames": 4, "focal": "body", "tracks": [t], "rest": "first"}
                b["animations"] = {"use": anim}
                s = sw.Sprite(b, str(self.dir))
                frames = sw.build_frames(s, anim)
                g = sw.gates(s, anim, frames, 0)
                self.assertTrue(g["rest_frame_identical"], name)
                self.assertEqual(g["new_colours"], 0, name)
                self.assertTrue((frames[1] != frames[0]).any(), name)
                self.assertTrue((frames[3] == frames[0]).all(), f"{name} should be hidden at k < 0 or off")

    def test_frames_skips_a_weld_step_with_no_pixels_left(self):
        (self.dir / "b.json").write_text(json.dumps(brief(place=json.loads(json.dumps(PULSE)))))
        plan = {"frames": 6, "regions": {"p_body": {"rects": [[0, 0, 32, 32]]}},
                "steps": [{"part": "p_body", "how": "weld", "at": [0, 3]},
                          {"part": "p_body", "how": "weld", "at": [3, 5]}]}
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "b.json", "b2.json", "--plan", "plan.json")
        self.assertEqual(code, 1, "assemble still reports the empty step")
        code, res = self.run_sw("frames", "b2.json", "out", "--no-aw")
        self.assertEqual(code, 0, res)

    def test_assemble_reports_uncovered_pixels(self):
        (self.dir / "b.json").write_text(json.dumps(brief(place=json.loads(json.dumps(PULSE)))))
        plan = {"frames": 4, "regions": {"p_belt": {"rects": [[4, 29, 28, 32]]}},
                "steps": [{"part": "p_belt", "how": "weld", "at": [0, 3]}]}
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "b.json", "b2.json", "--plan", "plan.json")
        self.assertEqual(code, 1)
        self.assertGreater(res["uncovered_pixels"], 0)

    def cottage(self):
        """A 48x48 timber-framed cottage seen from above at an angle: dark posts every 6 px in pale daub walls, a
        thatch roof band, a plank pile at the front left, no grey stone (the footing must still sample the still)."""
        a = np.zeros((48, 48, 4), dtype=np.uint8)
        a[18:41, 8:41] = [210, 190, 150, 255]
        a[18:41, 8:41:6] = [70, 45, 30, 255]
        a[38:41, 8:41] = [70, 45, 30, 255]
        a[6:23, 6:43] = [180, 150, 80, 255]
        a[6:23:3, 6:43:2] = [150, 120, 60, 255]
        a[42:44, 4:9] = [120, 80, 40, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "cottage.png")
        (self.dir / "c.json").write_text(json.dumps({"id": "cottage", "still": "cottage.png", "motion": "raised on site",
                                                     "regions": {}}))
        plan = {"vocabulary": "natural", "frames": 20, "fps": 12,
                "regions": {"roof": {"rects": [[6, 6, 43, 23]]}, "lumber": {"rects": [[4, 42, 9, 44]]}},
                "roof": "roof", "lumber": "lumber",
                "groundBase": {"left": {"x": 6, "y": 38}, "front": {"x": 24, "y": 44}, "right": {"x": 42, "y": 38}},
                "wallHeight": 10, "eave": [[6, 22], [42, 22]], "ridge": [[6, 7], [42, 7]],
                "ladder": [[34, 42], [32, 26]], "rafters": 6}
        (self.dir / "plan.json").write_text(json.dumps(plan))
        return a, plan

    def test_roof_faces_frame_only_the_traced_faces(self):
        def render(extra):
            _, plan = self.cottage()
            plan.update(extra)
            (self.dir / "plan.json").write_text(json.dumps(plan))
            code, res = self.run_sw("assemble", "c.json", "c2.json", "--plan", "plan.json")
            self.assertEqual(code, 0, res)
            code, res = self.run_sw("frames", "c2.json", "out", "--no-aw")
            g = json.loads((self.dir / "out" / "cottage.gates.json").read_text())["place"]
            self.assertTrue(g["pass"], g)
            return self.sheet("cottage-place-20f").copy()

        bare = render({"roofFaces": [[[8, 22], [9, 22], [9, 21], [8, 21]]]})
        face = render({"roofFaces": [[[8, 22], [20, 22], [20, 8], [8, 8]]]})
        grid = render({"rafters": 7})
        cols = lambda sheet: {x % 48 for x in np.nonzero((sheet != bare)[6:18].any(-1).any(0))[0]}
        self.assertTrue(cols(face), "the face draws a frame")
        self.assertLessEqual(max(cols(face)), 21)
        self.assertGreater(max(cols(grid)), 30)

    def test_natural_assemble_builds_up_from_the_ground_and_ends_on_still(self):
        still, plan = self.cottage()
        code, res = self.run_sw("assemble", "c.json", "c2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["vocabulary"], "natural")
        self.assertGreater(res["parts"]["timber"], 0)
        self.assertGreater(res["parts"]["infill"], 0)
        self.assertEqual(res["parts"]["lumber"], 10)
        code, res = self.run_sw("frames", "c2.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "cottage.gates.json").read_text())["place"]
        self.assertTrue(g["pass"], g)
        self.assertTrue(g["rest_frame_identical"])
        self.assertEqual(g["new_colours"], 0)
        sheet = self.sheet("cottage-place-20f")
        frame = [sheet[:, j * 48:(j + 1) * 48] for j in range(20)]
        roof = np.zeros((48, 48), dtype=bool)
        roof[6:23, 6:43] = True
        same = [(fr == still).all(-1) & (still[..., 3] > 0) for fr in frame]
        # frame 0: the plank pile stands; of the walls only a ragged first course (and string in timber colour)
        self.assertTrue(same[0][42:44, 4:9].all())
        self.assertLess(same[0][18:41, 8:41].mean(), 0.1)
        self.assertFalse(same[0][roof].any())
        # the walls rise from the ground: low courses stand before high ones, and before any roof
        low, high = (same[9][34:38, 8:41].mean(), same[9][24:28, 8:41].mean())
        self.assertGreater(low, high)
        self.assertLess(same[9][roof].mean(), 0.05)
        # the roof is laid from the eave up: near the eave first, the ridge last
        mid = next(j for j in range(20) if 0.2 < same[j][roof].mean() < 0.8)
        self.assertGreater(same[mid][19:22, 6:43].mean(), same[mid][7:10, 6:43].mean())
        # built share never falls back
        shares = [same[j][still[..., 3] > 0].mean() for j in range(20)]
        self.assertEqual(shares, sorted(shares))

    def test_natural_site_lines_stay_inside_the_finished_silhouette(self):
        still, plan = self.cottage()
        empty = still[..., 3] == 0
        code, res = self.run_sw("assemble", "c.json", "c2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        self.run_sw("frames", "c2.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "cottage.gates.json").read_text())["place"]
        self.assertEqual(g["drawn_outside_silhouette"], 0)
        self.assertTrue(g["pass"], g)
        sheet = self.sheet("cottage-place-20f")
        for j in range(20):
            self.assertFalse((sheet[:, j * 48:(j + 1) * 48, 3] > 0)[empty].any(), j)
        # unclipped, the string, ladder and rafters run out over empty ground and sky, and the gate fails
        plan["clip"] = False
        (self.dir / "plan.json").write_text(json.dumps(plan))
        self.run_sw("assemble", "c.json", "c3.json", "--plan", "plan.json")
        self.run_sw("frames", "c3.json", "out3", "--no-aw")
        g = json.loads((self.dir / "out3" / "cottage.gates.json").read_text())["place"]
        self.assertGreater(g["drawn_outside_silhouette"], 0)
        self.assertFalse(g["pass"])

    def test_upgrade_gates_fragments_and_rafters_outside_both_silhouettes(self):
        still, plan = self.cottage()
        old = np.zeros((48, 48, 4), dtype=np.uint8)
        old[30:41, 20:28] = [90, 110, 160, 255]  # small, so the new roof's rafters cross sky it does not cover
        Image.fromarray(old, "RGBA").save(self.dir / "old.png")
        plan.update({"before": str(self.dir / "old.png"), "timeline": {"stakes": [0, 0]}})
        (self.dir / "plan.json").write_text(json.dumps(plan))
        self.run_sw("assemble", "c.json", "c2.json", "--plan", "plan.json")
        self.run_sw("frames", "c2.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "cottage.gates.json").read_text())["place"]
        self.assertEqual(g["detached_pixels_late"], 0)
        self.assertTrue(g["pass"], g)
        # a cap below the count fails; no cap only reports
        with unittest.mock.patch.object(sw, "_detached_pixels", return_value=7):
            c2 = json.loads((self.dir / "c2.json").read_text())
            spr = sw.Sprite(c2, self.dir, self.dir)
            anim = c2["animations"]["place"]
            fr = sw.build_frames(spr, anim)
            ri = sw.rest_index("place", anim)
            self.assertEqual(sw.gates(spr, anim, fr, ri)["detached_pixels_late"], 7)
            self.assertTrue(sw.gates(spr, anim, fr, ri)["pass"])
            self.assertFalse(sw.gates(spr, dict(anim, max_detached_pixels=0), fr, ri)["pass"])
        # unclipped rafters leave both silhouettes
        plan["clip"] = False
        (self.dir / "plan.json").write_text(json.dumps(plan))
        self.run_sw("assemble", "c.json", "c3.json", "--plan", "plan.json")
        self.run_sw("frames", "c3.json", "out3", "--no-aw")
        g = json.loads((self.dir / "out3" / "cottage.gates.json").read_text())["place"]
        self.assertGreater(g["drawn_outside_silhouette"], 0)
        self.assertFalse(g["pass"])

    def test_detached_pixels_counts_new_scraps_only(self):
        still = np.zeros((20, 20, 4), dtype=np.uint8)
        still[10:18, 2:18] = [100, 100, 100, 255]
        still[2, 2] = [100, 100, 100, 255]  # a lone pixel the still itself paints is not a scrap
        f = still.copy()
        self.assertEqual(sw._detached_pixels(f, still), 0)
        f[3:5, 10:12] = [200, 0, 0, 255]
        self.assertEqual(sw._detached_pixels(f, still), 4)

    def test_stack_makes_a_shift_carry_the_scroll(self):
        def strip(stack):
            shift = {"effect": "shift", "part": "belt", "region": "body", "by": [0, -1], "curve": [0, 1, 1, 0]}
            if stack:
                shift["stack"] = True
            b = brief(run={"frames": 4, "focal": "body", "noticeable": {"share": 0}, "tracks": [
                {"effect": "scroll", "region": "belt", "period": 4, "curve": [0, 0.25, 0.5, 0]}, shift]})
            self.frames(b)
            return self.sheet("machine-run-4f")[:, 32:64]
        plain, stacked = strip(False), strip(True)
        # frame 1: belt rows 29 to 30 land on 28 to 29. From the still without stack, scrolled by one px with it.
        s = np.array(self.still)
        self.assertTrue((plain[28, 4:28] == s[29, 4:28]).all())
        self.assertFalse((stacked[28, 4:28] == s[29, 4:28]).all())
        self.assertTrue((stacked[28, 5:28] == s[29, 4:27]).all())


    def test_natural_upgrade_builds_over_the_old_still_and_wipes_it_from_the_ground_up(self):
        still, plan = self.cottage()
        old = np.zeros((48, 48, 4), dtype=np.uint8)
        old[2:41, 12:36] = [90, 110, 160, 255]  # a taller, narrower old building in colours the new still lacks
        Image.fromarray(old, "RGBA").save(self.dir / "old.png")
        plan.update({"before": "old.png", "scaffold": "walls", "timeline": {"stakes": [0, 0]}})
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "c.json", "c2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        self.run_sw("frames", "c2.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "cottage.gates.json").read_text())["place"]
        self.assertTrue(g["pass"], g)
        sheet = self.sheet("cottage-place-20f")
        fr = [sheet[:, j * 48:(j + 1) * 48] for j in range(20)]
        blue = [((f[..., :3] == [90, 110, 160]).all(-1) & (f[..., 3] > 0)) for f in fr]
        self.assertGreater(blue[0].sum(), 0.98 * (old[..., 3] > 0).sum())
        # never taken down: while most of it shows, its top above the new roof is still there
        for j in range(20):
            if blue[j].sum() > 0.3 * blue[0].sum():
                self.assertTrue(blue[j][2:6].any(), j)
        # the scaffold's back half stands behind it: with the scaffold up and the build not started, only the front
        # poles and ledgers cross it
        up = next(j for j in range(20) if (fr[j][..., 3] > 0)[still[..., 3] == 0].sum() > 20)
        self.assertGreater(blue[up][4:30].sum(), 0.85 * blue[0][4:30].sum())
        # the back half of the new work (back footing, string, corner post, plates) stands behind the old building:
        # against the same strip with the footing held back, the early frames differ over the old one only in front
        plan["timeline"] = {"stakes": [0, 0], "footing": [12, 13]}
        (self.dir / "plan.json").write_text(json.dumps(plan))
        self.run_sw("assemble", "c.json", "c3.json", "--plan", "plan.json")
        self.run_sw("frames", "c3.json", "out3", "--no-aw")
        bare = self.sheet("cottage-place-20f", "out3")
        early = range(1, 4)  # footing laid, walls not started
        diff = [(fr[j] != bare[:, j * 48:(j + 1) * 48]).any(-1) for j in early]
        self.assertTrue(any(d.any() for d in diff))
        for d in diff:
            ys, xs = np.nonzero(d & (old[..., 3] > 0))
            self.assertFalse(len(ys) and ys.min() < 38, list(zip(ys, xs))[:6])
        # never a hole: wherever the new building is not up yet, the old one still shows
        for j in range(19):
            self.assertFalse(((fr[j][..., 3] == 0) & (old[..., 3] > 0) & (still[..., 3] > 0)).any(), j)
        # what sticks out past the new building is wiped by the end, and the strip ends on the new still
        self.assertFalse((blue[-2] & (still[..., 3] == 0)).any())
        self.assertTrue((fr[-1] == still).all())

    def test_natural_walls_scaffold_follows_the_square_footprint_and_stays_light(self):
        still, plan = self.cottage()
        empty = still[..., 3] == 0
        drawn = {}
        for shape in ("walls", "ring"):
            plan["scaffold"] = shape
            (self.dir / "plan.json").write_text(json.dumps(plan))
            code, res = self.run_sw("assemble", "c.json", f"c-{shape}.json", "--plan", "plan.json")
            self.assertEqual(code, 0, res)
            self.run_sw("frames", f"c-{shape}.json", f"out-{shape}", "--no-aw")
            g = json.loads((self.dir / f"out-{shape}" / "cottage.gates.json").read_text())["place"]
            self.assertTrue(g["pass"], g)
            sheet = self.sheet("cottage-place-20f", f"out-{shape}")
            drawn[shape] = [(sheet[:, j * 48:(j + 1) * 48, 3] > 0) & empty for j in range(20)]
            self.assertFalse(drawn[shape][-1].any())
        # the walls scaffold hugs the diamond: at its peak it covers less open ground than the ring round it
        peak = max(range(20), key=lambda j: drawn["walls"][j].sum())
        self.assertGreater(drawn["walls"][peak].sum(), 10)
        self.assertLess(drawn["walls"][peak].sum(), drawn["ring"][peak].sum())
        # and it is open work, poles and ledgers with gaps, not a boarded wall: under half of its own box is drawn
        ys, xs = np.nonzero(drawn["walls"][peak])
        box = (ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1)
        self.assertLess(drawn["walls"][peak].sum() / box, 0.5)

    def test_natural_ring_scaffold_goes_up_first_hides_the_build_and_comes_down(self):
        still, plan = self.cottage()
        empty = still[..., 3] == 0
        plan["scaffold"] = "ring"
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "c.json", "c2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        self.run_sw("frames", "c2.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "cottage.gates.json").read_text())["place"]
        self.assertTrue(g["pass"], g)
        self.assertTrue(g["rest_frame_identical"])
        self.assertEqual(g["new_colours"], 0)
        sheet = self.sheet("cottage-place-20f")
        frame = [sheet[:, j * 48:(j + 1) * 48] for j in range(20)]
        outside = [int(((fr[..., 3] > 0) & empty).sum()) for fr in frame]
        # the scaffold stands outside the finished silhouette early on, then is gone by the last frame
        self.assertGreater(max(outside[:6]), 20)
        self.assertEqual(outside[-1], 0)
        self.assertLess(outside[-2], max(outside))
        # mid-build the front walls are mostly hidden behind the boards: fewer still pixels show than without it
        same = [(fr == still).all(-1) & (still[..., 3] > 0) for fr in frame]
        plan.pop("scaffold")
        (self.dir / "plan.json").write_text(json.dumps(plan))
        self.run_sw("assemble", "c.json", "c3.json", "--plan", "plan.json")
        self.run_sw("frames", "c3.json", "out3", "--no-aw")
        bare = self.sheet("cottage-place-20f", "out3")
        bare = [(bare[:, j * 48:(j + 1) * 48] == still).all(-1) & (still[..., 3] > 0) for j in range(20)]
        front = np.zeros((48, 48), dtype=bool)
        front[30:41, 8:41] = True
        self.assertLess(same[12][front].mean(), bare[12][front].mean())

    def cabin(self, logs=True):
        """The cottage as a log cabin: pale logs with a dark seam every 3 rows, a roof of boards; `logs` sets the
        plan's `walls: "logs"` and `roofOrder: "boards"`."""
        still, plan = self.cottage()
        a = still.copy()
        a[23:41, 8:41] = [205, 170, 120, 255]
        a[23:41:3, 8:41] = [80, 55, 35, 255]
        a[6:23, 6:43] = [150, 115, 75, 255]
        a[6:23, 6:43:3] = [120, 90, 55, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "cottage.png")
        if logs:
            plan.update({"walls": "logs", "course": 3, "roofOrder": "boards", "board": 3})
        (self.dir / "plan.json").write_text(json.dumps(plan))
        return a, plan

    def built(self, still, name, out):
        sheet = self.sheet(name, out)
        return [(sheet[:, j * 48:(j + 1) * 48] == still).all(-1) & (still[..., 3] > 0) for j in range(20)]

    def test_natural_logs_lay_whole_courses_and_boards_from_the_front(self):
        still, plan = self.cabin()
        code, res = self.run_sw("assemble", "c.json", "c2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        self.run_sw("frames", "c2.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "cottage.gates.json").read_text())["place"]
        self.assertTrue(g["pass"], g)
        self.assertEqual(g["drawn_outside_silhouette"], 0)
        same = self.built(still, "cottage-place-20f", "out")
        walls = np.zeros((48, 48), dtype=bool)
        walls[23:41, 8:41] = True
        seam = walls & (still[..., 0] < 100)
        log = walls & ~seam
        # a log wall rises seam and log together: its dark seams never stand ahead of its logs
        for j in range(20):
            self.assertLess(abs(same[j][seam].mean() - same[j][log].mean()), 0.2, j)
        # the two faces in turn: the left face's course goes down before the right face's
        left, right = walls & (np.arange(48) < 24)[None, :], walls & (np.arange(48) >= 24)[None, :]
        self.assertTrue(any(same[j][left].mean() > same[j][right].mean() + 0.05 for j in range(20)))
        # boards from the front rake back, each whole from eave to ridge
        roof = np.zeros((48, 48), dtype=bool)
        roof[6:23, 6:43] = True
        mid = [j for j in range(20) if 0.2 < same[j][roof].mean() < 0.8]
        self.assertTrue(mid)
        for j in mid:
            cols = same[j][6:23, 6:43]
            self.assertTrue(((cols.all(0)) | (~cols.any(0))).all(), j)
            done = cols.all(0)
            self.assertTrue(done[0] and not done[-1], j)
            self.assertEqual(list(done), sorted(done, reverse=True), j)
        shares = [same[j][still[..., 3] > 0].mean() for j in range(20)]
        self.assertEqual(shares, sorted(shares))
        # the timber-frame order on the same cabin raises the dark seams first
        self.cabin(logs=False)
        self.run_sw("assemble", "c.json", "c3.json", "--plan", "plan.json")
        self.run_sw("frames", "c3.json", "out3", "--no-aw")
        same = self.built(still, "cottage-place-20f", "out3")
        self.assertTrue(any(same[j][seam].mean() > same[j][log].mean() + 0.3 for j in range(20)))

    def pit(self):
        """A 48x48 quarry seen from above at an angle: a grey stone rim round a sandy floor, a brown pole standing
        on the floor."""
        yy, xx = np.mgrid[0:48, 0:48]
        r = np.hypot((xx - 24) / 22, (yy - 26) / 14)
        a = np.zeros((48, 48, 4), dtype=np.uint8)
        a[r <= 1] = [150, 150, 145, 255]
        a[(r <= 1) & ((xx // 3 + yy // 3) % 2 == 0)] = [110, 110, 115, 255]
        a[r <= 0.6] = [215, 190, 140, 255]
        a[14:28, 30:32] = [110, 70, 35, 255]
        Image.fromarray(a, "RGBA").save(self.dir / "pit.png")
        (self.dir / "p.json").write_text(json.dumps({"id": "pit", "still": "pit.png", "motion": "dug on site",
                                                     "regions": {}}))
        plan = {"vocabulary": "natural", "frames": 20, "walls": "pit", "course": 3,
                "regions": {"floor": {"poly": [[10, 26], [14, 19], [24, 17], [34, 19], [38, 26], [34, 33], [24, 35], [14, 33]]},
                            "props": {"polys": [[[29, 13], [33, 13], [33, 28], [29, 28]]]}},
                "floor": "floor", "props": "props",
                "groundBase": {"left": {"x": 2, "y": 26}, "front": {"x": 24, "y": 40}, "right": {"x": 46, "y": 26}},
                "wallHeight": 4}
        (self.dir / "plan.json").write_text(json.dumps(plan))
        return a, r

    def test_natural_pit_digs_the_floor_then_rings_the_rim_then_props(self):
        still, r = self.pit()
        code, res = self.run_sw("assemble", "p.json", "p2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        self.assertGreater(res["parts"]["floor"], 0)
        self.assertGreater(res["parts"]["props"], 0)
        self.assertEqual(res["parts"]["roof"], 0)
        self.run_sw("frames", "p2.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "pit.gates.json").read_text())["place"]
        self.assertTrue(g["pass"], g)
        self.assertEqual(g["drawn_outside_silhouette"], 0)
        same = self.built(still, "pit-place-20f", "out")
        yy, xx = np.mgrid[0:48, 0:48]
        prop = (yy >= 14) & (yy < 28) & (xx >= 30) & (xx < 32)
        floor = (r <= 0.5) & ~((yy >= 13) & (yy < 28) & (xx >= 29) & (xx < 33))
        rim = (r > 0.65) & (r <= 1)
        front, back = rim & (yy > 30), rim & (yy < 20)
        # the floor is dug before the rim stands, from the middle out
        j = next(j for j in range(20) if same[j][floor].mean() > 0.9)
        self.assertLess(same[j][rim].mean(), 0.5)
        k = next(j for j in range(20) if 0.2 < same[j][floor].mean() < 0.8)
        centre = floor & (r < 0.25)
        self.assertGreater(same[k][centre].mean(), same[k][floor & (r > 0.4)].mean())
        # the rim goes round from the front corner to the back
        mid = [j for j in range(20) if 0.2 < same[j][rim].mean() < 0.8]
        self.assertTrue(mid)
        self.assertTrue(all(same[j][front].mean() >= same[j][back].mean() for j in mid))
        # props last: none until the rim is nearly done, and bottom up
        self.assertTrue(all(same[j][rim].mean() > 0.8 for j in range(20) if same[j][prop].any()))
        # before it goes up a prop leaves no hole: its pixels show the floor and rim laid round it
        sheet = self.sheet("pit-place-20f", "out")
        j = next(j for j in range(20) if same[j][floor].mean() > 0.85 and same[j][rim].mean() > 0.94 and not same[j][prop].any())
        self.assertTrue((sheet[:, j * 48:(j + 1) * 48, 3] > 0)[prop].all(), j)
        p = next(j for j in range(20) if 0.2 < same[j][prop].mean() < 0.8)
        self.assertGreater(same[p][prop & (yy > 22)].mean(), same[p][prop & (yy < 18)].mean())
        shares = [same[j][still[..., 3] > 0].mean() for j in range(20)]
        self.assertEqual(shares, sorted(shares))
        # a pit needs its floor; it does not need a roof, eave or ridge
        plan = json.loads((self.dir / "plan.json").read_text())
        del plan["floor"]
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "p.json", "p3.json", "--plan", "plan.json")
        self.assertEqual(code, 1)
        self.assertIn("floor", json.dumps(res))

    def test_natural_pit_prop_ground_clear_leaves_a_waiting_prop_empty(self):
        still, r = self.pit()
        plan = json.loads((self.dir / "plan.json").read_text())
        plan["propGround"] = "clear"
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "p.json", "p2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        self.run_sw("frames", "p2.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "pit.gates.json").read_text())["place"]
        self.assertTrue(g["pass"], g)
        same = self.built(still, "pit-place-20f", "out")
        sheet = self.sheet("pit-place-20f", "out")
        yy, xx = np.mgrid[0:48, 0:48]
        prop = (yy >= 14) & (yy < 28) & (xx >= 30) & (xx < 32)
        rim = (r > 0.65) & (r <= 1)
        # with the floor and rim laid but the prop not yet up, its pixels are empty, not the ground grown in
        j = next(j for j in range(20) if same[j][rim].mean() > 0.94 and not same[j][prop].any())
        self.assertFalse((sheet[:, j * 48:(j + 1) * 48, 3] > 0)[prop].any(), j)
        self.assertTrue(same[19][prop].all())

    def test_natural_pit_prop_order_each_raises_props_one_after_another(self):
        still, r = self.pit()
        still[14:28, 16:18] = [110, 70, 35, 255]
        Image.fromarray(still, "RGBA").save(self.dir / "pit.png")
        plan = json.loads((self.dir / "plan.json").read_text())
        plan["regions"]["pole2"] = {"polys": [[[15, 13], [19, 13], [19, 28], [15, 28]]]}
        plan["props"] = ["props", "pole2"]
        plan["propOrder"] = "each"
        plan["propGround"] = "clear"
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "p.json", "p2.json", "--plan", "plan.json")
        self.assertEqual(code, 0, res)
        self.run_sw("frames", "p2.json", "out", "--no-aw")
        g = json.loads((self.dir / "out" / "pit.gates.json").read_text())["place"]
        self.assertTrue(g["pass"], g)
        same = self.built(still, "pit-place-20f", "out")
        yy, xx = np.mgrid[0:48, 0:48]
        first = (yy >= 14) & (yy < 28) & (xx >= 30) & (xx < 32)
        second = (yy >= 14) & (yy < 28) & (xx >= 16) & (xx < 18)
        # the second prop does not start until the first stands whole, and both end up built
        started = [j for j in range(20) if same[j][second].any()]
        self.assertTrue(started)
        self.assertTrue(same[started[0]][first].all(), started[0])
        self.assertTrue(any(0 < same[j][first].mean() < 1 and not same[j][second].any() for j in range(20)))
        self.assertTrue(same[19][first].all() and same[19][second].all())
        # "propGround" as a list clears only the props it names: the second waits empty, the first shows ground
        plan["propGround"] = ["pole2"]
        (self.dir / "plan.json").write_text(json.dumps(plan))
        self.run_sw("assemble", "p.json", "p2.json", "--plan", "plan.json")
        self.run_sw("frames", "p2.json", "out2", "--no-aw")
        same = self.built(still, "pit-place-20f", "out2")
        sheet = self.sheet("pit-place-20f", "out2")
        j = max(j for j in range(20) if not same[j][first].any())
        alpha = sheet[:, j * 48:(j + 1) * 48, 3] > 0
        self.assertTrue(alpha[first].all(), j)
        self.assertFalse(alpha[second].any(), j)

    def test_natural_assemble_needs_the_geometry(self):
        self.cottage()
        plan = json.loads((self.dir / "plan.json").read_text())
        del plan["eave"]
        (self.dir / "plan.json").write_text(json.dumps(plan))
        code, res = self.run_sw("assemble", "c.json", "c2.json", "--plan", "plan.json")
        self.assertEqual(code, 1)
        self.assertIn("eave", json.dumps(res))

    def test_mask_reports_empty_region(self):
        b = brief(use=PULSE)
        b["regions"]["nothing"] = {"rects": [[0, 0, 2, 2]]}  # sky is transparent, so opaque-only gives 0 pixels
        (self.dir / "b.json").write_text(json.dumps(b))
        code, res = self.run_sw("mask", "b.json", "mask.png")
        self.assertEqual(code, 1)
        self.assertEqual(res["empty_regions"], ["nothing"])
        self.assertTrue((self.dir / "mask.png").is_file())

    def test_grid_contact_pack(self):
        code, res = self.run_sw("grid", "machine.png", "grid.png", "--zoom", "4")
        self.assertEqual((code, res["size"]), (0, [32, 32]))
        code, res = self.run_sw("pack", "sheet.png", "machine.png", "machine.png", "machine.png")
        self.assertEqual(res["frames"], 3)
        code, res = self.run_sw("contact", "sheet.png", "c.png", "--frames", "3")
        self.assertEqual(res["frame_size"], [32, 32])
        Image.new("RGBA", (8, 8)).save(self.dir / "small.png")
        code, res = self.run_sw("pack", "bad.png", "machine.png", "small.png")
        self.assertEqual(code, 1)

    def test_atlas_packs_mixed_sizes_with_extruded_edges(self):
        Image.new("RGBA", (8, 8), (255, 0, 0, 255)).save(self.dir / "small.png")
        Image.new("RGBA", (20, 12), (0, 0, 255, 255)).save(self.dir / "wide.png")
        code, res = self.run_sw("atlas", "at.png", "machine.png", "small.png", "wide.png", "--max", "64")
        self.assertEqual((code, res["sprites"]), (0, 3))
        data = json.loads((self.dir / "at.json").read_text())
        sheet = np.array(Image.open(self.dir / "at.png").convert("RGBA"))
        f = data["frames"]["small.png"]["frame"]
        self.assertEqual((f["w"], f["h"]), (8, 8))
        self.assertEqual(tuple(sheet[f["y"] - 1, f["x"]]), (255, 0, 0, 255))  # extruded edge, not a gap
        code, res = self.run_sw("atlas", "two.png", "machine.png", "small.png", "wide.png", "--max", "40")
        self.assertEqual((code, len(res["pages"])), (0, 2))
        code, res = self.run_sw("atlas", "no.png", "machine.png", "--max", "16")
        self.assertEqual(code, 1)

    def test_review_page_lists_and_hides_decided(self):
        self.frames(brief(use=PULSE))
        code, page = self.run_sw("review", ".", "--print-page")
        self.assertIn('data-key="machine/use"', page)
        (self.dir / "picks.json").write_text(json.dumps({"items": {"machine/use": {"pick": "keep"}}}))
        code, page = self.run_sw("review", ".", "--print-page")
        self.assertNotIn('data-key="machine/use"', page)
        (self.dir / "review-extra.json").write_text(json.dumps([{"key": "still/x", "title": "x", "kind": "choose",
                                                                  "choices": [{"value": "s1", "src": "machine.png"}]}]))
        code, page = self.run_sw("review", ".", "--print-page")
        self.assertIn('data-key="still/x"', page)

    def test_review_links(self):
        self.frames(brief(use=PULSE))
        code, page = self.run_sw("review", ".", "--print-page")
        self.assertNotIn("<nav class=links>", page)
        code, page = self.run_sw("review", ".", "--print-page", "--link", "http://127.0.0.1:9/sessions", "Questions <inbox>",
                                 "--link", "http://127.0.0.1:9/", "Set")
        self.assertIn('<nav class=links><a href="http://127.0.0.1:9/sessions">Questions &lt;inbox&gt;</a>'
                      '<a href="http://127.0.0.1:9/">Set</a></nav>', page)

    def test_review_full_size_and_info_items(self):
        # paintings must not get the sprite's 3x pixel zoom, and an info card has a note but no pick buttons
        (self.dir / "review-extra.json").write_text(json.dumps([
            {"key": "scene/pick", "title": "pick", "kind": "choose", "display": "full",
             "choices": [{"value": "A", "src": "a.jpg"}]},
            {"key": "scene/why", "title": "why", "kind": "info", "display": "full", "text": ["context"],
             "images": ["b.jpg"]},
            {"key": "still/x", "title": "x", "kind": "choose", "choices": [{"value": "s1", "src": "m.png"}]}]))
        code, page = self.run_sw("review", ".", "--print-page")
        self.assertIn('class="cand full" data-v="A"', page)
        self.assertIn('class="cand" data-v="s1"', page)
        self.assertIn(".cand.full img{image-rendering:auto;zoom:1", page)
        why = page.split('data-key="scene/why"')[1].split("</section>")[0]
        self.assertIn('class="anim full" src="b.jpg"', why)
        self.assertNotIn("data-v=keep", why)
        self.assertIn('class=note', why)

    def test_review_refuses_a_busy_port(self):
        import socket
        # the holder reuses its address the way http.server does, so a careless second bind would succeed
        holder = socket.socket()
        holder.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        holder.bind(("127.0.0.1", 0))
        holder.listen()
        try:
            code, res = self.run_sw("review", ".", "--port", holder.getsockname()[1])
        finally:
            holder.close()
        self.assertEqual(code, 1, res)
        self.assertIn("in use", res["error"])

    def test_review_takes_and_legacy_gates(self):
        # batch/<id>/brief.json + out/, and a "build" take that changes place but leaves use byte-identical
        sprite = self.dir / "machine"
        sprite.mkdir()
        b = brief(use=PULSE, place=json.loads(json.dumps(PULSE)))
        b["animations"]["place"]["rest"] = "last"
        b["animations"]["place"]["tracks"][0]["curve"] = [1, 1, 0.6, 0.3, 0.1, 0]
        b["still"] = "../machine.png"
        (sprite / "brief.json").write_text(json.dumps(b))
        self.run_sw("frames", "machine/brief.json", "machine/out", "--no-aw", "--root", "machine")
        sw._CACHE.clear()
        self.run_sw("buildup", "machine/brief.json", "machine/brief-build.json", "--frames", "4")
        self.run_sw("frames", "machine/brief-build.json", "machine/out-build", "--no-aw", "--root", "machine")
        code, page = self.run_sw("review", ".", "--print-page")
        keys = sorted(set(__import__("re").findall(r'data-key="([^"]+)"', page)))
        self.assertEqual(keys, ["machine/place", "machine/place-build", "machine/use"])
        # a gates file written before 0.1.0: cardId, no frames field
        g = json.loads((sprite / "out" / "machine.gates.json").read_text())
        g["cardId"] = g.pop("id")
        for k in ("use", "place"):
            g[k].pop("frames")
        (sprite / "out" / "machine.gates.json").write_text(json.dumps(g))
        code, page = self.run_sw("review", ".", "--print-page")
        self.assertIn('data-key="machine/use"', page)
        self.assertIn("use (6 frames)", page)

    def test_doctor(self):
        code, res = self.run_sw("doctor")
        self.assertEqual(code, 0)
        self.assertIn("buildup", res["effects"])


class TestReviewPicks(Base):
    """What a save on the review page does to the picks file that is already there, through the real server."""
    GOOD = json.dumps({"items": {f"old/{i}": {"pick": "keep"} for i in range(4)}}, indent=2)

    def setUp(self):
        super().setUp()
        self.picks = self.dir / "picks.json"

    def serve(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        p = subprocess.Popen([sys.executable, str(SW), "review", str(self.dir), "--port", str(port)],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(p.stderr.close)
        self.addCleanup(p.stdout.close)
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        return json.loads(p.stdout.readline())["url"]

    def post(self, url, data):
        req = urllib.request.Request(url + "picks", data=json.dumps(data).encode())
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            with e:
                return e.code, e.read().decode()

    def warning(self, url):
        with urllib.request.urlopen(url, timeout=30) as r:
            return r.read().decode().partition("<div id=warn role=alert>")[2].partition("</div>")[0]

    def items(self):
        return json.loads(self.picks.read_text(encoding="utf-8"))["items"]

    def leftovers(self):
        return sorted(p.name for p in self.dir.glob("picks.json?*"))

    def test_missing_file_and_round_trip_say_nothing(self):
        url = self.serve()
        self.assertEqual(self.warning(url), "")
        self.assertEqual(self.post(url, {"a": {"pick": "keep"}}), (204, ""))
        self.assertEqual(self.post(url, {"b": {"pick": "redo", "note": "é"}}), (204, ""))
        self.assertEqual(self.items(), {"a": {"pick": "keep"}, "b": {"pick": "redo", "note": "é"}})
        self.assertEqual((self.warning(url), self.leftovers()), ("", []))

    def test_damaged_file_is_kept_and_the_page_says_so(self):
        url = self.serve()
        for n, bad in enumerate([self.GOOD[:-30], "", "[1]", '{"items": ["a"]}', '{"items": {"a": "keep"}}'], 1):
            with self.subTest(bad=bad[-20:]):
                self.picks.write_text(bad, encoding="utf-8")
                self.assertIn("damaged", self.warning(url))
                self.assertEqual(self.picks.read_text(encoding="utf-8"), bad)  # looking changes nothing
                before = set(self.leftovers())
                code, said = self.post(url, {"new": {"pick": "keep"}})
                (kept,) = set(self.leftovers()) - before
                self.assertEqual((code, len(self.leftovers())), (200, n))  # never over an earlier one
                self.assertIn(kept, said)
                self.assertEqual((self.dir / kept).read_text(encoding="utf-8"), bad)
                self.assertEqual(self.items(), {"new": {"pick": "keep"}})
                self.assertEqual(self.warning(url), "")

    def test_unreadable_file_refuses_the_save(self):
        self.picks.mkdir()  # reading a folder is an OSError on every system
        url = self.serve()
        self.assertIn("could not be read", self.warning(url))
        code, said = self.post(url, {"new": {"pick": "keep"}})
        self.assertEqual(code, 503)
        self.assertIn("click again", said)
        self.assertTrue(self.picks.is_dir())
        self.assertEqual(self.leftovers(), [])

    def test_failed_write_leaves_the_old_file(self):
        for text in (self.GOOD, self.GOOD[:-30]):
            self.picks.write_text(text, encoding="utf-8")
            with unittest.mock.patch.object(sw.os, "replace", side_effect=OSError("disk")):
                with self.assertRaises(OSError):
                    sw.save_picks(self.picks, {"new": {"pick": "keep"}})
            self.assertEqual((self.picks.read_text(encoding="utf-8"), self.leftovers()), (text, []))

    def test_saves_at_the_same_moment_all_land(self):
        self.picks.write_text(self.GOOD, encoding="utf-8")
        url = self.serve()
        start = threading.Barrier(100)  # more than a listening socket queues by default

        def save(i):
            start.wait(60)
            return self.post(url, {f"new/{i}": {"pick": "keep"}})[0]

        with ThreadPoolExecutor(100) as pool:
            codes = list(pool.map(save, range(100)))
        self.assertEqual(set(codes), {204})
        self.assertEqual(len(self.items()), 104)


class TestRound2Gates(Base):
    """Animation gates and the arc option from the 2026-10-25 book pass."""

    def make(self, anim, extra=None):
        b = brief(x=anim)
        b["regions"].update(extra or {})
        s = sw.Sprite(b, str(self.dir))
        return s, sw.build_frames(s, anim)

    def test_a_lone_blinking_pixel_is_flicker_and_a_blinking_block_is_not(self):
        blink = [0, 1, 0, 1, 0, 0]
        dot = {"frames": 6, "focal": "dot", "tracks": [{"effect": "pulse", "region": "dot", "hot": [255, 240, 200],
                                                         "strength": 1.0, "curve": blink}]}
        s, frames = self.make(dot, {"dot": {"rects": [[9, 15, 10, 16]]}})
        g = sw.gates(s, dot, frames, 0)
        self.assertEqual(g["flicker_pixels"], 1)
        self.assertEqual(g["flicker_at"], [[9, 15]])
        self.assertTrue(g["pass"])  # reported, not failed, unless the brief sets a limit
        dot["max_flicker_pixels"] = 0
        self.assertFalse(sw.gates(s, dot, frames, 0)["pass"])
        lamp = json.loads(json.dumps(PULSE))
        lamp["tracks"][0]["curve"] = blink
        s, frames = self.make(lamp)
        self.assertEqual(sw.gates(s, lamp, frames, 0)["flicker_pixels"], 0)

    def test_uneven_scroll_cadence_is_reported(self):
        for n, uneven in ((3, True), (4, False)):
            anim = {"frames": n, "tracks": [{"effect": "scroll", "region": "belt", "period": 4,
                                             "curve": [j / n for j in range(n)]}]}
            s, frames = self.make(anim)
            g = sw.gates(s, anim, frames, None)
            self.assertEqual("cadence_uneven" in g, uneven, g.get("cadence_uneven"))
        self.assertEqual(g.get("cadence_uneven"), None)
        anim = {"frames": 3, "tracks": [{"effect": "scroll", "region": "belt", "period": 4, "curve": [0, 1 / 3, 2 / 3]}]}
        s, frames = self.make(anim)
        self.assertEqual(sw.gates(s, anim, frames, None)["cadence_uneven"][0]["steps"], [1, 2])

    def test_twos_beside_ones_is_cadence_mixed(self):
        def anim(ca, cb, rb):
            tr = lambda r, c: {"effect": "pulse", "region": r, "hot": [255, 240, 200], "strength": 1.0, "curve": c}
            return {"frames": 8, "focal": "a", "tracks": [tr("a", ca), tr(rb, cb)]}
        twos, ones = [0, 0, 1, 1, 0, 0, 1, 1], [0, 1, 0, 1, 0, 1, 0, 1]
        extra = {"a": {"rects": [[5, 14, 8, 18]]}, "b": {"rects": [[8, 14, 11, 18]]},
                 "far": {"rects": [[24, 2, 27, 5]]}}
        x = anim(twos, ones, "b")
        s, frames = self.make(x, extra)
        g = sw.gates(s, x, frames, 0)
        self.assertEqual(g["cadence_mixed"], [{"twos_track": 0, "ones_track": 1}])
        for ca, rb in ((ones, "b"), (twos, "far")):
            x = anim(ca, ones, rb)
            s, frames = self.make(x, extra)
            self.assertNotIn("cadence_mixed", sw.gates(s, x, frames, 0))

    def test_contact_frame_puts_the_sound_one_frame_later(self):
        x = json.loads(json.dumps(PULSE))
        s, frames = self.make(x)
        self.assertNotIn("sound_frame", sw.gates(s, x, frames, 0))
        x["contact_frame"] = 2
        g = sw.gates(s, x, frames, 0)
        self.assertEqual((g["contact_frame"], g["sound_frame"]), (2, 3))
        x["sound_frame"] = 2  # a flash-synced hit names its own frame
        self.assertEqual(sw.gates(s, x, frames, 0)["sound_frame"], 2)
        x.pop("sound_frame")
        x["contact_frame"] = 5
        self.assertTrue(sw.gates(s, x, frames, 0)["sound_frame_out_of_range"])

    def test_sound_before_contact_is_flagged(self):
        x = json.loads(json.dumps(PULSE))
        s, frames = self.make(x)
        x["contact_frame"] = 2
        self.assertNotIn("sound_before_contact", sw.gates(s, x, frames, 0))
        x["sound_frame"] = 1
        self.assertTrue(sw.gates(s, x, frames, 0)["sound_before_contact"])

    def test_dead_hold_reports_long_identical_runs(self):
        x = json.loads(json.dumps(PULSE))
        s, frames = self.make(x)
        lit = next(f for f in frames if (f != frames[0]).any())
        other = lit.copy()
        other[0, 0, 0] ^= 1  # a 1 px drift during the hold
        held = [frames[0]] + [lit] * 9 + [frames[0]]
        self.assertEqual(sw.gates(s, x, held, 0)["dead_hold"], 9)
        drift = [frames[0]] + [lit] * 4 + [other] * 4 + [frames[0]]
        self.assertNotIn("dead_hold", sw.gates(s, x, drift, 0))

    def test_cycle_same_silhouette(self):
        x = json.loads(json.dumps(PULSE))
        s, _ = self.make(x)
        def body(dx, foot):
            f = np.zeros((s.h, s.w, 4), np.uint8)
            f[4:20, 6 + dx:16 + dx] = [200, 80, 40, 255]
            f[20, foot] = [200, 80, 40, 255]
            return f
        strobe = [body(0, 6), body(0, 8), body(0, 10), body(0, 12)]  # only a foot moves: masks nearly equal
        self.assertTrue(sw.gates(s, x, strobe, None)["cycle_same_silhouette"])
        varied = [body(0, 6), body(3, 9), body(6, 12), body(9, 15)]
        self.assertNotIn("cycle_same_silhouette", sw.gates(s, x, varied, None))
        glow = [self.still.copy() for _ in range(4)]
        self.assertNotIn("cycle_same_silhouette", sw.gates(s, x, glow, None))

    def test_rigid_part_moves_without_reshaping(self):
        x = {"frames": 3, "tracks": [{"effect": "shift", "part": "arm", "region": "armzone", "by": [0, -2],
                                      "curve": [0, 0.5, 1]}]}
        s, frames = self.make(x, {"arm": {"rects": [[14, 8, 17, 12]], "rigid": True}})
        g = sw.gates(s, x, frames, 0)
        self.assertNotIn("rigid_shape_drift", g)  # a whole-pixel move keeps count and box
        squash = [f.copy() for f in frames]
        squash[2][8:10, 14:17] = 0  # the arm loses its top rows: a squash
        squash[2][11, 14:17] = 0
        d = sw.gates(s, x, squash, 0)["rigid_shape_drift"]
        self.assertEqual(d, [{"part": "arm", "frames": [2], "pixels": 12}])
        s, frames = self.make(x)  # not marked rigid: never checked
        self.assertNotIn("rigid_shape_drift", sw.gates(s, x, squash, 0))

    def test_travelling_pixels_are_not_flicker(self):
        anim = {"frames": 3, "max_flicker_pixels": 0, "noticeable": {"share": 0},
                "tracks": [{"effect": "pulse", "region": "sky", "hot": WARM}]}
        s, _ = self.make(anim)
        for points, colours in (
                ([(1, 5), (4, 5), (7, 5)], [WARM] * 3),
                ([(1, 1), (4, 4), (7, 8)], [WARM, DARK, CYAN]),
                ([(31, 8), (28, 8), (25, 8)], [WARM] * 3)):
            with self.subTest(points=points):
                frames = [self.still.copy() for _ in points]
                for f, (x, y), colour in zip(frames, points, colours):
                    f[y, x] = colour + [255]
                original = [f.tobytes() for f in frames]
                s.still = frames[0].astype(np.float32)
                g = sw.gates(s, anim, frames, 0)
                self.assertEqual(g["flicker_pixels"], 0, g)
                self.assertNotIn("flicker_at", g)
                self.assertTrue(g["pass"], g)
                self.assertEqual([f.tobytes() for f in frames], original)

    def test_a_recolour_moving_over_opaque_art_is_not_flicker(self):
        anim = {"frames": 3, "noticeable": {"share": 0},
                "tracks": [{"effect": "pulse", "region": "body", "hot": WARM}]}
        s, _ = self.make(anim)
        frames = [self.still.copy() for _ in range(3)]
        for f, x in zip(frames, (6, 9, 12)):
            f[24, x] = CYAN + [255]
        self.assertEqual(sw.gates(s, anim, frames, 0)["flicker_pixels"], 0)

    def test_static_matches_do_not_hide_a_blink_and_locations_are_capped(self):
        anim = {"frames": 3, "tracks": [{"effect": "pulse", "region": "sky", "hot": WARM}]}
        s, _ = self.make(anim)
        frames = [self.still.copy() for _ in range(3)]
        frames[1][1, 3:31:3] = WARM + [255]
        for f in frames:
            f[1, 0] = WARM + [255]
        g = sw.gates(s, anim, frames, None)
        self.assertEqual(g["flicker_pixels"], 10)
        self.assertEqual(g["flicker_at"], [[x, 1] for x in range(3, 25, 3)])
        self.assertEqual(sw.gates(s, anim, frames, 0)["flicker_pixels"], 10)

    def test_reverse_blink_and_loop_seam_are_still_reported(self):
        anim = {"frames": 3, "tracks": [{"effect": "pulse", "region": "sky", "hot": WARM}]}
        s, _ = self.make(anim)
        frames = [self.still.copy() for _ in range(3)]
        frames[0][2, 2] = WARM + [255]
        frames[2][2, 2] = WARM + [255]
        self.assertEqual(sw.gates(s, anim, frames, 0)["flicker_at"], [[2, 2]])
        frames[2][2, 2] = 0
        self.assertEqual(sw.gates(s, anim, frames, 0)["flicker_pixels"], 0)
        self.assertEqual(sw.gates(s, anim, frames, None)["flicker_at"], [[2, 2]])

    def test_pixel_perfect_path_drops_l_corners_and_keeps_ends(self):
        path = [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (2, 2), (3, 2), (3, 3)]
        out = sw._pixel_perfect(path)
        self.assertEqual(out[0], (0, 0))
        self.assertEqual(out[-1], (3, 3))
        for a, b in zip(out, out[1:]):
            self.assertEqual(max(abs(a[0] - b[0]), abs(a[1] - b[1])), 1)
        for a, b, c in zip(out, out[1:], out[2:]):
            self.assertFalse(abs(c[0] - a[0]) == 1 and abs(c[1] - a[1]) == 1, (a, b, c))
        self.assertEqual(sw._pixel_perfect([(5, 5)]), [(5, 5)])

    def test_perfect_arc_has_no_l_corners(self):
        s = sw.Sprite(brief(x=PULSE), str(self.dir))
        s.regions["wide"] = np.ones((32, 32), bool)
        for perfect, most in ((True, 0), (False, None)):
            hits = 0
            for seed in range(6):
                f = np.zeros((32, 32, 4), np.float32)
                sw.fx_arc(s, f, 1.0, {"region": "wide", "colours": [[255, 255, 0], [200, 100, 0]],
                                      "paths": [[2, 16, 29, 14]], "seed": seed, "flicker": 0, "perfect": perfect}, 0)
                core = (f[..., :3] == [255, 255, 0]).all(-1) & (f[..., 3] > 0)
                for y, x in zip(*np.nonzero(core)):
                    for dy in (-1, 1):
                        for dx in (-1, 1):
                            if 0 <= y + dy < 32 and 0 <= x + dx < 32 and core[y + dy, x] and core[y, x + dx] \
                                    and not core[y + dy, x + dx] and not (f[y + dy, x + dx, 3] > 0):
                                hits += 1
            if most is not None:
                self.assertEqual(hits, most)
            else:
                self.assertGreater(hits, 0)


    def test_arc_discharge_flashes_breaks_up_and_dies_out(self):
        """rappenem-pixel-materials: whole bolts, a hot third one, single blanks, then pieces shrinking to a pixel."""
        s = sw.Sprite(brief(x=PULSE), str(self.dir))
        s.regions["wide"] = np.ones((32, 32), bool)
        core, glow, hot = [0, 200, 255], [0, 90, 160], [255, 255, 255]
        for paths in ([[2, 16, 29, 14]], [[2, 5, 29, 5], [16, 9, 16, 30]], [[4, 4, 4, 4]]):
            t = {"region": "wide", "colours": [core, glow, hot], "paths": paths, "discharge": [1, 12], "seed": 5}
            frames = []
            for i in range(23):
                frames.append(np.zeros((32, 32, 4), np.float32))
                sw.fx_arc(s, frames[-1], 1.0, t, i)
            lit = [int((f[..., 3] > 0).sum()) for f in frames]
            drawn = [n > 0 for n in lit]
            one = [True] * 3 + [False, True, False] + [True] * 4
            self.assertEqual(drawn, [False] + one + [False] + one + [False], paths)
            self.assertTrue((frames[3][frames[3][..., 3] > 0][:, :3] == hot).all(), "the third bolt is the flash")
            tail = [lit[1 + b] for b in (2, 4, 6, 7, 8, 9)]
            self.assertEqual(tail, sorted(tail, reverse=True), paths)
            self.assertEqual(tail[-1], len(paths), "one pixel a bolt at the end")
            if paths[0][0] != paths[0][2]:
                self.assertLess(tail[1], 0.7 * tail[0])
                self.assertTrue((frames[1] != frames[12]).any(), "the second discharge draws new shapes")
        off = np.zeros((32, 32, 4), np.float32)
        sw.fx_arc(s, off, 0.0, t, 1)
        self.assertFalse(off.any())
        for bad in (None, "5", [1.5], 3):
            with self.assertRaises(ValueError):
                sw.fx_arc(s, off, 1.0, {**t, "discharge": bad}, 1)

    def arc_frame(self, i=0, **t):
        s = sw.Sprite(brief(x=PULSE), str(self.dir))
        s.regions["wide"] = np.ones((32, 32), bool)
        f = np.zeros((32, 32, 4), np.float32)
        sw.fx_arc(s, f, 1.0, {"region": "wide", "colours": [[0, 200, 255], [0, 90, 160]], "paths": [[2, 16, 29, 14]],
                              "seed": 3, "flicker": 0, **t}, i)
        return f

    def test_arc_discharge_with_one_colour_is_a_clean_error(self):
        one = {"effect": "arc", "region": "body", "paths": [[6, 14, 26, 26]], "colours": [CYAN], "discharge": [1]}
        (self.dir / "b.json").write_text(json.dumps(brief(use={"frames": 12, "focal": "body", "tracks": [one]})))
        code, res = self.run_sw("frames", "b.json", "out", "--no-aw")
        self.assertEqual(code, 1)
        self.assertIn("two colours", res["error"])

    def test_arc_discharge_keeps_the_corners_when_perfect_is_off(self):
        self.assertTrue((self.arc_frame(discharge=[0]) == self.arc_frame(discharge=[0], perfect=True)).all())
        lit = [(self.arc_frame(discharge=[0], perfect=p, seed=n)[..., 3] > 0).sum() for p in (True, False)
               for n in range(6)]
        self.assertLess(sum(lit[:6]), sum(lit[6:]))
        self.assertEqual(int((self.arc_frame(9, discharge=[0], perfect=False)[..., 3] > 0).sum()), 1)

    def test_arc_ends_at_any_jag(self):
        """From about 7 on the pieces stopped getting shorter and the loop never ended: run it with a time limit."""
        code = ("import random, sys; sys.path.insert(0, sys.argv[1]); import pxw\n"
                "for jag in (8, 30, -12):\n"
                "    px = pxw._arc_path(random.Random(1), [2, 16, 29, 14], jag)\n"
                "    assert px[0] == (2, 16) and px[-1] == (29, 14)\n"
                "    assert all(max(abs(a[0] - b[0]), abs(a[1] - b[1])) <= 1 for a, b in zip(px, px[1:]))\n")
        r = subprocess.run([sys.executable, "-c", code, str(SW.parent)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_frame_lists_that_are_no_lists_stop_buildup_and_assemble(self):
        plan = {"frames": 4, "regions": {"p": {"rects": [[4, 12, 28, 32]]}},
                "steps": [{"part": "p", "how": "weld", "at": [0, 3]}]}
        (self.dir / "plan.json").write_text(json.dumps(plan))
        for key, bad in (("discharge", True), ("discharge", 3), ("discharge", [True]), ("discharge", ["1"]),
                         ("bornFrames", 2)):
            track = {"effect": "arc", "region": "body", "paths": [[6, 14, 26, 26]], "colours": [CYAN, DARK], key: bad}
            (self.dir / "b.json").write_text(json.dumps(brief(place={"frames": 12, "focal": "body", "tracks": [track]})))
            for cmd in (("buildup", "b.json", "b2.json", "--frames", "4"),
                        ("assemble", "b.json", "b2.json", "--plan", "plan.json")):
                with self.subTest(key=key, bad=bad, cmd=cmd[0]):
                    code, res = self.run_sw(*cmd)
                    self.assertEqual(code, 1)
                    self.assertIn(key, res["error"])

    def test_buildup_moves_a_discharge_with_the_frames_it_adds(self):
        spark = {"frames": 12, "focal": "body", "tracks": [
            {"effect": "arc", "region": "body", "paths": [[6, 14, 26, 26]], "colours": [CYAN, DARK], "discharge": [1]}]}
        (self.dir / "b.json").write_text(json.dumps(brief(use=spark)))
        code, _ = self.run_sw("buildup", "b.json", "b2.json", "--anim", "use", "--frames", "6")
        self.assertEqual(code, 0)
        made = json.loads((self.dir / "b2.json").read_text())
        self.assertEqual(made["animations"]["use"]["tracks"][0]["discharge"], [7])


class TestDownscale(unittest.TestCase):
    def test_box_filter_leaves_no_halo(self):
        """A white disc on mid grey reduced 8x: Lanczos rings below the grey outside the edge; box (linear light)
        keeps every pixel between the two."""
        yy, xx = np.mgrid[0:256, 0:256]
        rgb = np.where((((yy - 128) ** 2 + (xx - 128) ** 2) < 70 ** 2)[..., None], 1.0, 0.5) * np.ones((256, 256, 3))
        grey = round(0.5 * 255)
        lz = sw._downscale(rgb, np.ones((256, 256)), 32, 32)[..., 0]
        bx = sw._downscale(rgb, np.ones((256, 256)), 32, 32, "box")[..., 0]
        self.assertGreater(int((lz < grey).sum()), 0)
        self.assertEqual(int((bx < grey).sum()), 0)
        self.assertEqual(float(bx.max()), 255.0)


class CollapseTest(unittest.TestCase):
    """`collapse`: rubble, collapse and clear from one seeded simulation, plain and burnt."""

    @staticmethod
    def fixture(pit=False):
        a = np.zeros((96, 96, 4), dtype=np.uint8)
        rng = np.random.RandomState(3)
        ys, xs = np.mgrid[0:96, 0:96]
        body = (np.abs(xs - 48) / 34 + np.abs(ys - 68) / 17 <= 1) | ((np.abs(xs - 48) <= 34) & (ys >= 38) & (ys <= 68))
        a[body] = [150, 120, 90, 255]
        a[body, :3] = np.clip(a[body, :3].astype(int) + rng.randint(-25, 25, (body.sum(), 3)), 0, 255)
        roof = (ys < 50) & (ys >= 16) & (np.abs(xs - 48) <= (ys - 14) * 1.05)
        a[roof] = [170, 130, 60, 255]
        a[roof & (ys % 3 == 0)] = [120, 90, 40, 255]
        plan = dict(groundBase=dict(front=dict(x=48, y=85), left=dict(x=14, y=68), right=dict(x=82, y=68)), wallHeight=24,
                    roof="roof", regions=dict(roof=dict(poly=[[48, 14], [12, 50], [84, 50]])))
        if pit:
            plan.update(walls="pit", floor="floor", props=[])
            plan["regions"]["floor"] = dict(poly=[[48, 80], [26, 68], [48, 56], [70, 68]])
        return a, plan

    def test_strips_join_and_gates_pass(self):
        still, plan = self.fixture()
        r = sw.collapse_render(still, plan)
        self.assertTrue(np.array_equal(r["collapse"][0], still))
        self.assertTrue(np.array_equal(r["collapseBurnt"][0], still))
        self.assertTrue(np.array_equal(r["clear"][0], r["collapse"][-1]))
        self.assertFalse(r["clear"][-1][..., 3].any())
        self.assertFalse(r["clearBurnt"][-1][..., 3].any())
        g = sw.collapse_gates(still, r)
        self.assertTrue(g["collapse"]["ok"], g)
        self.assertTrue(g["collapseBurnt"]["ok"], g)

    def test_fenced_yard_stays_open_thin_gaps_do_not(self):
        hole = np.zeros((40, 40, 4), dtype=np.uint8)
        hole[2:38, 2:38] = 255
        hole[6:34, 6:34] = 0  # a fenced yard
        hole[20, 37] = 0  # not enclosed
        thin = np.zeros((40, 40, 4), dtype=np.uint8)
        thin[2:38, 2:38] = 255
        thin[10:30, 19:21] = 0  # a gap between planks
        self.assertTrue(sw._col_open_yard(hole[..., 3] > 0)[6:34, 6:34].all())
        self.assertFalse(sw._col_open_yard(thin[..., 3] > 0).any())
        dark = np.full((40, 40, 3), 60, dtype=np.uint8)
        keep = sw._col_open_yard(hole[..., 3] > 0)
        self.assertFalse(sw._col_tidy(hole.copy(), dark, keep=keep)[6:34, 6:34, 3].any())
        self.assertTrue(sw._col_tidy(hole.copy(), dark)[6:34, 6:34, 3].all())

    def test_fallen_prop_leaves_no_dirt_in_its_outline(self):
        still, plan = self.fixture(pit=True)
        plan["regions"]["post"] = dict(poly=[[44, 4], [52, 4], [52, 40], [44, 40]])
        plan["props"] = ["post"]
        still[4:40, 44:52] = [90, 60, 30, 255]
        rest = sw.collapse_render(still, plan)["collapse"][-1]
        self.assertFalse(rest[4:14, 44:52, 3].any())

    def test_roof_falls_before_the_walls_land(self):
        still, plan = self.fixture()
        c = sw.collapse_render(still, plan)["collapse"]
        top = lambda f: np.nonzero(f[..., 3] > 0)[0].min()
        self.assertGreater(top(c[-1]), top(c[0]) + 10)
        self.assertGreater((c[10][20:40, :, 3] == 0).sum(), (c[0][20:40, :, 3] == 0).sum())

    def test_same_seed_same_bytes_other_seed_differs(self):
        still, plan = self.fixture()
        a = sw.collapse_render(still, plan, seed=7)["collapse"][-1]
        b = sw.collapse_render(still, plan, seed=7)["collapse"][-1]
        c = sw.collapse_render(still, plan, seed=8)["collapse"][-1]
        self.assertTrue(np.array_equal(a, b))
        self.assertFalse(np.array_equal(a, c))

    def test_burnt_is_darker_than_plain_at_rest(self):
        still, plan = self.fixture()
        r = sw.collapse_render(still, plan)
        plain, burnt = r["collapse"][-1], r["collapseBurnt"][-1]
        solid = plain[..., 3] > 0
        self.assertTrue(np.array_equal(solid, burnt[..., 3] > 0))
        self.assertLess(burnt[solid][:, :3].mean(), plain[solid][:, :3].mean() * 0.8)

    def test_clear_to_ends_on_the_next_strips_first_frame(self):
        still, plan = self.fixture()
        target = np.zeros_like(still)
        target[70:80, 30:60] = [90, 80, 70, 255]
        r = sw.collapse_render(still, plan, target=target)
        self.assertTrue(np.array_equal(r["clear"][-1], target))
        self.assertTrue(np.array_equal(r["clearBurnt"][-1], target))
        self.assertTrue(np.array_equal(r["clear"][0], r["collapse"][-1]))
        self.assertTrue(sw.collapse_gates(still, r, target)["collapse"]["ok"])
        grown = [int((f[70:80, 30:60, 3] > 0).sum()) for f in r["clear"][-6:]]
        self.assertGreater(grown[-1], grown[1])
        self.assertFalse(sw.collapse_gates(still, r)["collapse"]["ok"], "gate must notice a strip that does not end empty")

    def test_frame_count_scales(self):
        still, plan = self.fixture()
        r = sw.collapse_render(still, plan, frames=12)
        self.assertEqual(len(r["collapse"]), 12)
        self.assertTrue(sw.collapse_gates(still, r)["collapse"]["opensOnStill"])
        self.assertTrue(np.array_equal(r["clear"][0], r["collapse"][-1]))

    def test_gates_catch_each_break(self):
        still, plan = self.fixture()
        fresh = lambda: {k: [f.copy() for f in v] for k, v in sw.collapse_render(still, plan, frames=10).items()}
        r = fresh()
        r["collapse"][0][50, 48, 0] ^= 255
        self.assertFalse(sw.collapse_gates(still, r)["collapse"]["opensOnStill"])
        r = fresh()
        r["clear"][0][0, 0] = [1, 2, 3, 255]
        self.assertFalse(sw.collapse_gates(still, r)["collapse"]["clearOpensOnRest"])
        r = fresh()
        r["collapse"][-2][0, 0] = [1, 2, 3, 255]
        self.assertFalse(sw.collapse_gates(still, r)["collapse"]["settled"])
        r = fresh()
        r["collapse"][-1] = still.copy()
        v = sw.collapse_gates(still, r)["collapse"]
        self.assertLess(v["changedShare"], sw.COLLAPSE_MIN_CHANGED)
        self.assertFalse(v["ok"])
        r = fresh()
        scattered = r["collapse"][-1].copy()
        scattered[..., 3] = 0
        scattered[10:30, 10:30] = [90, 80, 70, 255]
        scattered[60:80, 60:80] = [90, 80, 70, 255]
        r["collapse"][-1] = scattered
        v = sw.collapse_gates(still, r)["collapse"]
        self.assertLess(v["largestPieceShare"], sw.COLLAPSE_MIN_PIECE)
        self.assertFalse(v["ok"])

    def test_pit_keeps_a_floor(self):
        still, plan = self.fixture(pit=True)
        r = sw.collapse_render(still, plan)
        self.assertTrue(np.array_equal(r["collapse"][0], still))
        self.assertGreater((r["collapse"][-1][60:78, 30:66, 3] > 0).sum(), 200)

    def test_cli_writes_six_files_and_rejects_a_bad_plan(self):
        still, plan = self.fixture()
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            Image.fromarray(still, "RGBA").save(d / "s.png")
            (d / "p.json").write_text(json.dumps(plan), encoding="utf-8")
            p = subprocess.run([sys.executable, str(SW), "collapse", str(d / "s.png"), str(d / "p.json"), str(d / "o"), "--name", "Hut", "--frames", "10"],
                               capture_output=True, text=True)
            res = json.loads(p.stdout)
            self.assertEqual(p.returncode, 0, p.stdout)
            self.assertTrue(res["ok"])
            names = sorted(f.name for f in (d / "o").iterdir())
            self.assertEqual(names, sorted(f"Hut{s}.png" for s in ("Rubble", "RubbleBurnt", "Collapse", "CollapseBurnt", "Clear", "ClearBurnt")))
            self.assertEqual(Image.open(d / "o" / "HutCollapse.png").size, (960, 96))
            (d / "bad.json").write_text("{}", encoding="utf-8")
            p = subprocess.run([sys.executable, str(SW), "collapse", str(d / "s.png"), str(d / "bad.json"), str(d / "o"), "--name", "Hut"],
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 1)
            self.assertIn("groundBase", json.loads(p.stdout)["error"])


class Anim(Base):
    """pxw.py anim: an image model's GIF on magenta -> one grid, one palette, pinned to the ground."""

    def gif(self, jitter=True):
        rng = np.random.default_rng(3)
        cols = np.array([[255, 240, 120], [255, 160, 40], [200, 60, 20], [120, 110, 110], [255, 255, 255]], np.uint8)
        art = cols[rng.integers(0, 5, (20, 16))]
        frames = []
        for i in range(8):
            f = np.zeros((40, 40, 3), np.uint8); f[:] = (255, 0, 255)
            dx = (1, -1, 0, 2, -1, 1, 0, -2)[i] if jitter else 0
            h = 8 + i  # grows from the ground, base on the bottom row
            f[40 - h:40, 12 + dx:28 + dx] = art[20 - h:20]
            f = np.repeat(np.repeat(f, 3, 0), 3, 1)
            f[f.sum(2) > 600] = np.minimum(255, f[f.sum(2) > 600].astype(int) + [0, 0, 30])  # magenta spill on whites
            frames.append(Image.fromarray(f))
        frames[0].save(self.dir / "fx.gif", save_all=True, append_images=frames[1:], duration=80, loop=0)
        return self.dir / "fx.gif"

    def test_one_grid_one_palette_pinned(self):
        g = self.gif()
        code, r = self.run_sw("anim", g, "o", "--name", "fx", "--colours", "8")
        self.assertEqual(code, 0, r)
        self.assertTrue(r["detected"])
        self.assertAlmostEqual(r["scale"], 3, delta=0.05)
        self.assertEqual(r["native"], [40, 40])
        self.assertLessEqual(r["colours_final"], 8 + 6)
        self.assertLess(r["wobble_after"]["mean_x_step_px"], r["wobble_before"]["mean_x_step_px"])
        meta = json.loads((self.dir / "o" / "fx_sheet.json").read_text())
        self.assertEqual(len(meta["frames"]), 8)
        self.assertEqual(meta["frames"][0]["duration"], 80)
        sheet = np.array(Image.open(self.dir / "o" / "fx_sheet.png").convert("RGBA"))
        px = sheet[sheet[..., 3] > 0][:, :3].astype(int)
        self.assertFalse(((px[:, 0] > 200) & (px[:, 2] > 200) & (px[:, 1] < 80)).any(), "magenta left in the sheet")
        self.assertLessEqual(len(np.unique(px, axis=0)), r["colours_final"])

    def test_sheet_cut_at_gutters(self):
        """--sheet 2x2: a model sheet whose second row sits offset; gutter cuts keep every figure whole, the equal
        split cuts through them."""
        art = np.zeros((12, 8, 3), np.uint8); art[:] = (40, 120, 200); art[8:] = (200, 60, 20)
        art = np.repeat(np.repeat(art, 3, 0), 3, 1)  # 24 x 36 px figure on a 3 px grid
        sh = np.zeros((90, 90, 3), np.uint8); sh[:] = (255, 0, 255)
        for (y, x) in [(3, 3), (3, 48), (48, 28), (48, 62)]:  # row 2 sits right, across the equal split at x=45
            sh[y:y + 36, x:x + 24] = art
        Image.fromarray(sh).save(self.dir / "sheet.png")
        for cut, whole in (("gutter", True), ("equal", False)):
            code, r = self.run_sw("anim", "sheet.png", "o_" + cut, "--sheet", "2x2", "--sheet-cut", cut, "--scale", "3",
                                  "--name", "k")
            self.assertEqual(code, 0, r)
            self.assertEqual(r["frames"], 4)
            self.assertEqual(r["sheet"]["cols_cut"], cut)
            meta = json.loads((self.dir / ("o_" + cut) / "k_sheet.json").read_text())
            sheet = np.array(Image.open(self.dir / ("o_" + cut) / "k_sheet.png").convert("RGBA"))
            widths = [int((sheet[f["y"]:f["y"] + f["h"], f["x"]:f["x"] + f["w"], 3] > 0).any(0).sum()) for f in meta["frames"]]
            self.assertEqual(all(w == 8 for w in widths), whole, (cut, widths))
        code, r = self.run_sw("anim", "sheet.png", "o", "--sheet", "2by2")
        self.assertNotEqual(code, 0)

    def test_soft_frames_ask_for_scale(self):
        im = Image.new("RGB", (64, 64), (255, 0, 255))
        im.paste((250, 150, 40), (20, 30, 44, 64))
        im = im.resize((97, 97), Image.BILINEAR)  # soft edges, no grid
        im.save(self.dir / "s.gif", save_all=True, append_images=[im, im], duration=80)
        code, r = self.run_sw("anim", self.dir / "s.gif", "o")
        self.assertNotEqual(code, 0)
        self.assertIn("--scale", r["error"])


class Breathe(unittest.TestCase):
    """pxw.py breathe: sleep loop from a prone frame (L: sleep loop from a death strip)."""

    def prone(self):
        a = np.zeros((32, 32, 4), dtype=np.uint8)
        a[18:28, 4:12] = [200, 160, 120, 255]   # head (tall end, left)
        a[22:28, 12:28] = [60, 90, 160, 255]    # body
        a[23, 15] = [0x90, 0x10, 0x00, 255]     # blood
        return a

    def test_loop(self):
        p = self.prone()
        fr, head = sw.breathe_frames(p)
        self.assertEqual(head, "left")
        self.assertEqual(len(fr), 4)
        self.assertTrue(np.array_equal(fr[0], p))          # rest frame untouched
        mid = 4 + (28 - 4) // 4
        self.assertEqual(fr[1][21, mid, 3], 255)            # body column rose 1 px
        self.assertEqual(fr[1][27, mid, 3], 0)
        self.assertEqual(fr[3][27, 26, 3], 255)            # outside the middle half: still
        self.assertTrue((fr[1][..., :3] == [240, 240, 250]).all(-1).any())  # z drawn
        self.assertEqual(fr[3][..., 3][(fr[3][..., :3] == [240, 240, 250]).all(-1)].max(), 140)

    def test_cli_strip_scrub(self):
        with tempfile.TemporaryDirectory() as d:
            strip = np.concatenate([np.zeros((32, 32, 4), np.uint8), self.prone()], axis=1)
            Image.fromarray(strip, "RGBA").save(f"{d}/death.png")
            r = subprocess.run([sys.executable, str(SW), "breathe", f"{d}/death.png", f"{d}/out",
                                "--frame-size", "32x32", "--scrub", "901000"], capture_output=True, text=True)
            res = json.loads(r.stdout)
            self.assertTrue(res["ok"], r.stdout + r.stderr)
            f0 = np.array(Image.open(f"{d}/out/sleep_0.png"))
            self.assertFalse((f0[..., :3] == [0x90, 0x10, 0x00]).all(-1).any())
            self.assertEqual(Image.open(res["sheet"]).size, (128, 32))
            self.assertTrue(Path(res["preview"]).exists())


class SlotsTest(unittest.TestCase):
    """anim --slots: one clip of a 2x2 character sheet on green; a green character is refused, the others are keyed
    from their own slot border, foot-aligned and cut to a seamless loop (period 8)."""
    BG = [96, 222, 108]

    def clip(self, d, n=30):
        cols = [[200, 40, 40], [40, 60, 200], [20, 120, 30], [230, 200, 40]]  # slot 3 wears the key's hue
        paths = []
        for i in range(n):
            f = np.zeros((120, 80, 3), np.uint8)
            f[:] = self.BG
            for k, c in enumerate(cols):
                r, q = divmod(k, 2)
                x0, y0 = q * 40 + 12, r * 60 + 10
                bob = 1 if (k == 1 and i % 3 == 0) else 0  # slot 2's feet jitter by a pixel
                f[y0 + bob:y0 + 40 + bob, x0:x0 + 16] = c
                leg = (i % 8) - 4  # eight distinct poses
                f[y0 + 40 + bob:y0 + 46 + bob, x0 + 2 + leg:x0 + 6 + leg] = c
                f[y0 + 40 + bob:y0 + 46 + bob, x0 + 10 - leg:x0 + 14 - leg] = c
            p = Path(d) / f"f{i:03d}.png"
            Image.fromarray(f).save(p)
            paths.append(str(p))
        return paths

    def test_slots_refuse_key_coloured_and_loop(self):
        with tempfile.TemporaryDirectory() as d:
            self.clip(d)
            r = subprocess.run([sys.executable, str(SW), "anim", d, f"{d}/out", "--slots", "2x2", "--align-feet",
                                "--find-loop", "--name", "t"], capture_output=True, text=True)
            res = json.loads(r.stdout)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertEqual(res["refused"], [3])
            self.assertEqual(res["clean"], 3)
            rows = {x["slot"]: x for x in res["report"]}
            self.assertIn("overlap the key", rows[3]["refused"])
            self.assertGreater(rows[2]["foot_jitter_px"], 0.3)
            self.assertEqual(rows[2]["foot_jitter_after_px"], 0)
            for k in (1, 2, 4):
                self.assertEqual(rows[k]["loop"]["frames"] % 8, 0, rows[k])
                self.assertLess(rows[k]["loop"]["jump_over_step"], 0.05)
            sheet = Image.open(Path(rows[1]["out"]) / "t_s01_sheet.png")
            self.assertEqual(sheet.size[0], 40 * rows[1]["loop"]["frames"])
            a = np.array(sheet)
            self.assertEqual(a[0, 0, 3], 0)                     # key cleared
            self.assertEqual(a[30, 20, :3].tolist(), [200, 40, 40])  # body kept

    def test_slots_usage(self):
        with tempfile.TemporaryDirectory() as d:
            self.clip(d, 3)
            r = subprocess.run([sys.executable, str(SW), "anim", d, f"{d}/o", "--slots", "two"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("CxR", r.stdout)


class TestFxLight(unittest.TestCase):
    """anim --light-layer (two-buffer split of a soft-alpha effect) and fxcheck (effect sheet gates)."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def glow(self, n=6, size=24):
        """A hot core with a radial soft-alpha halo that grows and fades to nothing on the last frame."""
        yy, xx = np.mgrid[:size, :size]
        r = np.hypot(yy - size / 2, xx - size / 2)
        paths = []
        for i in range(n):
            a = np.zeros((size, size, 4), np.uint8)
            if i < n - 1:
                al = np.clip(1 - r / (4 + i), 0, 1)
                a[..., 0] = 255
                a[..., 1] = (120 + 120 * al).astype(np.uint8)
                a[..., 2] = 40
                a[..., 3] = (np.where(r < 2.5, 1, al) * 255).astype(np.uint8)
            p = self.dir / f"g{i:02d}.png"
            Image.fromarray(a).save(p)
            paths.append(p)
        return paths

    def test_light_layer_keeps_glow_and_palette(self):
        paths = self.glow()
        base = ["anim", *paths, "o", "--key", "none", "--scale", "1", "--colours", "8", "--anchor", "none", "--name", "fx"]
        code, plain = self.cli(*base)
        code2, res = self.cli(*base, "--light-layer")
        self.assertEqual((code, code2), (0, 0))
        light = np.array(Image.open(self.dir / "o" / "fx_light.png"))
        col = np.array(Image.open(self.dir / "o" / "fx_sheet.png"))
        self.assertEqual(set(np.unique(col[..., 3])), {0, 255})
        self.assertLessEqual(len(np.unique(light[..., 3])), 5)
        self.assertAlmostEqual(res["light"]["coverage"], res["light"]["coverage_in"], delta=0.05 * res["light"]["coverage_in"])
        self.assertLessEqual(res["colours_final"], 8)
        self.assertGreater(res["light"]["coverage"], 2 * res["light"]["colour_coverage"])
        meta = json.loads((self.dir / "o" / "fx_sheet.json").read_text())
        self.assertEqual(meta["light"]["blend"], "add")
        self.assertNotIn("light", plain)

    def test_fxcheck_one_shot_edge_and_loop(self):
        self.cli("anim", *self.glow(), "o", "--key", "none", "--scale", "1", "--anchor", "none", "--name", "fx")
        code, res = self.cli("fxcheck", "o/fx_sheet.json")
        self.assertEqual((code, res["ends_empty"], res["empty_frames"], res["edge_clip_px"]), (0, True, 1, 0))
        code, res = self.cli("fxcheck", "o/fx_sheet.json", "--loop")
        self.assertIn("seam_px", res)
        sheet = np.array(Image.open(self.dir / "o" / "fx_sheet.png"))
        sheet[0, 3] = (255, 0, 0, 255)  # an opaque pixel on frame 0's top edge: clipped
        sheet[:, -24:] = 0
        sheet[5, -20] = (255, 0, 0, 255)  # last frame no longer empty
        Image.fromarray(sheet).save(self.dir / "o" / "fx_sheet.png")
        code, res = self.cli("fxcheck", "o/fx_sheet.json")
        self.assertEqual((code, res["edge_clip_px"], res["ends_empty"]), (1, 1, False))
        (self.dir / "e.json").write_text(json.dumps({"image": "nope.png", "frames": []}))

    def test_fxcheck_beanfx_tail_hold_centre(self):
        frames = []
        for n in (6, 10, 4, 1, 0, 0, 0):  # peak 10 px wide, wisps of 1 px, then three blank cells
            f = np.zeros((12, 16, 4), np.uint8)
            if n:
                f[5, 1:1 + n] = (255, 200, 0, 255)  # hugs the left: lopsided
            frames.append(f)
        sheet = np.concatenate(frames, axis=1)
        Image.fromarray(sheet).save(self.dir / "b.png")
        rects = [dict(x=16 * i, y=0, w=16, h=12) for i in range(len(frames))]
        (self.dir / "b.json").write_text(json.dumps({"image": "b.png", "frames": rects}))
        code, res = self.cli("fxcheck", "b.json")
        self.assertEqual((code, res["trailing_empty"], res["tail_ratio"]), (0, 3, 0.1))
        self.assertEqual(res["centre_offset_px"][0], 1 - 5)
        code, res = self.cli("fxcheck", "b.json", "--wisps")
        self.assertEqual((code, res["ends_in_wisps"]), (1, False))  # three wasted blank cells
        Image.fromarray(sheet[:, :16 * 5]).save(self.dir / "b.png")
        (self.dir / "b.json").write_text(json.dumps({"image": "b.png", "frames": rects[:5]}))
        self.assertEqual(self.cli("fxcheck", "b.json", "--wisps", "0.1")[0], 0)
        self.assertEqual(self.cli("fxcheck", "b.json", "--wisps", "0.05")[0], 1)  # 1/10 > 5 %
        self.assertEqual(self.cli("fxcheck", "b.json", "--hold")[0], 1)
        self.assertEqual(self.cli("fxcheck", "b.json")[0], 0)
        self.assertEqual(self.cli("fxcheck", "e.json")[0], 1)



class AsepriteAndIso(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def frames(self, n=3):
        out = []
        for i in range(n):
            a = np.zeros((8, 12, 4), np.uint8)
            a[2:6, 1 + i:5 + i] = [200, 40, 40, 255]
            a[0, i] = [10, 10, 10, 128]
            out.append(a)
        return out

    def test_aseprite_round_trip_header_and_tags(self):
        fr = self.frames()
        p = self.dir / "w.aseprite"
        n = sw.write_aseprite(p, fr, [50, 60, 70], [("run", 0, 2, 2)])
        b = p.read_bytes()
        self.assertEqual(int.from_bytes(b[4:6], "little"), 0xA5E0)
        self.assertEqual(int.from_bytes(b[0:4], "little"), len(b))
        self.assertEqual(n, 3)
        r = sw.read_aseprite(p)
        self.assertEqual(r["size"], [12, 8])
        self.assertEqual(r["durations"], [50, 60, 70])
        self.assertEqual(r["tags"], [["run", 0, 2, 2]])
        for x, y in zip(fr, r["frames"]):
            self.assertTrue((x == y).all())

    def test_aseprite_cli_sheet_and_bad_tag(self):
        strip = np.concatenate(self.frames(), axis=1)
        Image.fromarray(strip, "RGBA").save(self.dir / "s.png")
        code, j = self.cli("aseprite", "o.aseprite", "s.png", "--sheet", "12", "--tag", "all:0-2")
        self.assertEqual((code, j["frames"], j["tags"]), (0, 3, ["all"]))
        code, j = self.cli("aseprite", "o.aseprite")
        self.assertEqual((code, j["frames"], j["durations"]), (0, 3, [100, 100, 100]))
        code, _ = self.cli("aseprite", "p.aseprite", "s.png", "--sheet", "12", "--tag", "x:1-5")
        self.assertEqual(code, 1)

    def test_aseprite_layers_round_trip(self):
        fr = self.frames(2)
        glow = np.zeros((8, 12, 4), np.uint8)
        glow[3, 3] = [255, 240, 80, 255]
        for i, f in enumerate(fr):
            Image.fromarray(f, "RGBA").save(self.dir / f"f{i}.png")
        Image.fromarray(glow, "RGBA").save(self.dir / "glow.png")
        code, j = self.cli("aseprite", "l.aseprite", "f0.png", "f1.png", "--name", "body", "--layer", "glow=glow.png",
                           "--layer", "copy=f1.png,f0.png")
        self.assertEqual((code, j["layers"]), (0, ["body", "glow", "copy"]))
        r = sw.read_aseprite(self.dir / "l.aseprite")
        want = {"body": fr, "glow": [glow, glow], "copy": fr[::-1]}
        self.assertEqual([n for n, _ in r["layers"]], list(want))
        for name, got in r["layers"]:
            self.assertTrue(all((x == y).all() for x, y in zip(want[name], got)) and len(got) == 2, name)
        code, _ = self.cli("aseprite", "m.aseprite", "f0.png", "f1.png", "f0.png", "--layer", "x=f0.png,f1.png")
        self.assertEqual(code, 1)  # two frames over three

    def figure(self):
        """A 20x16 body in two colours with an arm across it and past its edge."""
        a = np.zeros((16, 20, 4), np.uint8)
        a[2:14, 4:14] = [40, 90, 200, 255]
        a[8:14, 4:14] = [20, 40, 110, 255]
        a[6:10, 8:18] = [220, 170, 120, 255]
        arm = np.zeros((16, 20), bool)
        arm[6:10, 8:18] = True
        return a, arm

    def test_layers_stack_equals_still_and_move_opens_no_hole(self):
        a, arm = self.figure()
        body = np.zeros((16, 20), bool)
        body[2:14, 4:14] = True
        holes = {}
        for fill in (0, 3):
            (_, base, own, filled), (_, top, _, top_filled) = sw.split_layers(a, [("arm", arm)], fill)
            flat = base.copy()
            flat[top[..., 3] > 0] = top[top[..., 3] > 0]
            self.assertTrue((flat == a).all())
            self.assertFalse(top_filled.any())
            self.assertLessEqual({tuple(c) for c in base[filled].tolist()}, {tuple(c) for c in base[own].tolist()})
            moved = np.roll(top, 3, 1)  # the arm swings 3 px to the right
            seen = (moved[..., 3] > 0) | (base[..., 3] > 0)
            holes[fill] = int((body & ~seen).sum())
        self.assertEqual(holes, {0: 12, 3: 0})

    def test_layers_never_fill_under_a_see_through_pixel(self):
        a, arm = self.figure()
        a[6, 8:14, 3] = 128  # a soft top edge on the arm, over the body
        (_, base, _, filled), _ = sw.split_layers(a, [("arm", arm)], 3)
        self.assertFalse(filled[6, 8:14].any())
        self.assertTrue(filled[7, 8:14].any() or filled[9, 8:14].any())
        self.assertEqual(int(base[6, 8:14, 3].sum()), 0)

    def test_layers_cli_files_and_refusals(self):
        a, arm = self.figure()
        Image.fromarray(a, "RGBA").save(self.dir / "man.png")
        Image.fromarray((arm * 255).astype(np.uint8)).save(self.dir / "arm.png")
        code, j = self.cli("layers", "man.png", "out", "--part", "hand=15,6,18,10", "--part", "arm=arm.png")
        self.assertEqual((code, j["stack_equals_still"]), (0, True))
        self.assertEqual([(x["name"], x["pixels"]) for x in j["layers"]], [("base", 96), ("arm", 28), ("hand", 12)])
        self.assertGreater(j["layers"][1]["filled"], 0)  # the arm goes on under the hand
        r = sw.read_aseprite(self.dir / "out/man.aseprite")
        self.assertEqual([n for n, _ in r["layers"]], ["base", "arm", "hand"])
        self.assertTrue((r["layers"][2][1][0] == np.array(Image.open(self.dir / "out/hand.png"))).all())
        self.assertEqual(self.cli("layers", "man.png", "o2", "--part", "gone=0,0,2,2")[0], 1)
        self.assertEqual(self.cli("layers", "man.png", "o2", "--part", "base=8,6,18,10")[0], 1)

    def test_pixelize_votes_never_blends(self):
        # flat two-colour figure on a grey backdrop; a 3-px stripe of red inside each 8-px cell must lose the vote
        t = np.full((80, 40, 4), [200, 200, 200, 255], np.uint8)
        t[8:72, 8:32, :3] = [30, 120, 30]
        t[8:72, 8:11, :3] = [200, 30, 30]
        idx, pal, cell = sw.pixelize(t, 8, colours=2)
        self.assertEqual(cell, 8)
        self.assertEqual(idx.shape, (8, 3))
        cols = {tuple(int(v) for v in pal[i]) for i in idx[idx >= 0]}
        self.assertEqual(cols, {(30, 120, 30)})  # red minority never shows, and no red-green blend

    def test_pixelize_cli_outline(self):
        t = np.full((64, 64, 4), [220, 220, 220, 255], np.uint8)
        t[16:48, 16:48, :3] = [40, 90, 200]
        Image.fromarray(t, "RGBA").save(self.dir / "flat.png")
        code, r = self.cli("pixelize", str(self.dir / "flat.png"), str(self.dir / "p.png"), "--height", "8", "--colours", "2")
        self.assertEqual(code, 0)
        self.assertEqual(r["size"], [10, 10])  # 8 px body + 1 px outline each side
        self.assertEqual(r["lone_pixels"], 0)

    def test_iso_diamond_keeps_palette(self):
        t = np.zeros((10, 10, 4), np.uint8)
        t[..., 3] = 255
        t[:, :5, :3] = [30, 120, 30]
        t[:, 5:, :3] = [140, 100, 40]
        o = sw.flat_to_iso(t)
        self.assertEqual(o.shape, (10, 20, 4))
        self.assertEqual(o[0, 0, 3], 0)  # corners clear
        self.assertEqual(o[5, 10, 3], 255)  # centre filled
        cols = {tuple(c) for c in o.reshape(-1, 4) if c[3]}
        self.assertEqual(cols, {(30, 120, 30, 255), (140, 100, 40, 255)})
        self.assertEqual(int((o[..., 3] > 0).sum()), 100)  # the 2N x N diamond covers N*N pixels, as many as texels

    def test_iso_scale_two_shows_every_texel(self):
        self.assertEqual(len(sw._iso_hits(12, 1)), 72)  # scale 1 drops half (checkerboard)
        self.assertEqual(len(sw._iso_hits(12, 2)), 144)


class TellsTest(unittest.TestCase):
    # harvestwright: aseprite-ai-artist https://github.com/with-pebbly/aseprite-ai-artist tier A 2026-12-02
    # (tells; technique from rules/92, MIT, rewritten)
    def test_checkerboard_is_all_speckle(self):
        a = np.zeros((8, 8, 4), np.uint8)
        a[..., 3] = 255
        a[(np.indices((8, 8)).sum(0) % 2) == 1, :3] = [200, 30, 30]
        m = sw.tells_metrics(a)
        self.assertEqual(m["speckle_share"], 1.0)
        self.assertIn("speckle", m["flags"])
        self.assertEqual(len(m["first_specks"]), 10)

    def test_half_and_own_flip_is_exact_mirror(self):
        rng = np.random.default_rng(3)
        half = rng.integers(0, 4, (16, 8)) * 60
        a = np.zeros((16, 16, 4), np.uint8)
        a[:, :8, 0] = half
        a[:, 8:, 0] = half[:, ::-1]
        a[..., 3] = 255
        m = sw.tells_metrics(a)
        self.assertEqual(m["mirror_lr"], 1.0)
        self.assertIn("mirror", m["flags"])
        a[0, 0, 0] = 255 if a[0, 15, 0] != 255 else 0  # break one pair
        self.assertLess(sw.tells_metrics(a)["mirror_lr"], 1.0)

    def test_flat_block_has_no_tells_and_cli_json(self):
        a = np.zeros((16, 24, 4), np.uint8)
        a[:, :12] = [10, 90, 10, 255]
        a[:, 12:] = [90, 10, 10, 255]
        a[2:6, 2:10] = [250, 250, 250, 255]
        m = sw.tells_metrics(a)
        self.assertEqual(m["speckle_share"], 0.0)
        self.assertNotIn("speckle", m["flags"])
        with tempfile.TemporaryDirectory() as d:
            Image.fromarray(a, "RGBA").save(Path(d) / "s.png")
            r = subprocess.run([sys.executable, str(SW), "tells", str(Path(d) / "s.png"), "--json"],
                               capture_output=True, text=True)
            j = json.loads(r.stdout)
            self.assertEqual((r.returncode, j["ok"], j["size"]), (0, True, [24, 16]))


HOLD_PAL = [(20, 20, 30), (70, 60, 90), (120, 100, 140), (170, 150, 190), (220, 210, 235), (200, 60, 40), (250, 200, 90)]


def noisy_loop(seed=0, sigma=6.0, n=8, size=32, alpha_sigma=40.0):
    """An n-frame loop: a shaded blob whose gradient sits between palette shades, an arm swinging 1 px a frame, a
    half-transparent rim; clean frames (truth) plus copies with Gaussian colour and alpha noise."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[:size, :size].astype(float)
    clean, noisy = [], []
    for t in range(n):
        f = np.zeros((size, size, 4))
        r = np.hypot(yy - 16, xx - 14)
        body = r < 9
        shade = 60 + 160 * np.clip((xx - 5) / 18, 0, 1)
        f[body, 0], f[body, 1], f[body, 2] = shade[body], shade[body] * 0.9, shade[body] * 1.05
        f[body, 3] = 255
        rim = (r >= 9) & (r < 10.5)
        f[rim, :3], f[rim, 3] = (120, 100, 140), 128
        ax = 22 + (t if t < n // 2 else n - t)  # arm tip moves 1 px per frame and back
        f[14:17, 22:ax + 1, :3], f[14:17, 22:ax + 1, 3] = (200, 60, 40), 255
        clean.append(np.clip(f, 0, 255).astype(np.uint8))
        g = f.copy()
        g[..., :3] += rng.normal(0, sigma, (size, size, 3))
        g[..., 3] += np.where(g[..., 3] > 0, rng.normal(0, alpha_sigma, (size, size)), 0)
        noisy.append(np.clip(g, 0, 255).astype(np.uint8))
    return clean, noisy


def hold_metrics(truth, outs):
    """Still-pixel flips per frame pair (truth unchanged, output changed, wrapping at the loop seam) and the share
    of real changes the output reproduced."""
    flips = real = got = 0
    for i in range(len(truth)):
        j = (i + 1) % len(truth)
        same = (truth[i] == truth[j]).all(-1)
        moved = (outs[i] != outs[j]).any(-1)
        flips += int((same & moved).sum())
        real += int((~same).sum()); got += int((~same & moved).sum())
    return flips / len(truth), got / max(real, 1)


def anim_frames(d, frames, *extra):
    """Run pxw.py anim on frames with HOLD_PAL, scale 1, no key; the JSON and the output frames."""
    paths = []
    for i, f in enumerate(frames):
        Image.fromarray(f, "RGBA").save(d / f"f{i}.png"); paths.append(d / f"f{i}.png")
    (d / "p.hex").write_text("\n".join("%02x%02x%02x" % c for c in HOLD_PAL))
    out = d / ("o" + "_".join(str(x).strip("-") for x in extra) + str(len(list(d.iterdir()))))
    r = subprocess.run([sys.executable, str(SW), "anim", *map(str, paths), str(out), "--key", "none", "--scale", "1",
                        "--palette", str(d / "p.hex"), "--anchor", "none", "--name", "h", *map(str, extra)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr + r.stdout
    return json.loads(r.stdout), [np.array(Image.open(out / "frames" / f"{i:02d}.png").convert("RGBA"))
                                  for i in range(len(frames))]


class HoldTest(unittest.TestCase):
    def test_hold_cuts_still_flips_keeps_motion(self):
        clean, noisy = noisy_loop(seed=1)
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            _, plain = anim_frames(d, noisy)
            res, held = anim_frames(d, noisy, "--hold", "1e-3")
            _, truth = anim_frames(d, clean)
        fp, mp = hold_metrics(truth, plain)
        fh, mh = hold_metrics(truth, held)
        self.assertLessEqual(fh, 0.9 * fp)  # at least 10 % fewer still-pixel flips
        self.assertGreaterEqual(mh, mp - 0.01)  # the arm still moves every frame
        err = lambda o: np.mean([(a != b).any(-1).mean() for a, b in zip(o, truth)])  # noqa: E731
        self.assertLessEqual(err(held), err(plain) * 1.02)  # accuracy kept (within 2 %)
        self.assertLess(res["hold"]["changes_held"], res["hold"]["changes_plain"])
        self.assertEqual(len(res["hold"]["kept_pixels"]), 8)

    def test_hold_off_is_unchanged(self):
        clean, noisy = noisy_loop(seed=2)
        with tempfile.TemporaryDirectory() as t:
            res, _ = anim_frames(Path(t), noisy)
        self.assertNotIn("hold", res)


def walker(T, sigma=0.0, seed=0, n=60, twin=False):
    """A 32x48 walk cycle of period T frames (sub-frame T allowed): two legs swinging in opposite phase, a body
    that bobs twice per stride, drawn 4x and box-downscaled. twin: legs differ by only 10 levels, so a step (half
    a stride) looks almost like a whole stride. Gaussian RGB noise sigma."""
    from PIL import ImageDraw
    rng = np.random.default_rng(seed)
    legs = ((150, 60, 60), (160, 70, 70)) if twin else ((200, 50, 50), (50, 60, 200))
    frames = []
    for t in range(n):
        ph = 2 * math.pi * t / T
        im = Image.new("RGB", (128, 192), (30, 30, 40))
        dr = ImageDraw.Draw(im)
        bob = 4 * abs(math.sin(ph))
        hip = (64, 104 - bob)
        for sign, col in ((1, legs[0]), (-1, legs[1])):
            th = 0.5 * sign * math.sin(ph)
            dr.line([hip, (hip[0] + 72 * math.sin(th), hip[1] + 72 * math.cos(th))], fill=col, width=12)
        dr.rectangle([44, 40 - bob, 84, 104 - bob], fill=(90, 160, 90))
        dr.ellipse([48, 8 - bob, 80, 40 - bob], fill=(220, 190, 150))
        f = np.array(im.resize((32, 48), Image.BOX)).astype(float)
        f += rng.normal(0, sigma, f.shape)
        frames.append(np.dstack([np.clip(f, 0, 255), np.full((48, 32), 255)]).astype(np.uint8))
    return frames


def whole_cycles(frames_n, T):
    """True when a loop of frames_n frames is within 0.5 frame of a whole number of cycles."""
    k = max(1, round(frames_n / T))
    return abs(frames_n - k * T) <= 0.5


class LoopPeriodTest(unittest.TestCase):
    def test_period_hits_whole_cycles(self):
        for sigma in (0, 8, 20):
            hits = 0
            for T in (8.0, 10.5, 12.3, 14.0):
                for seed in range(2):
                    r = sw._loop_period(walker(T, sigma, seed))
                    hits += bool(r["loop_frames"]) and whole_cycles(r["loop_frames"], T)
            self.assertGreaterEqual(hits, 7, f"sigma {sigma}")

    def test_subframe_and_static(self):
        r = sw._loop_period(walker(12.3, 0, 0))
        self.assertAlmostEqual(r["T_subframe"], 12.3, delta=0.3)
        still = [walker(12.0, 0, 0, n=1)[0]] * 30
        self.assertEqual(sw._loop_period(still)["status"], "no-period")

    def test_twin_legs_not_half_cycle(self):
        r = sw._loop_period(walker(14.0, 8, 1, twin=True))
        self.assertTrue(r["status"] == "half-period-ambiguous" or abs(r["T_subframe"] - 14.0) <= 0.5, r)
        self.assertTrue(whole_cycles(r["loop_frames"], 14.0), r)

    def test_loop_cli(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            for i, f in enumerate(walker(10.0, 0, 0, n=40)):
                Image.fromarray(f, "RGBA").save(d / f"{i:03d}.png")
            r = subprocess.run([sys.executable, str(SW), "loop", str(d)], capture_output=True, text=True)
            j = json.loads(r.stdout)
            self.assertEqual((r.returncode, j["status"], j["T"], j["loop_frames"]), (0, "ok", 10, 10))


def walk_in_place(v, cycle=12, n=48, noise=0.0, staff=False, left=False, seed=0, twos=False):
    """A 64x40 walk in place: two 3-px legs, each foot planted for half the cycle and sliding back v px a frame,
    then lifted 4 rows and swung forward. noise: share of the pixels above the feet band set opaque at random;
    staff: a 2-px pole planted ahead of the body; left: mirrored; twos: every drawing held two frames."""
    rng = np.random.default_rng(seed)
    half = cycle // 2
    frames = []
    for t in range(n):
        tt = t - t % 2 if twos else t
        f = np.zeros((40, 64, 4), np.uint8)
        f[8:26, 26:38] = (90, 160, 90, 255)  # body
        for foot in (0, 1):
            k = (tt + foot * half) % cycle
            if k < half:  # planted: slides back
                x, y = 32 + v * (half / 2 - k), 38
            else:  # swing: lifted, forward
                x, y = 32 - v * half / 2 + v * (k - half), 34
            xi = int(round(x))
            f[y - 1:y + 1, xi - 1:xi + 2] = (60, 60, 200, 255)
            for r in range(26, y - 1):  # leg from the hip to the foot
                xr = int(round(32 + (xi - 32) * (r - 26) / max(y - 27, 1)))
                f[r, xr - 1:xr + 2] = (60, 60, 200, 255)
        if staff:
            f[4:39, 46:48] = (150, 110, 60, 255)
        if noise:
            sp = rng.random((33, 64)) < noise
            f[:33][sp] = (200, 200, 200, 255)
        frames.append(f[:, ::-1].copy() if left else f)
    return frames


class GaitTest(unittest.TestCase):
    def test_speed_within_015(self):
        for v in (0.5, 1.0, 1.5, 2.0, 3.0):
            for noise in (0.0, 0.02):
                r = sw.gait_measure(walk_in_place(v, noise=noise, seed=int(v * 10)))
                self.assertLessEqual(abs(r["pxPerFrame"] - v), 0.15, (v, noise, r))
                self.assertLessEqual(abs(r["strideCells"] - 12), 1, r)
                self.assertEqual(r["facing"], "right")

    def test_staff_left_and_twos(self):
        base = sw.gait_measure(walk_in_place(1.5))["pxPerFrame"]
        r = sw.gait_measure(walk_in_place(1.5, staff=True))
        self.assertEqual((r["pxPerFrame"], r["poles_excluded"] > 0), (base, True))
        r = sw.gait_measure(walk_in_place(1.5, left=True))
        self.assertEqual((r["facing"], r["pxPerFrame"]), ("left", base))
        r = sw.gait_measure(walk_in_place(2.0, twos=True), fps=12)
        self.assertLessEqual(abs(r["pxPerFrame"] - 2.0), 0.3, r)
        self.assertEqual(r["drawings"], 24)

    def test_slow_short_and_both_facings(self):
        for v in (0.5, 0.75, 1.0, 2.0):
            for cycle in (6, 8, 12, 16):
                for left in (False, True):
                    r = sw.gait_measure(walk_in_place(v, cycle=cycle, left=left, noise=0.02, seed=cycle))
                    if r["status"] == "ok":  # a number is only given when it is right within its precision
                        self.assertEqual(r["facing"], "left" if left else "right", (v, cycle, r))
                        self.assertLessEqual(abs(r["pxPerFrame"] - v), max(0.15, r["precision"]), (v, cycle, r))
                    else:
                        self.assertEqual((r["status"], r["ok"]), ("too-slow-to-measure", False), (v, cycle, r))
        for v in (0.5, 0.75):  # slow but long stances still measure
            r = sw.gait_measure(walk_in_place(v, cycle=16, n=64, left=True))
            self.assertEqual((r["status"], r["facing"]), ("ok", "left"), r)
            self.assertLessEqual(abs(r["pxPerFrame"] - v), 0.15, r)
        r = sw.gait_measure(walk_in_place(0.5, cycle=6))
        self.assertEqual(r["status"], "too-slow-to-measure", r)

    def test_gait_and_loop_bad_input(self):
        fr = walk_in_place(1.0, n=12)
        bad = fr + [np.zeros((10, 10, 4), np.uint8)]
        self.assertEqual(sw.gait_measure(bad)["status"], "mismatched-frame-sizes")
        self.assertEqual(sw._loop_period(bad)["status"], "mismatched-frame-sizes")
        self.assertEqual(sw.gait_measure([])["status"], "empty")
        self.assertEqual(sw._loop_period([])["status"], "no-period")
        self.assertFalse(sw.gait_measure([np.zeros((32, 32, 4), np.uint8)] * 8)["ok"])

    def test_gait_cli_and_still(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            Image.fromarray(np.concatenate(walk_in_place(1.0), axis=1), "RGBA").save(d / "w.png")
            r = subprocess.run([sys.executable, str(SW), "gait", str(d / "w.png"), "--frame-width", "64", "--fps", "10"],
                               capture_output=True, text=True)
            j = json.loads(r.stdout)
            self.assertEqual((r.returncode, j["ok"]), (0, True))
            self.assertAlmostEqual(j["pxPerSecond"], 10 * j["pxPerFrame"], places=1)
            still = [walk_in_place(1.0)[0]] * 16  # standing: nothing slides
            self.assertFalse(sw.gait_measure(still)["ok"])


def locality_sprite(w=32, h=32):
    """An opaque w x h sprite: body, face, an arm; returns it and the arm box (x0, y0, x1, y1) in sprite pixels."""
    a = np.zeros((h, w, 4), np.uint8)
    a[..., 3] = 255
    a[2:h - 2, w // 4:3 * w // 4, :3] = (90, 160, 90)
    a[4:10, w // 4 + 3:3 * w // 4 - 3, :3] = (220, 190, 150)  # face
    arm = (3 * w // 4, h // 2 - 2, w - 1, h // 2 + 2)
    a[arm[1]:arm[3], arm[0]:arm[2], :3] = (200, 60, 40)
    return a, arm


def locality_cases(d, w=32, h=32, seed=0):
    """Pad a sprite, then simulate image-model edits of the canvas. Returns the padded canvas path, the sidecar,
    the edit box (shares of the canvas) and {name: (edited canvas path, should_pass)}."""
    rng = np.random.default_rng(seed)
    a, arm = locality_sprite(w, h)
    Image.fromarray(a, "RGBA").save(d / "s.png")
    subprocess.run([sys.executable, str(SW), "pad", str(d / "s.png"), str(d / "p.png")], capture_output=True, check=True)
    info = json.loads((d / "p.json").read_text())
    k, (x0, y0) = info["scale"], info["box"][:2]
    can = np.array(Image.open(d / "p.png").convert("RGB")).astype(np.float32)
    C = info["canvas"]
    ex = [x0 + arm[0] * k, y0 + arm[1] * k, x0 + arm[2] * k, y0 + arm[3] * k]
    edit = ",".join(f"{v / C:.4f}" for v in ex)
    face = (slice(y0 + 4 * k, y0 + 10 * k), slice(x0 + (w // 4 + 3) * k, x0 + (3 * w // 4 - 3) * k))
    sprite = (slice(y0, y0 + h * k), slice(x0, x0 + w * k))
    out = {}

    def save(name, img, should):
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(d / f"{name}.png")
        out[name] = (d / f"{name}.png", should)

    e = can.copy(); e[ex[1]:ex[3], ex[0]:ex[2]] = (60, 60, 200); save("local_only", e, True)
    f = e.copy(); f[face] -= 40; save("face_darkened", f, False)
    g = can.copy(); g[:, 2:] = can[:, :-2]; save("shift_2px", g, False)
    n = e + rng.normal(0, 6, e.shape); save("model_noise", n, True)
    b = e.copy(); b[8:40, 100:400] = (90, 90, 90); save("border_smudge", b, False)
    r = e.copy(); r[sprite] += 20; save("drift_20", r, False)
    return d / "p.png", d / "p.json", edit, out


class LocalityTest(unittest.TestCase):
    def test_locality_five_edits_and_drift(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            before, side, edit, cases = locality_cases(d)
            for name, (path, should) in cases.items():
                r = subprocess.run([sys.executable, str(SW), "locality", str(before), str(path), "--box", str(side),
                                    "--edit", edit], capture_output=True, text=True)
                j = json.loads(r.stdout)
                self.assertEqual((j["ok"], r.returncode), (should, 0 if should else 1), (name, j))
            j = json.loads(subprocess.run([sys.executable, str(SW), "locality", str(before), str(cases["drift_20"][0]),
                                           "--edit", edit], capture_output=True, text=True).stdout)
            self.assertEqual([x["failed_on"] for x in j["regions"]], [["mae"]])  # 20 levels: under the threshold

    def test_unpad_before_gate_and_diff(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            before, side, edit, cases = locality_cases(d, 24, 40, seed=3)
            run = lambda *x: subprocess.run([sys.executable, str(SW), *map(str, x)], capture_output=True, text=True)  # noqa: E731
            r = run("unpad", cases["local_only"][0], d / "o.png", "--box", side, "--before", before, "--edit", edit)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertTrue(json.loads(r.stdout)["locality"]["ok"])
            r = run("unpad", cases["shift_2px"][0], d / "o2.png", "--box", side, "--before", before, "--edit", edit)
            self.assertEqual(r.returncode, 1)
            self.assertFalse((d / "o2.png").exists())
            r = run("unpad", cases["shift_2px"][0], d / "o3.png", "--box", side)  # no --before: old behaviour
            self.assertEqual(r.returncode, 0)
            r = run("locality", before, cases["border_smudge"][0], "--box", side, "--diff", d / "diff.png")
            self.assertEqual(r.returncode, 1)
            with Image.open(d / "diff.png") as im:
                self.assertEqual(im.size, (1024, 1024))
            self.assertEqual(run("locality", before, before).returncode, 1)  # nothing to check

    def test_pad_beside_reads_new_character_at_master_scale(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            m = np.zeros((20, 10, 4), np.uint8)
            m[..., :3], m[..., 3] = [200, 40, 40], 255
            Image.fromarray(m, "RGBA").save(d / "m.png")
            run = lambda *x: subprocess.run([sys.executable, str(SW), *map(str, x)], capture_output=True, text=True)  # noqa: E731
            r = run("pad", d / "m.png", d / "c.png", "--beside", "--canvas", "256", "--margin", "8", "--border", "c8c8c8")
            j = json.loads(r.stdout)
            k, box = j["scale"], j["box"]
            self.assertEqual(k, 11)  # min((128 - 16) // 10, (256 - 16) // 20)
            self.assertEqual((box[0] - j["master_box"][0]) % k, 0)  # same grid phase as the master
            self.assertGreaterEqual(box[0], 128)
            self.assertEqual(box[3], j["master_box"][3])  # one ground line
            # a "model" draws a 4x6-pixel blue character at the master's scale on the right half, feet on the ground
            c = np.array(Image.open(d / "c.png"))
            x0 = box[0] + 2 * k
            c[box[3] - 6 * k:box[3], x0:x0 + 4 * k, :3] = [40, 40, 200]
            Image.fromarray(c).save(d / "e.png")
            r = run("unpad", d / "e.png", d / "n.png", "--box", d / "c.json")
            self.assertEqual(r.returncode, 0, r.stdout)
            n = np.array(Image.open(d / "n.png"))
            ys, xs = np.nonzero(n[..., 3])
            self.assertEqual((ys.max() - ys.min() + 1, xs.max() - xs.min() + 1), (6, 4))  # native size back
            self.assertEqual(ys.max(), n.shape[0] - 1)  # feet on the bottom row


class TestNineSlice(Base):
    """nineslice (harvestwright gh-pixelbolt, Pixelbolt craft notes, MIT, clean room)."""

    def panel(self, w, h, rivet=False):
        a = np.zeros((h, w, 4), np.uint8)
        a[...] = (40, 44, 60, 255)
        a[:3] = a[-3:] = a[:, :3] = a[:, -3:] = (200, 170, 90, 255)
        for y, x in ((0, 0), (0, w - 5), (h - 5, 0), (h - 5, w - 5)):
            a[y:y + 5, x:x + 5] = (120, 60, 30, 255)
        if rivet:
            a[0:3, w // 2 - 1:w // 2 + 1] = (255, 0, 0, 255)
        return a

    def test_auto_margins_and_stretch_match_a_panel_drawn_at_size(self):
        Image.fromarray(self.panel(24, 24)).save(self.dir / "p.png")
        code, res = self.run_sw("nineslice", "p.png", "--size", "72x40", "--out", "big.png")
        self.assertEqual((code, res["margins"], res["godot"]["patch_margin_left"]), (0, [5, 5, 5, 5], 5))
        self.assertEqual(res["unity_border_lbrt"], [5, 5, 5, 5])
        big = np.array(Image.open(self.dir / "big.png"))
        self.assertTrue(np.array_equal(big, self.panel(72, 40)))

    def test_rivet_in_an_edge_breaks_the_given_margins(self):
        Image.fromarray(self.panel(24, 24, rivet=True)).save(self.dir / "r.png")
        code, res = self.run_sw("nineslice", "r.png", "--margins", "5,5,5,5")
        self.assertEqual((code, res["ok"], res["bad_columns"], res["bad_rows"]), (1, False, [11, 12], []))
        code, res = self.run_sw("nineslice", "r.png")
        self.assertIn("note", res)  # lopsided auto margins
        code, res = self.run_sw("nineslice", "r.png", "--margins", "20,1,20,1")
        self.assertEqual(code, 1)  # no middle strip left

    def test_noise_cannot_nine_slice(self):
        rng = np.random.default_rng(1)
        a = rng.integers(0, 255, (8, 8, 4), dtype=np.uint8)
        a[..., 3] = 255
        Image.fromarray(a).save(self.dir / "n.png")
        code, res = self.run_sw("nineslice", "n.png")
        self.assertEqual((code, res["stretch_x"], res["stretch_y"]), (1, False, False))
def pxw_run(*x):
    return subprocess.run([sys.executable, str(SW), *map(str, x)], capture_output=True, text=True)


def slide_frames(n=12, jump_at=None, size=24):
    """A 4x4 block sliding one pixel a frame round a closed track, so the wrap is an ordinary step; jump_at puts
    one frame's block 8 px off its path (a pop)."""
    frames = []
    for i in range(n):
        f = np.zeros((size, size, 4), np.uint8)
        x = 4 + (i if i < n // 2 else n - i)
        y = 10 + (8 if i == jump_at else 0) - (5 if i == jump_at and 10 + 8 + 4 > size else 0)
        f[y:y + 4, x:x + 4] = (200, 80, 40, 255)
        frames.append(f)
    return frames


class LoopCheckTest(unittest.TestCase):
    """sg-loop-repair: flow-off jump frames, seam over the median step, find-loop velocity term."""

    def test_clean_loop_passes_and_jump_frame_fails(self):
        m = sw.loop_metrics(slide_frames())
        self.assertEqual((m["jump_frames"], m["loop_seam_ok"]), ([], True))
        m = sw.loop_metrics(slide_frames(jump_at=7))
        self.assertIn(7, m["jump_frames"])
        self.assertEqual(m["max_flow_off_at"], 7)
        self.assertTrue(m["loop_seam_ok_max"])  # the old max rule lets the pop through
        self.assertFalse(m["loop_seam_ok"])

    def test_seam_jump_fails(self):
        fr = slide_frames(n=12)[:9]  # cut mid-way: the wrap jumps back 3 px
        m = sw.loop_metrics(fr)
        self.assertGreater(m["seam_over_median"], 2.0)
        self.assertFalse(m["loop_seam_ok"])

    def test_cli_strip(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            Image.fromarray(np.concatenate(slide_frames(jump_at=7), axis=1)).save(d / "s.png")
            r = pxw_run("loopcheck", d / "s.png")
            res = json.loads(r.stdout)
            self.assertEqual((r.returncode, res["ok"]), (1, False))
            Image.fromarray(np.concatenate(slide_frames(), axis=1)).save(d / "c.png")
            r = pxw_run("loopcheck", d / "c.png", "--find-loop", "--loop-min", "4")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("dvel_over_step", json.loads(r.stdout)["loop"])

    def test_cli_folder_skips_strip_and_orders_naturally(self):
        # idle-breathe writes f_0..f_N and a strip into one folder; f_10 must come after f_9, the strip is skipped
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            fr = slide_frames(n=12)
            for i, f in enumerate(fr):
                Image.fromarray(f).save(d / ("f_%d.png" % i))
            Image.fromarray(np.concatenate(fr, axis=1)).save(d / "f-12f.png")
            r = pxw_run("loopcheck", d)
            res = json.loads(r.stdout)
            self.assertEqual((r.returncode, res["frames"], res["ok"]), (0, 12, True), r.stdout + r.stderr)

    def test_find_loop_matches_velocity(self):
        # a dot swinging on a sine: positions repeat twice a period (going and coming), velocity only once
        frames = []
        for i in range(40):
            f = np.zeros((8, 40, 4), np.uint8)
            x = int(round(19 + 15 * math.sin(2 * math.pi * i / 20)))
            f[3:5, x:x + 2] = 255
            frames.append(f)
        lp = sw._loop_search(frames, 6)
        self.assertEqual(lp["frames"] % 20, 0)
        self.assertLessEqual(lp["dvel_over_step"], 0.01)


def standing_figure():
    """20x32 standing figure: head rows 0-7, a 10 px torso with a shade column rows 8-19, two legs rows 20-31."""
    a = np.zeros((32, 20, 4), np.uint8)
    a[0:8, 6:14] = (230, 190, 160, 255)
    a[8:20, 5:15] = (60, 90, 200, 255)
    a[8:20, 5:7] = (40, 60, 150, 255)
    a[20:32, 6:9] = (80, 60, 40, 255)
    a[20:32, 11:14] = (80, 60, 40, 255)
    return a


class IdleBreatheTest(unittest.TestCase):
    """sg-breathe-recolor: standing idle breath moves only the chest rows and adds no colour."""

    def test_chest_only(self):
        still = standing_figure()
        frames, info = sw.idle_breathe_frames(still)
        self.assertEqual((info["head_changed"], info["legs_changed"], info["off_palette"]), (0, 0, 0))
        self.assertEqual(info["changed_px"][0], 0)
        self.assertGreaterEqual(info["changed_px"][2], 1)
        self.assertEqual(info["changed_px"][1], info["changed_px"][3])
        self.assertTrue(np.array_equal(frames[2][:8], still[:8]))
        old, _ = sw.breathe_frames(still, z=False)  # the prone route shears an upright figure
        self.assertGreater(int((old[1][:8] != still[:8]).any(-1).sum()), 0)
        f2, _ = sw.idle_breathe_frames(still)
        self.assertTrue(all(np.array_equal(a, b) for a, b in zip(frames, f2)))

    def test_cli_and_refusal(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            Image.fromarray(standing_figure()).save(d / "s.png")
            r = pxw_run("idle-breathe", d / "s.png", d / "o")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertTrue((d / "o" / "idle-4f.png").exists())
            r = pxw_run("idle-breathe", d / "s.png", d / "o", "--gain", "0.3")
            self.assertEqual(r.returncode, 2)
            self.assertIn("lower --gain", json.loads(r.stdout)["error"])


class LegibleTest(Base):
    """legible: sprite L* and contrast against a floor under a tint; region pixels against keep. Warnings, exit 0."""

    def scene(self, sprite_rgb, floor_rgb, shrink=False):
        sh = np.zeros((16, 32, 4), np.uint8)
        for f in range(2):
            sh[2:14, f * 16 + 4:f * 16 + 12] = sprite_rgb + [255]
            n = 2 if (shrink and f == 1) else 12
            sh[2:2 + n, f * 16 + 4:f * 16 + 5] = [200, 30, 30, 255]  # the "sword" region, one column
        Image.fromarray(sh, "RGBA").save(Path(self.dir) / "s.png")
        Image.fromarray(np.full((8, 8, 4), floor_rgb + [255], np.uint8), "RGBA").save(Path(self.dir) / "f.png")
        (Path(self.dir) / "k.json").write_text(json.dumps(
            {"regions": {"sword": {"colours": ["#c81e1e"]}}, "keep": {"sword": 10}}))

    def test_dark_sprite_on_dark_floor_warns(self):
        self.scene([40, 40, 45], [50, 50, 55])
        code, res = self.run_sw("legible", "s.png", "--bg", "f.png", "--tint", "120,120,160")
        self.assertEqual(code, 0)
        self.assertLess(res["frames"][0]["contrast"], 0)
        self.assertTrue(any("contrast" in w for w in res["warnings"]))

    def test_shrunk_region_warns_for_that_frame_only(self):
        self.scene([230, 230, 220], [40, 40, 50], shrink=True)
        code, res = self.run_sw("legible", "s.png", "--bg", "f.png", "--brief", "k.json")
        self.assertEqual(code, 0)
        self.assertEqual([f["regions"]["sword"] for f in res["frames"]], [12, 2])
        self.assertEqual(res["warnings"], ["frame 1: region sword has 2 px < keep 10"])

    def test_bright_sprite_passes_clean(self):
        self.scene([230, 230, 220], [40, 40, 50])
        code, res = self.run_sw("legible", "s.png", "--bg", "f.png", "--brief", "k.json", "--min-lstar", "40")
        self.assertEqual(code, 0)
        self.assertEqual(res["warnings"], [])
        self.assertGreater(res["frames"][1]["contrast"], 40)


class BlockTest(Base):
    """cubenet folds a cross into a block; ladder checks one item drawn at several sizes."""

    def net(self, n=8, flip_back=False):
        sys.path.insert(0, str(SW.parent))
        net = np.zeros((3 * n, 4 * n, 4), np.uint8)
        # paint every face from one 3D field so all folded edges match
        for name, ((c, r), fn) in sw.CUBE_FACES.items():
            ax, mx = sw.CUBE_SIDES[name]
            for x in range(n):
                for y in range(n):
                    for z in range(n):
                        p = [x, y, z]
                        if p[ax] != (n - 1 if mx else 0):
                            continue
                        col, row = fn(x, y, z, n)
                        net[r * n + row, c * n + col] = [40 + 20 * x, 40 + 20 * y, 40 + 20 * z, 255]
        if flip_back:
            net[n:2 * n, 3 * n:4 * n] = net[n:2 * n, 3 * n:4 * n][:, ::-1]
        Image.fromarray(net, "RGBA").save(self.dir / "net.png")

    def test_matching_net_folds_clean(self):
        self.net()
        code, res = self.run_sw("cubenet", "net.png", "blk")
        self.assertEqual(code, 0, res)
        self.assertEqual(len(res["seams"]), 12)
        self.assertEqual(res["hard_seams"], [])
        self.assertTrue((self.dir / "blk" / "preview.png").exists())
        self.assertTrue((self.dir / "blk" / "top.png").exists())

    def test_mirrored_back_face_is_caught(self):
        self.net(flip_back=True)
        code, res = self.run_sw("cubenet", "net.png", "blk")
        self.assertEqual(code, 1)
        self.assertTrue(res["hard_seams"])
        self.assertTrue(all("back" in e for e in res["hard_seams"]), res["hard_seams"])

    def test_wrong_shape_refused(self):
        Image.new("RGBA", (16, 16), (1, 2, 3, 255)).save(self.dir / "sq.png")
        code, res = self.run_sw("cubenet", "sq.png", "blk")
        self.assertEqual(code, 1)

    def item(self, size, colour=(200, 40, 40), name=None):
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        from PIL import ImageDraw
        ImageDraw.Draw(im).ellipse([size // 4, size // 4, size * 3 // 4 - 1, size - 2], fill=colour + (255,))
        im.save(self.dir / (name or f"p{size}.png"))

    def test_ladder_drafts_and_passes(self):
        self.item(32)
        code, res = self.run_sw("ladder", "p32.png", "--draft", "16", "24", "--outdir", "d", "--sheet", "s.png")
        self.assertEqual(code, 0, res)
        self.assertEqual(len(res["drafts"]), 2)
        self.assertTrue((self.dir / "s.png").exists())

    def test_ladder_catches_foreign_colour(self):
        self.item(32)
        self.item(16, colour=(40, 200, 40))
        code, res = self.run_sw("ladder", "p16.png", "p32.png")
        self.assertEqual(code, 1)
        self.assertEqual(res["sizes"][0]["foreign_colours"], 1)


# method: SLYNYRD Pixelblog (slynyrd.com), harvested 2026-12-05, written fresh from the harvest notes
class SlynyrdAnimTest(Base):
    """strike timing flags, parallax loop and gates, flash frames with no new colours."""

    def strip(self):
        fr = [np.zeros((32, 32, 4), np.uint8) for _ in range(6)]
        fr[0][4:28, 4:7] = 255        # wind-up bar
        fr[1][4:28, 8:24] = 255       # smear
        fr[2][4:28, 18:30] = 255      # smear
        fr[3][4:28, 28:31] = 255      # follow-through, 1 px past the smear
        fr[4][4:28, 20:23] = 255      # recover
        fr[5][4:28, 12:15] = 255
        Image.fromarray(np.concatenate(fr, 1), "RGBA").save(self.dir / "strike.png")

    def test_strike_clean(self):
        self.strip()
        code, res = self.run_sw("strike", "strike.png", "--ms", "80,40,40,120,80,80", "--phases",
                                "A,S,S,F,R,R", "--weight", "light")
        self.assertEqual(code, 0, res)
        self.assertEqual((res["flags"], res["startup_ms"]), ([], 80))

    def test_strike_lag_and_unheld_follow(self):
        self.strip()
        code, res = self.run_sw("strike", "strike.png", "--ms", "300,40,40,40,80,80", "--phases",
                                "A,S,S,F,R,R", "--weight", "light")
        self.assertEqual(sorted(res["flags"]), ["follow_not_held", "input_lag"])

    def test_strike_infers_phases(self):
        self.strip()
        code, res = self.run_sw("strike", "strike.png", "--ms", "80,40,40,120,80,80")
        self.assertEqual(res["phases"], "ASSFRR")
        self.assertTrue(res["phases_inferred"])

    def layers(self, far_contrast=None):
        rng = np.random.default_rng(3)
        names = []
        for i, w in enumerate((96, 192, 384)):
            lo, hi = (0, 256) if far_contrast and i == 0 else (60, 200)
            a = np.zeros((16, w, 4), np.uint8)
            a[..., :3] = rng.integers(lo, hi, (16, w, 3))
            a[..., 3] = 255
            Image.fromarray(a, "RGBA").save(self.dir / f"l{i}.png")
            names.append(f"l{i}.png")
        return names

    def test_parallax_loops_with_whole_speeds(self):
        names = self.layers()
        code, res = self.run_sw("parallax", *names, "px", "--width", 96, "--scale", 1)
        self.assertEqual(code, 0, res)
        self.assertEqual(res["frames"], 96)
        self.assertTrue(res["loops"])
        self.assertEqual([l["speed"] for l in res["layers"]], [1, 2, 4])
        self.assertEqual(len(list((self.dir / "px" / "frames").glob("*.png"))), 96)
        for n, sp in zip(names, (1, 2, 4)):
            lay = np.array(Image.open(self.dir / n).convert("RGBA"))
            f0 = sw.parallax_frame([lay], [sp], 0, 96, 16)
            f1 = sw.parallax_frame([lay], [sp], 1, 96, 16)
            self.assertTrue((f1[:, :96 - sp] == f0[:, sp:]).all())

    def test_parallax_errors_and_depth_warning(self):
        names = self.layers()
        Image.fromarray(np.zeros((16, 100, 4), np.uint8), "RGBA").save(self.dir / "bad.png")
        code, res = self.run_sw("parallax", "bad.png", "px", "--width", 96)
        self.assertEqual(code, 1)
        Image.fromarray(np.zeros((8, 40, 4), np.uint8), "RGBA").save(self.dir / "ov.png")
        code, res = self.run_sw("parallax", *names, "px", "--width", 96, "--overlay", "ov.png:5")
        self.assertEqual(code, 1)
        for d in ("4", "6", "8"):
            self.assertIn(d, res["error"])
        names = self.layers(far_contrast=True)
        code, res = self.run_sw("parallax", *names, "px", "--width", 96, "--scale", 1)
        self.assertTrue(any(w.startswith("depth: layer 0 has more contrast") for w in res["warnings"]), res)
        code, res = self.run_sw("parallax", "--width", 96, "--plan")
        self.assertEqual(res["suggested_widths"], [96, 120, 144])

    def test_flash_no_new_colours(self):
        a = np.zeros((8, 8, 4), np.uint8)
        for i, c in enumerate(([20, 20, 30], [90, 40, 40], [160, 90, 60], [230, 200, 150])):
            a[i * 2:i * 2 + 2, 1:7] = c + [255]
        Image.fromarray(a, "RGBA").save(self.dir / "enemy.png")
        b = np.zeros((8, 8, 4), np.uint8)
        pcols = ([0, 0, 0], [0, 88, 248], [60, 188, 252], [252, 252, 252])
        for i, c in enumerate(pcols):
            b[i, :] = list(c) + [255]
        Image.fromarray(b, "RGBA").save(self.dir / "player.png")
        code, res = self.run_sw("flash", "enemy.png", "fl", "--to", "player.png")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["new_colours"], [])
        want = {tuple(c) for c in pcols}
        for f in ("flash_swap.png", "flash_invert.png"):
            im = np.array(Image.open(self.dir / "fl" / f).convert("RGBA"))
            got = {tuple(int(v) for v in p[:3]) for p in im[im[..., 3] > 0]}
            self.assertEqual(got, want)
        code, res = self.run_sw("flash", "enemy.png", "fr", "--red")
        self.assertEqual((code, res["new_colours"]), (0, []))


class SlynyrdFixTest(Base):
    def test_parallax_zero_width_rejected(self):
        code, res = self.run_sw("parallax", "--width", 0, "--plan")
        self.assertEqual(code, 2, res)


class TestTutorial(Base):
    """pxw.py tutorial: an animated tutorial card from a JSON spec (saint11 card layout conventions)."""

    def art(self):
        strip = np.zeros((8, 32, 4), np.uint8)
        for k in range(4):
            strip[3:5, k * 8 + k:k * 8 + k + 2] = (255, 80, 40, 255)
        Image.fromarray(strip, "RGBA").save(self.dir / "strip.png")
        still = np.zeros((8, 8, 4), np.uint8)
        still[2:6, 2:6] = (40, 200, 90, 255)
        Image.fromarray(still, "RGBA").save(self.dir / "still.png")

    def spec(self, **kw):
        s = {"title": "*DOTS*", "size": [192, 128], "footer": "test",
             "panels": [{"label": "WALK", "art": "strip.png", "cols": 4, "notes": ["A *dot* walks."]},
                        {"label": "STILL", "tag": "dont", "art": "still.png", "hold": {"0": 2}}]}
        s.update(kw)
        (self.dir / "card.json").write_text(json.dumps(s))

    def test_card_renders_common_loop_with_exact_palette(self):
        self.art()
        self.spec()
        code, res = self.run_sw("tutorial", "card.json", "out", "--scale", 2)
        self.assertEqual(code, 0, res)
        self.assertEqual(res["frames"], 12)  # lcm(4 walk frames, 3 held still frames)
        self.assertEqual(res["size"], [384, 256])
        self.assertEqual(res["warnings"], [])
        g = Image.open(self.dir / "out" / "tutorial.gif")
        self.assertEqual(g.n_frames, 12)
        cols = set()
        for k in range(g.n_frames):
            g.seek(k)
            cols.update(c for _, c in g.convert("RGB").getcolors(1 << 16))
        self.assertIn((255, 80, 40), cols)  # art colours survive the GIF exactly
        self.assertIn((40, 200, 90), cols)
        self.assertLessEqual(len(cols), res["colours"])
        self.assertTrue((self.dir / "out" / "tutorial.png").is_file())
        self.assertIn("tutorial.gif)", res["markdown"])
        top = np.array(Image.open(self.dir / "out" / "tutorial.png").convert("RGB"))[:24]
        accent = (top == (255, 176, 0)).all(-1).sum()
        self.assertGreater(accent, 0)  # title band drawn
        # "*DOTS*" draws 4 glyphs, not 6: asterisks are markup in the title too
        ink = (top != (255, 176, 0)).any(-1) & (top[..., 0] < 60)
        cols = np.where(ink.any(0))[0]
        self.assertLessEqual(cols.max() - cols.min() + 1, 2 * (4 * 6))

    def test_fit_gates(self):
        self.art()
        self.spec(title="A TITLE FAR TOO LONG TO FIT ON ONE LINE")
        code, res = self.run_sw("tutorial", "card.json", "out")
        self.assertEqual(code, 1)
        self.assertTrue(any("title" in e for e in res["errors"]))
        big = np.zeros((200, 200, 4), np.uint8)
        Image.fromarray(big, "RGBA").save(self.dir / "big.png")
        self.spec(panels=[{"label": "X", "art": "big.png"}])
        code, res = self.run_sw("tutorial", "card.json", "out")
        self.assertEqual(code, 1)
        self.assertTrue(any("art is 200x200" in e for e in res["errors"]))
        self.spec(panels=[])
        code, res = self.run_sw("tutorial", "card.json", "out")
        self.assertEqual(code, 1)

    def test_wrap_keeps_highlight_across_lines(self):
        lines = sw.tut_wrap("one *two three four* five", 6 * 9)
        self.assertEqual([l.replace("*", "") for l in lines], ["one two", "three", "four five"])
        self.assertTrue(all(l.count("*") % 2 == 0 for l in lines))
        self.assertEqual(sw.tut_wrap("abcdefghijk", 6 * 4), ["abcd", "efgh", "ijk"])


class TestSquash(unittest.TestCase):
    """squash: a squash that keeps the mass passes; one that loses area or squashes one axis fails."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def sheet(self, boxes, name="s"):
        frames = []
        for w, h in boxes:
            f = np.zeros((24, 24, 4), np.uint8)
            f[23 - h + 1:24, 12 - w // 2:12 - w // 2 + w] = (200, 80, 40, 255)
            frames.append(f)
        Image.fromarray(np.concatenate(frames, axis=1)).save(self.dir / f"{name}.png")
        rects = [dict(x=24 * i, y=0, w=24, h=24) for i in range(len(frames))]
        (self.dir / f"{name}.json").write_text(json.dumps({"image": f"{name}.png", "frames": rects}))
        return f"{name}.json"

    def test_mass_kept_passes(self):
        code, res = self.cli("squash", self.sheet([(10, 10), (12, 8), (8, 12), (10, 10)]))
        self.assertEqual((code, res["flagged"]), (0, []))
        self.assertEqual(res["rest_area"], 100)

    def test_one_axis_and_area_loss_fail(self):
        code, res = self.cli("squash", self.sheet([(10, 10), (14, 10), (10, 6)]))
        self.assertEqual(code, 1)
        self.assertEqual(res["flagged"], [1, 2])
        self.assertIn("one_axis", res["per_frame"][1]["flag"])
        self.assertIn("area", res["per_frame"][2]["flag"])
        self.assertEqual(self.cli("squash", self.sheet([(10, 10), (14, 10)]), "--tol", "0.5")[0], 0)
        self.assertEqual(self.cli("squash", self.sheet([(10, 10)]), "--rest", "3")[0], 1)


class TestShine(unittest.TestCase):
    """shine: the band adds only its colour, touches only opaque pixels, loops, and sweeps every column."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_sweep(self):
        a = np.zeros((12, 20, 4), np.uint8)
        a[3:9, 2:18] = (90, 60, 160, 255)
        a[4:8, 3:17] = (140, 110, 210, 255)
        Image.fromarray(a).save(self.dir / "bar.png")
        code, res = self.cli("shine", "bar.png", "o", "--frames", "5", "--flash")
        self.assertEqual(code, 0, res)
        self.assertEqual((res["frames"], res["new_colours"], res["changed_outside"]), (8, [], 0))
        self.assertTrue(res["loops"])
        self.assertEqual(res["lit_px"][0], 0)
        self.assertEqual(res["lit_px"][1], 6 * 16)
        self.assertTrue(all(n > 0 for n in res["lit_px"][2:-1]))
        sheet = np.array(Image.open(self.dir / "o" / "shine.png"))
        self.assertEqual(sheet.shape[1], 8 * 20)
        code, res = self.cli("fxcheck", "o/shine.json", "--loop")
        self.assertIn("loop_seam_ok", res)
        Image.fromarray(np.zeros((4, 4, 4), np.uint8)).save(self.dir / "e.png")
        self.assertEqual(self.cli("shine", "e.png", "o2")[0], 1)


class TestSnow(unittest.TestCase):
    """snow: 1 px flakes hidden outside the lamp light, lifted more in stronger light, two fall speeds, a real loop."""
    # harvestwright: 1yko42b https://www.reddit.com/r/PixelArt/comments/1yko42b/time_on_pause/ post - 2026-12-14 (written fresh)

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def scene(self):
        a = np.zeros((40, 48, 3), np.uint8)
        a[...] = (30, 30, 40)
        Image.fromarray(a).save(self.dir / "s.png")
        return a

    def test_lit_only_and_loops(self):
        bg = self.scene()
        code, res = self.cli("snow", "o", "--bg", "s.png", "--light", "24,4,20,30,6", "--flakes", "200", "--speed", "0.5")
        self.assertEqual(code, 0, res)
        self.assertTrue(res["loops"])
        self.assertEqual(res["fall_px_per_frame"], [0.5, 1.0])
        sheet = np.array(Image.open(self.dir / "o" / "snow.png").convert("RGB"))
        n = res["frames"]
        self.assertEqual(sheet.shape[1], 48 * n)
        light = sw.light_map(40, 48, [(24, 4, 20, 30, 6)])
        changed = np.stack([(sheet[:, 48 * i:48 * (i + 1)] != bg).any(-1) for i in range(n)])
        self.assertGreater(changed.sum(), 0)
        self.assertFalse((changed & (light <= 0.05)).any())  # nothing outside the light
        self.assertEqual(res["shown_in_light"], 1.0)
        self.assertGreater(res["lift_light_corr"], 0.5)
        lum = lambda x: x.astype(float) @ [0.299, 0.587, 0.114]  # noqa: E731
        self.assertTrue((lum(sheet) >= lum(np.tile(bg, (1, n, 1))) - 0.5).all())  # flakes only lift the scene

    def test_no_light_means_everywhere_and_bad_args(self):
        self.scene()
        code, res = self.cli("snow", "o", "--bg", "s.png", "--flakes", "50", "--frames", "40")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["lit_band_rows"], 40)
        self.assertEqual(res["fall_px_per_frame"], [1.0, 2.0])
        self.assertEqual(self.cli("snow", "o", "--bg", "s.png", "--light", "3")[0], 2)
        self.assertEqual(self.cli("snow", "o", "--bg", "s.png", "--speed", "0")[0], 2)
        self.assertEqual(self.cli("snow", "o", "--bg", "s.png", "--light", "abc")[0], 2)
        code, res = self.cli("snow", "o", "--bg", "s.png", "--light", "500,500,10,5")  # lamp off the canvas
        self.assertEqual(code, 1)
        self.assertFalse(res["ok"])
        code, res = self.cli("snow", "o", "--bg", "s.png", "--drift", "1", "--frames", "40")
        self.assertEqual((code, res["loops"]), (0, True))


class TestNeonRain(unittest.TestCase):
    """neonrain: rain in the scene's light colours, pool = broken mirror of lit pixels in the scene's palette."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_scene_pool_mirrors_lights(self):
        bg = np.zeros((60, 80, 3), np.uint8)
        bg[20:28, 10:20] = (255, 40, 40)   # red light
        bg[20:28, 50:60] = (40, 120, 255)  # blue light
        Image.fromarray(bg).save(self.dir / "s.png")
        code, res = self.cli("neonrain", "o", "--bg", "s.png", "--floor", "30", "--frames", "12", "--orbs", "0",
                             "--stray", "0", "--jitter", "0", "--drops", "10")
        self.assertEqual(code, 0, res)
        self.assertEqual(len(res["warn"]), 1)  # two lights: warns it reads as plain rain
        sheet = np.array(Image.open(self.dir / "o" / "neonrain.png"))
        self.assertEqual(sheet.shape[1], 80 * 12)
        fr = [sheet[:, 80 * i:80 * (i + 1)] for i in range(12)]
        pool = np.concatenate([f[30:] for f in fr], axis=1)
        lit = pool[..., 3] > 0
        cols = {tuple(c) for c in pool[lit][:, :3]}
        self.assertLessEqual(cols, {(255, 40, 40), (40, 120, 255)})  # pool keeps the scene's palette
        xs = np.concatenate([np.argwhere(f[30:, :, 3] > 0)[:, 1] for f in fr])
        self.assertGreater(((xs < 24) | (xs > 46)).mean(), 0.7)  # dark water stays dark but for splashes
        rain = np.concatenate([f[:30] for f in fr], axis=1)
        self.assertGreaterEqual(len({tuple(c) for c in rain[rain[..., 3] > 0][:, :3]}), 2)  # rain in colours

    def test_no_scene_and_bad_args(self):
        code, res = self.cli("neonrain", "o", "--size", "40x30", "--frames", "8")
        self.assertEqual(code, 0, res)
        self.assertEqual(len(res["palette"]), 9)
        self.assertGreater(res["shared"], 0.5)
        self.assertEqual(self.cli("neonrain", "o", "--size", "40x30", "--floor", "35")[0], 2)


class TestRain(unittest.TestCase):
    """rain: held positions, phase offsets, faint shades, one-frame rogue drops, a real loop, a contrast gate."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_overlay(self):
        code, res = self.cli("rain", "o", "--size", "32x24", "--drops", "1", "--rogue", "0", "--len", "3")
        self.assertEqual(code, 0, res)
        self.assertEqual((res["frames"], res["step"], res["loops"]), (12, 6, True))
        sheet = np.array(Image.open(self.dir / "o" / "rain.png"))
        fr = [sheet[:, 32 * i:32 * (i + 1), 3] > 0 for i in range(12)]
        self.assertTrue(all(f.sum() == 3 for f in fr))
        spots = [tuple(map(tuple, np.argwhere(f))) for f in fr]
        self.assertEqual(len(set(spots)), 4)  # four positions
        runs = sum(1 for i in range(12) if spots[i] != spots[i - 1])
        self.assertEqual(runs, 4)  # each held for three frames, wrapping cleanly
        code, res = self.cli("rain", "o2", "--size", "32x24", "--drops", "20", "--rogue", "2", "--seed", "3")
        self.assertEqual(len(res["shades"]), 3)
        sheet = np.array(Image.open(self.dir / "o2" / "rain.png"))
        rog = tuple(int(res["rogue_colour"][i:i + 2], 16) for i in (0, 2, 4))
        hits = [int((sheet[:, 32 * i:32 * (i + 1), :3] == rog).all(-1).sum() > 0) for i in range(12)]
        self.assertEqual(sum(hits), len(set(res["rogue_frames"])))
        self.assertEqual(self.cli("rain", "o3", "--size", "32x24", "--seed", "3", "--drops", "20", "--rogue", "2")[1]["shades"],
                         res["shades"])

    def test_contrast_gate(self):
        a = np.zeros((24, 32, 4), np.uint8)
        a[..., :3], a[..., 3] = (40, 50, 70), 255
        Image.fromarray(a).save(self.dir / "s.png")
        code, res = self.cli("rain", "o", "--bg", "s.png")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["contrast"]["darker_share"], 0.0)
        self.assertTrue((self.dir / "o" / "loop.gif").exists())
        self.assertEqual(self.cli("rain", "o", "--bg", "s.png", "--lift", "0.4")[0], 1)
        a[:12, :, :3] = (220, 200, 160)  # bright half: drops lifted from the median vanish there
        Image.fromarray(a).save(self.dir / "s2.png")
        code, res = self.cli("rain", "o", "--bg", "s2.png", "--base", "282E3C")
        self.assertEqual(code, 1)
        self.assertTrue(any("invisible" in w for w in res["warnings"]))
        code, res = self.cli("rain", "o", "--bg", "s2.png", "--adapt")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["contrast"]["darker_share"], 0.0)
        self.assertEqual(self.cli("rain", "o", "--adapt")[0], 2)
        self.assertEqual(self.cli("rain", "o", "--size", "nope")[0], 2)
        self.assertEqual(self.cli("rain", "o", "--base", "zz")[0], 2)
        self.assertEqual(self.cli("rain", "o", "--size", "2x2")[0], 1)  # 40 drops fill a 2x2 canvas


class TestGlitch(unittest.TestCase):
    """glitch: no new colours, still ends, one noise and one blank frame, every middle frame differs, seeded."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_glitch(self):
        a = np.zeros((16, 16, 4), np.uint8)
        a[2:14, 4:12] = (40, 200, 220, 255)
        a[5:8, 5:11] = (10, 30, 60, 255)
        a[10, 4:12] = (230, 250, 255, 255)
        Image.fromarray(a).save(self.dir / "h.png")
        code, res = self.cli("glitch", "h.png", "o", "--seed", "3")
        self.assertEqual(code, 0, res)
        self.assertEqual(res["new_colours"], [])
        self.assertEqual((res["plan"].count("noise"), res["plan"].count("blank")), (1, 1))
        self.assertEqual((res["changed_px"][0], res["changed_px"][-1]), (0, 0))
        again = self.cli("glitch", "h.png", "o2", "--seed", "3")[1]
        self.assertEqual(again["plan"], res["plan"])
        self.assertEqual(Image.open(self.dir / "o" / "glitch.png").tobytes(), Image.open(self.dir / "o2" / "glitch.png").tobytes())
        code, res = self.cli("glitch", "h.png", "o3", "--no-noise", "--no-blank", "--frames", "6")
        self.assertEqual((code, len(res["plan"])), (0, 6))
        self.assertNotIn("blank", res["plan"])
        self.assertEqual(self.cli("glitch", "h.png", "o4", "--frames", "3")[0], 2)


class TestCycleMirror(unittest.TestCase):
    """cycle-mirror: second half is the mirror; --keep parts stay where they were, unmirrored."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_mirror_and_keep(self):
        frames = []
        for i in range(2):
            f = np.zeros((10, 10, 4), np.uint8)
            f[2:8, 3:7] = (100, 100, 200, 255)  # body, symmetric
            f[8:10, 3 + i] = (50, 50, 50, 255)  # a leg off centre
            f[1, 7:9] = (250, 200, 0, 255)  # hair tuft on the right: asymmetric
            frames.append(f)
        Image.fromarray(np.concatenate(frames, axis=1)).save(self.dir / "h.png")
        (self.dir / "h.json").write_text(json.dumps({"image": "h.png", "frames": [dict(x=10 * i, y=0, w=10, h=10) for i in range(2)]}))
        km = np.zeros((10, 10, 4), np.uint8)
        km[0:2, 7:10] = 255
        Image.fromarray(km).save(self.dir / "k.png")
        code, res = self.cli("cycle-mirror", "h.json", "o")
        self.assertEqual((code, res["frames"]), (0, 4))
        out = np.array(Image.open(self.dir / "o" / "cycle.png"))
        self.assertTrue(np.array_equal(out[:, 20:30], frames[0][:, ::-1]))
        code, res = self.cli("cycle-mirror", "h.json", "o", "--keep", "k.png")
        self.assertEqual((code, res["keep_exact"]), (0, True))
        out = np.array(Image.open(self.dir / "o" / "cycle.png"))
        f2 = out[:, 20:30]
        self.assertTrue(np.array_equal(f2[1, 7:9], frames[0][1, 7:9]))  # tuft kept on the right
        self.assertEqual(int(f2[1, 1:3, 3].sum()), 0)  # its mirror image removed
        self.assertTrue(np.array_equal(f2[8:10], frames[0][8:10, ::-1]))  # legs swapped
        bad = np.zeros((5, 5, 4), np.uint8); bad[0, 0] = 255
        Image.fromarray(bad).save(self.dir / "b.png")
        self.assertEqual(self.cli("cycle-mirror", "h.json", "o", "--keep", "b.png")[0], 1)


class TestLoopPlan(unittest.TestCase):
    """loopplan: LCM period, a longer nearby set, spread offsets."""

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_plan(self):
        code, res = self.cli("loopplan", "8", "12", "16", "--ms", "100")
        self.assertEqual((code, res["period"], res["coprime"]), (0, 48, False))
        p = 1
        for n in res["suggest"]:
            p = p * n // math.gcd(p, n)
        self.assertEqual(p, res["suggest_period"])
        self.assertGreater(res["suggest_period"], 48 * 10)
        self.assertTrue(all(abs(x - y) <= 2 for x, y in zip(res["suggest"], (8, 12, 16))))
        self.assertEqual(res["period_s"], 4.8)
        code, res = self.cli("loopplan", "7", "9", "--spread", "0", "--instances", "4")
        self.assertEqual((res["suggest"], res["period"]), ([7, 9], 63))
        self.assertEqual(sorted(res["instance_offsets"]["offsets"]), [0, 2, 4, 5])
        self.assertEqual(self.cli("loopplan", "0", "4")[0], 2)


class TestGlitchEdges(unittest.TestCase):
    """glitch edge cases from the independent check: 1 px and 2x2 sprites pass, --amount 0 is a usage error."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_edges(self):
        for w, h in ((1, 1), (2, 2), (1, 6)):
            a = np.zeros((h, w, 4), np.uint8)
            a[..., :3] = (200, 40, 40)
            a[..., 3] = 255
            a[0, 0, :3] = (20, 20, 90)
            Image.fromarray(a).save(self.dir / "s.png")
            for seed in range(4):
                code, res = self.cli("glitch", "s.png", "o", "--seed", str(seed))
                self.assertEqual(code, 0, (w, h, seed, res))
        self.assertEqual(self.cli("glitch", "s.png", "o", "--amount", "0")[0], 2)


class TestFxBlank(unittest.TestCase):
    """fxcheck --allow-blank: single inner blanks pass silently, two in a row fail; without it a warning names them."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def sheet(self, drawn, name):
        frames = []
        for d in drawn:
            f = np.zeros((10, 10, 4), np.uint8)
            if d:
                f[3:7, 3:7] = (255, 255, 120, 255)
            frames.append(f)
        Image.fromarray(np.concatenate(frames, axis=1)).save(self.dir / f"{name}.png")
        (self.dir / f"{name}.json").write_text(json.dumps({"image": f"{name}.png", "frames": [dict(x=10 * i, y=0, w=10, h=10) for i in range(len(drawn))]}))
        return f"{name}.json"

    def test_blank(self):
        bolt = self.sheet([1, 0, 1, 0, 1, 0], "bolt")
        code, res = self.cli("fxcheck", bolt)
        self.assertEqual((code, res["inner_blank"]), (0, [1, 3]))
        self.assertIn("allow-blank", res["warn"])
        code, res = self.cli("fxcheck", bolt, "--allow-blank")
        self.assertEqual((code, res["blank_runs_ok"]), (0, True))
        self.assertNotIn("warn", res)
        code, res = self.cli("fxcheck", self.sheet([1, 0, 0, 1, 0], "gap"), "--allow-blank")
        self.assertEqual((code, res["blank_runs_ok"]), (1, False))
        code, res = self.cli("fxcheck", self.sheet([0, 1, 1, 0], "lead"))
        self.assertEqual((code, res["inner_blank"]), (0, []))


class TestGaitQuad(unittest.TestCase):
    """gait --quad: walk order LH, LF, RH, RF passes from any start; a wrong order or a paired trot fails."""

    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def legs(self, land, n=8, tag="a"):
        paths = []
        for leg, t in zip(("LH", "LF", "RH", "RF"), land):
            st = np.zeros((16, 16 * n, 4), np.uint8)
            for i in range(n):
                ph = (i - t) % n
                foot = 15 if ph < n // 2 else 12  # down for half the cycle from its landing frame
                st[6:foot + 1, 16 * i + 6:16 * i + 8] = (120, 90, 60, 255)
            p = f"{tag}{leg}.png"
            Image.fromarray(st).save(self.dir / p)
            paths.append(p)
        return paths

    def test_quad(self):
        code, res = self.cli("gait", "--quad", *self.legs((6, 0, 2, 4)))
        self.assertEqual(code, 0, res)
        self.assertEqual((res["order"], res["gaps"]), (["LH", "LF", "RH", "RF"], [2, 2, 2, 2]))
        code, res = self.cli("gait", "--quad", *self.legs((0, 4, 2, 6), tag="b"))
        self.assertEqual((code, res["walk_order"]), (1, False))
        code, res = self.cli("gait", "--quad", *self.legs((0, 4, 4, 0), tag="c"))
        self.assertEqual(code, 1)
        self.assertIn("note", res)


class ClustersTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def test_clusters(self):
        a = np.zeros((8, 8, 4), np.uint8)
        a[1:4, 1:4] = (200, 50, 50, 255)      # one 9 px cluster
        a[6, 6] = (200, 50, 50, 255)          # orphan
        a[5, 1] = a[6, 2] = (20, 20, 90, 255)  # two px joined only at a corner: one cluster, one weak link
        Image.fromarray(a).save(self.dir / "c.png")
        r = subprocess.run([sys.executable, str(SW), "clusters", "c.png"], capture_output=True, text=True, cwd=self.dir)
        res = json.loads(r.stdout)
        self.assertEqual((r.returncode, res["clusters"], res["orphans"], res["small"], res["weak_links"]),
                         (1, 3, 1, 1, 1))
        self.assertEqual(res["orphan_at"][0]["at"], [6, 6])
        r = subprocess.run([sys.executable, str(SW), "clusters", "c.png", "--max-orphans", "1"],
                           capture_output=True, text=True, cwd=self.dir)
        self.assertEqual(r.returncode, 0)


    def test_limbcut_flags_clothing_cut_with_the_arm(self):
        a = np.zeros((60, 40, 4), np.uint8)
        a[5:15, 12:28] = (90, 160, 90, 255)                      # head
        a[15:45, 10:30] = (240, 240, 240, 255)                   # white coat, hem beside the hand
        a[15:38, 30:35] = (230, 230, 230, 255)                   # sleeve
        a[38:44, 30:35] = (90, 160, 90, 255)                     # hand
        a[45:58, 14:28] = (60, 60, 90, 255)                      # legs
        Image.fromarray(a).save(self.dir / "still.png")
        good = np.zeros((60, 40), np.uint8); good[15:44, 30:35] = 255
        rect = np.zeros((60, 40), np.uint8); rect[15:44, 24:40] = 255; rect[a[..., 3] == 0] = 0
        Image.fromarray(good).save(self.dir / "good.png"); Image.fromarray(rect).save(self.dir / "rect.png")
        def run(*x):
            r = subprocess.run([sys.executable, str(SW), *x], capture_output=True, text=True, cwd=self.dir)
            return r.returncode, json.loads(r.stdout)
        code, res = run("limbcut", "still.png", "good.png", "--hand", "30,38,34,43")
        self.assertEqual((code, res["bad"]), (0, 0))
        code, res = run("limbcut", "still.png", "rect.png", "--hand", "30,38,34,43")
        self.assertEqual((code, res["bad"]), (1, 1))
        self.assertIn("side", res["faults"])

    def test_rigid_flags_a_part_torn_by_the_limb_cut(self):
        def fig(shift, cut):
            a = np.zeros((40, 40, 4), np.uint8)
            a[2:6, 10:30] = (200, 50, 50, 255)                       # head row band (the anchor)
            a[6:38, 12:28] = (90, 90, 160, 255)                      # body
            hand = np.zeros((10, 8, 4), np.uint8); hand[...] = (90, 160, 90, 255)
            hand[:, :, 1] = 100 + 15 * np.arange(8)                     # each column its own colour: one true offset
            hand[::3, :, 2] = 40
            x = 29 + shift
            a[20:30, x:x + 8] = hand
            if cut:  # cut line through the hand: its back half stayed where it was
                a[20:30, 29:33] = hand[:, :4]
            return a
        Image.fromarray(fig(0, False)).save(self.dir / "still.png")
        Image.fromarray(fig(2, False)).save(self.dir / "whole.png")
        Image.fromarray(fig(2, True)).save(self.dir / "torn.png")
        def run(*a):
            r = subprocess.run([sys.executable, str(SW), *a], capture_output=True, text=True, cwd=self.dir)
            return r.returncode, json.loads(r.stdout)
        code, res = run("rigid", "still.png", "whole.png", "--box", "29,20,37,30")
        self.assertEqual((code, res["bad"]), (0, 0))
        code, res = run("rigid", "still.png", "torn.png", "--box", "29,20,37,30")
        self.assertEqual((code, res["bad"]), (1, 1))
        self.assertIn("limb cut", res["hint"])

    def test_intact_ghost_flags_old_edge_left_behind(self):
        def fig(ghost):
            a = np.zeros((40, 40, 4), np.uint8)
            a[5:35, 10:30] = (90, 160, 90, 255)                      # body
            a[5:35, 10] = a[5:35, 29] = a[5, 10:30] = a[34, 10:30] = (10, 10, 10, 255)  # outline
            a[15:30, 4:10] = (90, 160, 90, 255); a[15:30, 4] = (10, 10, 10, 255)        # arm, outer edge
            if ghost:  # arm slid out 3 px, its old outer edge left standing inside the new arm
                a[15:30, 1:10] = (90, 160, 90, 255); a[15:30, 1] = (10, 10, 10, 255); a[15:30, 4] = (10, 10, 10, 255)
            return a
        Image.fromarray(fig(False)).save(self.dir / "still.png")
        Image.fromarray(fig(True)).save(self.dir / "ghost.png")
        def run(*a):
            r = subprocess.run([sys.executable, str(SW), *a], capture_output=True, text=True, cwd=self.dir)
            return r.returncode, json.loads(r.stdout)
        code, res = run("intact", "still.png", "ghost.png", "--ghost", "0.15")
        self.assertEqual(code, 1)
        self.assertIn("ghost", res["list"][0]["issues"][-1])
        code, _ = run("intact", "still.png", "still.png", "--ghost", "0.15")
        self.assertEqual(code, 0)
        code, _ = run("intact", "still.png", "ghost.png", "--area", "1", "--mass", "9")
        self.assertEqual(code, 0)  # opt-in: without --ghost the old edge is not judged

    def test_islands_drops_specks_and_rejoins_near_pieces(self):
        a = np.zeros((40, 40, 4), np.uint8)
        a[5:35, 10:30] = (90, 160, 90, 255)   # body
        a[37, 2] = (120, 10, 10, 255)          # blood speck, far off
        a[10:20, 32:36] = (90, 160, 90, 255)   # hand 2 px off the body
        Image.fromarray(a).save(self.dir / "f.png")
        def run(*x):
            r = subprocess.run([sys.executable, str(SW), *x], capture_output=True, text=True, cwd=self.dir)
            return r.returncode, json.loads(r.stdout)
        code, res = run("islands", "f.png")
        self.assertEqual(code, 1)
        self.assertEqual((res["dropped"], res["joined"], res["left"]), (1, 1, 0))
        code, res = run("islands", "f.png", "--fix")
        self.assertEqual(code, 0)
        code, res = run("islands", "f.png")
        self.assertEqual(code, 0)
        self.assertEqual(res["dropped"] + res["joined"], 0)

    @unittest.skipIf(importlib.util.find_spec('scipy') is None, 'debris needs SciPy')
    def test_debris_clears_leg_gap_backdrop_floor_specks_and_pinholes(self):
        bgc = (134, 128, 160)
        a = np.zeros((80, 50, 4), np.uint8)
        a[5:76, 10:40] = (60, 70, 90, 255)            # body (trousers), outlined below
        a[76:78, 10:40] = (5, 5, 5, 255)
        a[50:74, 23:27] = (*bgc, 255)                 # backdrop kept in the gap between the legs (janitor)
        a[77, 2:5] = (120, 10, 10, 255)               # blood specks on the floor beside the shoe (priest)
        a[20, 20] = (0, 0, 0, 0)                      # see-through speck in the body
        a[30:38, 30] = (0, 0, 0, 0)                   # 1 px crack
        Image.fromarray(a).save(self.dir / "f.png")
        def run(*x):
            r = subprocess.run([sys.executable, str(SW), *x], capture_output=True, text=True, cwd=self.dir)
            return r.returncode, json.loads(r.stdout)
        code, res = run("debris", "f.png", "--bg", "%02x%02x%02x" % bgc)
        self.assertEqual(code, 1)
        b = res["bad"][0]
        self.assertGreaterEqual(b["pocket"], 90); self.assertGreater(b["floor"], 0); self.assertEqual(b["pinhole"], 9)
        code, res = run("debris", "f.png", "--bg", "%02x%02x%02x" % bgc, "--fix")
        self.assertEqual(code, 0)
        o = np.array(Image.open(self.dir / "f.png"))
        self.assertEqual(o[60, 24, 3], 0); self.assertEqual(o[77, 3, 3], 0); self.assertEqual(o[20, 20, 3], 255)
        self.assertEqual(o[10, 15, 3], 255)           # the body stays

    def test_bg_shadow_keeps_dark_robe_above_the_feet(self):
        bgc = (139, 130, 152)
        a = np.zeros((60, 40, 4), np.uint8); a[..., :3] = bgc; a[..., 3] = 255
        a[5:20, 12:28] = (150, 190, 170, 255)    # head and chest, light
        a[20:48, 12:28] = (57, 50, 62, 255)      # robe: background hue, darker
        a[20:48, 12] = (15, 12, 18, 255)         # outline on one side only (the other side is open)
        a[48:54, 14:26] = (30, 25, 30, 255)      # shoes
        a[54:57, 6:34] = (100, 93, 110, 255)     # cast shadow on the floor
        Image.fromarray(a).save(self.dir / "robe.png")
        r = subprocess.run([sys.executable, str(SW), "bg", "robe.png", "robe_c.png", "--shadow"],
                           capture_output=True, text=True, cwd=self.dir)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c = np.array(Image.open(self.dir / "robe_c.png"))
        self.assertGreater(c[21:47, 14:27, 3].min(), 127)   # robe kept
        self.assertLess(c[55, 4:8, 3].max(), 128)           # floor shadow beside the feet cleared

class FindTechTest(unittest.TestCase):
    """find spots a nearest-upscaled sprite and ignores a noisy gradient; --study gives it back at native size;
    tech sees the dark outline, a checkerboard dither patch and a hue-shifted ramp."""

    def _sprite(self):
        import numpy as np
        a = np.zeros((40, 40, 4), np.uint8)
        a[4:36, 4:36] = (20, 20, 40, 255)                        # dark outline ring
        ramp = [(60, 40, 120), (120, 60, 110), (190, 110, 90), (250, 200, 120)]   # purple shadows -> warm lights
        for i, c in enumerate(ramp):
            a[5:35, 5 + i * 7:12 + i * 7] = (*c, 255)
        yy, xx = np.mgrid[20:30, 6:16]                           # dither: a two-colour checkerboard patch
        a[20:30, 6:16, :3] = np.where(((xx + yy) % 2 == 0)[..., None], (250, 200, 120), (60, 40, 120))
        return a

    def test_find_study_tech(self):
        import json as _j
        import subprocess
        import tempfile
        import numpy as np
        from PIL import Image
        scripts = Path(__file__).resolve().parent.parent / "skills" / "pixelwright" / "scripts"
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            src = td / "src"
            src.mkdir()
            sp = self._sprite()
            big = np.repeat(np.repeat(sp, 4, 0), 4, 1)
            bg = np.zeros(big.shape, np.uint8)
            bg[..., 3] = 255
            bg[..., :3] = 90
            bg[big[..., 3] > 0] = big[big[..., 3] > 0]
            Image.fromarray(bg[..., :3]).save(src / "art.png")
            y, x = np.mgrid[0:400, 0:600]
            g = np.stack([x * 0.4, y * 0.6, (x + y) * 0.2], -1) + np.random.default_rng(1).normal(0, 6, (400, 600, 3))
            Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).save(src / "photo.png")
            r = subprocess.run([sys.executable, str(scripts / "pxw.py"), "find", str(src), "--study", str(td / "st")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            res = _j.loads(r.stdout)
            self.assertEqual([Path(i["path"]).name for i in res["items"]], ["art.png"])
            self.assertEqual(res["items"][0]["study"], [40, 40])
            Image.fromarray(sp).save(td / "sprite.png")
            r = subprocess.run([sys.executable, str(scripts / "pxw.py"), "tech", str(td / "sprite.png")],
                               capture_output=True, text=True)
            prof = _j.loads(r.stdout)["profile"]
            self.assertIn("outline", prof["outline"]["style"])
            self.assertGreater(prof["dither"], 0.01)
            self.assertGreater(prof["palette"]["colours"], 3)

    def test_tech_selout_and_sources(self):
        """a sprite edged in darker tones of its own fills (lit side lighter) reads as selout; frames of one
        animation count once and fill one best-example slot; a many-colour picture is set aside"""
        import json as _j
        import subprocess
        import tempfile
        import numpy as np
        from PIL import Image
        scripts = Path(__file__).resolve().parent.parent / "skills" / "pixelwright" / "scripts"
        a = np.zeros((32, 32, 4), np.uint8)
        fills = [((200, 60, 60), (120, 30, 30)), ((60, 160, 70), (30, 90, 35))]
        for i, (fill, dark) in enumerate(fills):
            x0 = 2 + i * 15
            a[4:28, x0:x0 + 13] = (*dark, 255)                    # edge: a darker tone of the fill
            a[5:27, x0 + 1:x0 + 12] = (*fill, 255)
            a[4, x0 + 2:x0 + 11] = (*[min(255, c + 50) for c in fill], 255)   # lit top edge: lighter
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            for f in range(3):
                Image.fromarray(a).save(td / f"anim.f00{f}.native.png")
            y, x = np.mgrid[0:64, 0:64]
            many = np.stack([x * 4, y * 4, (x * y) % 256], -1).astype(np.uint8)
            Image.fromarray(many).save(td / "photo.native.png")
            r = subprocess.run([sys.executable, str(scripts / "pxw.py"), "tech", str(td / "anim.f000.native.png")],
                               capture_output=True, text=True)
            self.assertIn("selout", _j.loads(r.stdout)["profile"]["outline"]["style"])
            r = subprocess.run([sys.executable, str(scripts / "pxw.py"), "tech", str(td)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            agg = _j.loads(r.stdout)
            agg = agg.get("aggregate", agg)
            self.assertEqual(agg["images"], 1)
            self.assertEqual(agg["frames"], 3)
            self.assertEqual(agg["suspect_sources"], 1)
            self.assertEqual(len(agg["best_examples"]["selout"]), 1)
            self.assertEqual(agg["animated_sources"], 0)          # three identical frames: no motion
            r = subprocess.run([sys.executable, str(scripts / "pxw.py"), "tech", str(td), "--sheets", str(td / "sh")],
                               capture_output=True, text=True)
            sh = _j.loads(r.stdout)["sheets"]
            self.assertEqual([x["sources"] for x in sh], [["anim"]])
            self.assertTrue(Path(sh[0]["sheet"]).exists())

    def test_tech_hue_step(self):
        """a ramp of 4 colours stepping 10 degrees each reads 10 per step, none over 20; a 40-degree jump
        reads as over 20; a grey ramp gives no steps"""
        import json as _j
        import subprocess
        import tempfile
        import colorsys
        import numpy as np
        from PIL import Image
        scripts = Path(__file__).resolve().parent.parent / "skills" / "pixelwright" / "scripts"

        def ramp(hues, sat=0.7):
            a = np.zeros((8, 8 * len(hues), 4), np.uint8)
            for i, h in enumerate(hues):
                r, g, b = colorsys.hsv_to_rgb(h / 360, sat, 0.25 + 0.2 * i)
                a[:, i * 8:(i + 1) * 8] = (int(r * 255), int(g * 255), int(b * 255), 255)
            return a

        def step(a):
            with tempfile.TemporaryDirectory() as td:
                f = Path(td) / "r.png"
                Image.fromarray(a).save(f)
                r = subprocess.run([sys.executable, str(scripts / "pxw.py"), "tech", str(f)],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                return _j.loads(r.stdout)["profile"]["hue_step"]
        s = step(ramp([230, 220, 210, 200]))
        self.assertAlmostEqual(s["median"], 10, delta=1.5)
        self.assertEqual(s["over20"], 0)
        s = step(ramp([240, 200, 190, 180]))
        self.assertGreater(s["max"], 30)
        self.assertGreater(s["over20"], 0)
        self.assertIsNone(step(ramp([0, 0, 0, 0], sat=0)))




class TestWallpaperMotion(Base):
    """Effects from the pixel-art wallpaper study (harvest-local, 2026-12-17): bolt, dissolve, wipe, relight,
    mirror, billow, stipple, bokeh, foam, glint scan; snow --wobble and glitch --split."""

    def make(self, anim):
        s = sw.Sprite(brief(x=anim), str(self.dir))
        return s, sw.build_frames(s, anim)

    def changed(self, a, b):
        return (a != b).any(-1)

    def test_bolt_draws_path_and_flashes_only_when_on(self):
        anim = {"frames": 3, "tracks": [{"effect": "bolt", "region": "body", "top": [16, 12], "ground": 31,
                                         "flash": [255, 255, 255], "colour": [255, 255, 255], "curve": [0, 1, 0]}]}
        s, fr = self.make(anim)
        self.assertTrue((fr[0] == self.still).all() and (fr[2] == self.still).all())
        d = self.changed(fr[1], self.still)
        self.assertTrue(d[13:31].any(1).sum() >= 15)       # the bolt reaches down the body
        self.assertFalse((d & ~s.regions["body"]).any())

    def test_dissolve_share_follows_k_and_is_nested(self):
        anim = {"frames": 3, "tracks": [{"effect": "dissolve", "region": "body", "curve": [0.25, 0.5, 1.0]}]}
        s, fr = self.make(anim)
        n = s.regions["body"].sum()
        gone = [(f[..., 3] == 0) & s.regions["body"] for f in fr]
        self.assertAlmostEqual(gone[0].sum() / n, 0.25, delta=0.08)
        self.assertTrue((gone[0] <= gone[1]).all())           # what went stays gone
        self.assertEqual(gone[2].sum(), n)

    def test_wipe_jumps_in_steps(self):
        anim = {"frames": 3, "tracks": [{"effect": "wipe", "region": "body", "colour": [255, 0, 0], "steps": 2,
                                         "curve": [0.1, 0.4, 0.6]}]}
        s, fr = self.make(anim)
        red = [((f[..., :3] == [255, 0, 0]).all(-1)).sum() for f in fr]
        self.assertEqual(red[0], red[1])                     # same step: no easing between
        self.assertEqual(red[2], s.regions["body"].sum())

    def test_relight_steps_and_adds_no_blends(self):
        anim = {"frames": 4, "tracks": [{"effect": "relight", "region": "body", "steps": 2,
                                         "map": [[METAL, [30, 30, 80]]], "curve": [0, 0.3, 0.6, 1]}]}
        s, fr = self.make(anim)
        self.assertTrue((fr[1] == self.still).all())          # below the first step
        body = s.regions["body"]
        before = {tuple(c) for c in self.still[..., :3][body].astype(int)}
        for f in fr[2:]:                                        # one shade per colour per step: no blends
            self.assertEqual(len({tuple(c) for c in f[..., :3][body].astype(int)}), len(before))
        self.assertIn((30, 30, 80), {tuple(c) for c in fr[3][..., :3][body].astype(int)})
        self.assertFalse((fr[3][body] == self.still[body]).all())

    def test_mirror_reflects_and_shimmer_loops(self):
        anim = {"frames": 13, "tracks": [{"effect": "mirror", "region": "body", "axis": 22, "shimmer": 1,
                                          "loop": 12, "dim": 0.0}]}
        s, fr = self.make(anim)
        self.assertTrue((fr[0] == fr[12]).all())
        self.assertFalse(all((fr[0] == fr[j]).all() for j in range(1, 12)))
        plain = {"frames": 1, "tracks": [{"effect": "mirror", "region": "body", "axis": 22, "dim": 0.0}]}
        _, p = self.make(plain)
        self.assertTrue((p[0][22, 4:28] == self.still[21, 4:28]).all())

    def test_billow_base_fixed_and_loops(self):
        anim = {"frames": 13, "tracks": [{"effect": "billow", "region": "sky", "source": [16, 11], "loop": 12,
                                          "colours": [[220, 220, 220], [160, 160, 170], [100, 100, 110]]}]}
        s, fr = self.make(anim)
        self.assertTrue((fr[0] == fr[12]).all())
        for f in fr[:12]:
            self.assertTrue(self.changed(f, self.still)[9:12, 14:19].any())   # the foot is always there

    def test_billow_spine_plume_loops_and_stays_on_path(self):
        anim = {"frames": 13, "tracks": [{"effect": "billow", "region": "sky", "spine": [[4, 10], [16, 4], [28, 3]],
                                          "clumps": 6, "r0": 1.5, "loop": 12,
                                          "colours": [[220, 220, 220], [160, 160, 170], [100, 100, 110]]}]}
        s, fr = self.make(anim)
        self.assertTrue((fr[0] == fr[12]).all())
        self.assertFalse((fr[0] == fr[3]).all())               # clumps travel along the plume

    def test_sway_roots_stay_tops_move_and_loop(self):
        anim = {"frames": 13, "tracks": [{"effect": "sway", "region": "body", "amp": 2, "wavelength": 8, "loop": 12}]}
        s, fr = self.make(anim)
        self.assertTrue((fr[0] == fr[12]).all())
        moved = [self.changed(f, self.still) for f in fr[:12]]
        self.assertFalse(any(m[31].any() for m in moved))      # the root row never moves
        self.assertTrue(any(m[12:16].any() for m in moved))    # the tops do

    def test_stipple_keeps_silhouette(self):
        anim = {"frames": 3, "tracks": [{"effect": "stipple", "region": "cells", "density": 0.4, "loop": 2,
                                         "bg": [0, 0, 0], "colours": [[255, 255, 255]]}]}
        s, fr = self.make(anim)
        lit = [((f[..., :3] == 255).all(-1)) for f in fr]
        self.assertFalse((lit[0] == lit[1]).all())
        self.assertTrue((lit[0] == lit[2]).all())
        self.assertFalse((lit[0] & ~s.regions["cells"]).any())

    def test_bokeh_rises_and_loops(self):
        anim = {"frames": 13, "tracks": [{"effect": "bokeh", "region": "sky", "count": 6, "loop": 12, "maxR": 3,
                                          "colours": [[250, 220, 150], [200, 160, 120]]}]}
        s, fr = self.make(anim)
        self.assertTrue((fr[0] == fr[12]).all())
        self.assertTrue(any(self.changed(f, self.still).any() for f in fr))

    def test_foam_moves_only_water_and_collars_rocks(self):
        anim = {"frames": 13, "tracks": [{"effect": "foam", "region": "body", "rocks": "cells", "dir": [0, 1],
                                          "loop": 12, "count": 6}]}
        s, fr = self.make(anim)
        self.assertTrue((fr[0] == fr[12]).all())
        for f in fr[:12]:
            d = self.changed(f, self.still)
            self.assertFalse((d & ~s.regions["body"]).any())
            self.assertFalse((d & s.regions["cells"]).any())    # rocks stay put
            self.assertTrue(d[14:16, 20:24].any())             # foam just above (upstream of) the rock

    def test_glint_scan_is_level(self):
        anim = {"frames": 1, "tracks": [{"effect": "glint", "region": "cells", "hot": [255, 240, 200],
                                         "scan": True, "width": 3, "strength": 1.0, "curve": [0.5]}]}
        s, fr = self.make(anim)
        d = self.changed(fr[0], self.still)
        rows = np.nonzero(d.any(1))[0]
        self.assertTrue(0 < len(rows) <= 5)
        self.assertTrue(d[rows][:, 20:24].all())             # every changed row is lit across: a level band


class TestWobbleSplit(unittest.TestCase):
    def run(self, result=None):
        with tempfile.TemporaryDirectory() as d:
            self.dir = Path(d)
            super().run(result)

    def cli(self, *args):
        r = subprocess.run([sys.executable, str(SW), *map(str, args)], capture_output=True, text=True, cwd=self.dir)
        return r.returncode, json.loads(r.stdout or "{}")

    def test_snow_wobble_loops_and_differs(self):
        Image.fromarray(np.full((40, 48, 3), 30, np.uint8)).save(self.dir / "s.png")
        args = ["--bg", "s.png", "--light", "24,4,20,30,6", "--flakes", "150", "--speed", "0.5"]
        code, res = self.cli("snow", "a", *args, "--wobble", "2")
        self.assertEqual(code, 0, res)
        self.assertTrue(res["loops"])
        self.cli("snow", "b", *args)
        self.assertNotEqual(Image.open(self.dir / "a" / "snow.png").tobytes(), Image.open(self.dir / "b" / "snow.png").tobytes())

    def test_glitch_split_adds_colours_only_on_request(self):
        a = np.zeros((16, 16, 4), np.uint8)
        a[2:14, 4:12] = (40, 200, 220, 255)
        a[5:8, 5:11] = (10, 30, 60, 255)
        Image.fromarray(a).save(self.dir / "h.png")
        code, res = self.cli("glitch", "h.png", "o", "--seed", "3", "--split", "1")
        self.assertEqual(code, 0, res)
        self.assertTrue(res["new_colours"])
        self.assertEqual((res["changed_px"][0], res["changed_px"][-1]), (0, 0))



from test_child_stdin import ChildStdin  # noqa: E402,F401  the checks run this file only


if __name__ == "__main__":
    unittest.main(verbosity=1)
